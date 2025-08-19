from flask import Flask, render_template, jsonify, send_from_directory
from config import *
import rqdatac as rq
import pandas as pd
import time
from datetime import datetime, timedelta
import threading
import os
# thsLogin = THS_iFinDLogin("sdyhsm007","MRty22SD")
app = Flask(__name__)

# 添加favicon路由
@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.ico', mimetype='image/vnd.microsoft.icon')

def get_fut_index_name():
    today = datetime.now().date()
    all_instruments = rq.all_instruments(type='Future', market='cn', date=today)
    index_future = all_instruments[
        (all_instruments['order_book_id'].str.contains('IF')) |
        (all_instruments['order_book_id'].str.contains('IC')) |
        (all_instruments['order_book_id'].str.contains('IM')) |
        (all_instruments['order_book_id'].str.contains('IH'))
    ]
    index_future = index_future[index_future['order_book_id'].str.len() == 6]
    future = index_future['order_book_id'].tolist()
    future = [f + '.CFE' for f in future]
    future = ','.join(future)
    return future


def get_future_last_trading_dates():
    """获取期货合约的最后交易日信息"""
    try:
        today = datetime.now().date()
        all_instruments = rq.all_instruments(type='Future', market='cn', date=today)
        index_future = all_instruments[
            (all_instruments['order_book_id'].str.contains('IF')) |
            (all_instruments['order_book_id'].str.contains('IC')) |
            (all_instruments['order_book_id'].str.contains('IM')) |
            (all_instruments['order_book_id'].str.contains('IH'))
        ]
        index_future = index_future[index_future['order_book_id'].str.len() == 6]
        
        last_trading_map = {}
        for _, row in index_future.iterrows():
            future_code = row['order_book_id'] + '.CFE'
            
            # 使用 maturity_date（到期日）作为基础
            maturity_date = row.get('maturity_date')
            if maturity_date and maturity_date != '0000-00-00':
                # 计算最后交易日：到期日前的第三个交易日
                # 通常最后交易日是到期日前的第三个交易日
                try:
                    if isinstance(maturity_date, str):
                        maturity_date = datetime.strptime(maturity_date, '%Y-%m-%d').date()
                    
                    # 简单计算：到期日前的第三个交易日（这里简化为前3天）
                    # 实际应该考虑节假日，但这里先简化处理
                    last_trading_date = maturity_date
                    last_trading_map[future_code] = last_trading_date
                except:
                    # 如果计算失败，直接使用到期日
                    last_trading_map[future_code] = maturity_date
            else:
                last_trading_map[future_code] = None
            
        return last_trading_map
    except Exception as e:
        print(f"获取期货最后交易日信息失败: {e}")
        return {}

def calculate_annualized_rate(future_price, index_price, days_to_last_trading):
    """计算年化利率"""
    if days_to_last_trading <= 0:
        return 0
    
    # 计算升贴水比例
    premium_rate = (future_price - index_price) / index_price
    
    # 年化利率 = 升贴水比例 * (365 / 剩余交易日)
    annualized_rate = premium_rate * (365 / days_to_last_trading) * 100
    
    return annualized_rate

def calculate_basis(future_price, index_price, days_to_last_trading):
    """计算基差相关指标"""
    # 绝对基差 = 期货价格 - 现货价格
    absolute_basis = future_price - index_price
    
    # 相对基差 = (期货价格 - 现货价格) / 现货价格 × 100%
    relative_basis = (absolute_basis / index_price) * 100 if index_price != 0 else 0
    
    # 基差率 = 基差 / 现货价格
    basis_rate = absolute_basis / index_price if index_price != 0 else 0
    
    # 年化基差 = 基差率 * (365 / 剩余交易日) * 100%
    annualized_basis = 0
    if days_to_last_trading > 0 and index_price != 0:
        annualized_basis = (absolute_basis / index_price) * (365 / days_to_last_trading) * 100
    
    return {
        'absolute_basis': absolute_basis,
        'relative_basis': relative_basis,
        'basis_rate': basis_rate,
        'annualized_basis': annualized_basis
    }

# 定义期货与指数的对应关系
future_index_map = {
    'IF': '000300.SH',  # 沪深300
    'IC': '000905.SH',  # 中证500
    'IH': '000016.SH',  # 上证50
    'IM': '000852.SH'   # 中证1000
}

# 全局变量存储最新数据
latest_data = {
    'futures': [],
    'indices': [],
    'premiums': [],
    'last_update': None
}

future = get_fut_index_name()
last_trading_dates = get_future_last_trading_dates()

def fetch_data():
    """获取数据并计算升贴水"""
    try:
        # 获取当前日期
        current_date = datetime.now().date()

        res = THS_RQ(future, 'latest')
        index = THS_RQ('000300.SH,000016.SH,000905.SH,000852.SH', 'lastest_price')
        
        if res.errorcode != 0 or index.errorcode != 0:
            thsLogin2 = THS_iFinDLogin("sdyhsm007","MRty22SD")
            print(thsLogin2)
            index = THS_RQ('000300.SH,000016.SH,000905.SH,000852.SH', 'lastest_price')
            res = THS_RQ(future, 'latest')
            # print(index.data)
            # print(f"数据获取错误: res.errorcode={res.errorcode}, index.errorcode={index.errorcode}")
            # return None
        
        futures_df = res.data
        index_df = index.data
        
        # 处理期货数据
        futures_data = []
        for _, row in futures_df.iterrows():
            future_code = row['thscode']
            last_trading_date = last_trading_dates.get(future_code)
            
            # 计算剩余天数
            days_to_last_trading = 0
            if last_trading_date:
                try:
                    if isinstance(last_trading_date, str):
                        last_trading_date = datetime.strptime(last_trading_date, '%Y-%m-%d').date()
                    days_to_last_trading = (last_trading_date - current_date).days
                except:
                    days_to_last_trading = 0
            
            futures_data.append({
                'code': future_code,
                'price': row['latest'],
                'time': row['time'],
                'last_trading_date': last_trading_date,
                'days_to_last_trading': days_to_last_trading
            })
        
        # 处理指数数据
        indices_data = []
        for _, row in index_df.iterrows():
            indices_data.append({
                'code': row['thscode'],
                'price': row['lastest_price'],
                'time': row['time']
            })
        
        # 计算升贴水和年化利率
        premiums_data = []
        for future_item in futures_data:
            future_code = future_item['code']
            future_price = future_item['price']
            days_to_last_trading = future_item['days_to_last_trading']
            
            for prefix, index_code in future_index_map.items():
                if future_code.startswith(prefix):
                    index_item = next((item for item in indices_data if item['code'] == index_code), None)
                    if index_item:
                        index_price = index_item['price']
                        premium = (future_price - index_price) / index_price * 100
                        absolute_diff = future_price - index_price
                        
                        # 计算年化利率
                        annualized_rate = calculate_annualized_rate(future_price, index_price, days_to_last_trading)
                        
                        # 计算基差
                        basis_data = calculate_basis(future_price, index_price, days_to_last_trading)
                        
                        premiums_data.append({
                            'future_code': future_code,
                            'index_code': index_code,
                            'future_price': future_price,
                            'index_price': index_price,
                            'premium': premium,
                            'absolute_diff': absolute_diff,
                            'future_time': future_item['time'],
                            'index_time': index_item['time'],
                            'last_trading_date': future_item['last_trading_date'],
                            'days_to_last_trading': days_to_last_trading,
                            'annualized_rate': annualized_rate,
                            'absolute_basis': basis_data['absolute_basis'],
                            'relative_basis': basis_data['relative_basis'],
                            'basis_rate': basis_data['basis_rate'],
                            'annualized_basis': basis_data['annualized_basis']
                        })
                    break
        
        return {
            'futures': futures_data,
            'indices': indices_data,
            'premiums': premiums_data,
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
    except Exception as e:
        print(f"获取数据时出错: {e}")
        # 如果是连接数超限，等待一下再返回
        if "connection number exceeds" in str(e):
            print("等待5秒后重试...")
            time.sleep(5)
        return None

def update_data_loop():
    """后台数据更新循环"""
    while True:
        try:
            print("开始更新数据")
            data = fetch_data()
            if data:
                global latest_data
                latest_data = data
                print(f"数据更新成功: {datetime.now().strftime('%H:%M:%S')}")
        except Exception as e:
            print(f"数据更新循环出错: {e}")
            # 根据错误类型采用不同的等待策略
            if "connection number exceeds" in str(e):
                print("连接数超限，等待60秒后重试...")
                time.sleep(60)
            elif "your account has been loggout out" in str(e):
                print("账户被登出，等待30秒后重试...")
                time.sleep(30)
            else:
                print("其他错误，等待20秒后重试...")
                time.sleep(20)
        
        # 正常情况下的更新间隔改为10秒
        time.sleep(10)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    return jsonify(latest_data)

@app.route('/api/refresh')
def refresh_data():
    data = fetch_data()
    if data:
        global latest_data
        latest_data = data
        return jsonify({'status': 'success', 'data': data})
    else:
        return jsonify({'status': 'error', 'message': '获取数据失败'})

if __name__ == '__main__':
    thsLogin = THS_iFinDLogin("sdyhsm007","MRty22SD")
    # 启动后台数据更新线程
    update_thread = threading.Thread(target=update_data_loop, daemon=True)
    update_thread.start()
    
    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)