from flask import Flask, render_template, jsonify
from config import *
import rqdatac as rq
import pandas as pd
import time
from datetime import datetime
import threading
import configparser
import os

app = Flask(__name__)

def load_config():
    """加载配置文件"""
    config = configparser.ConfigParser()
    config_path = os.path.join(os.path.dirname(__file__), 'config.ini')
    
    if not os.path.exists(config_path):
        print("配置文件不存在，使用默认配置")
        return {
            'ifind': {'username': 'sdyhsm007', 'password': 'MRty22SD'},
            'app': {'update_interval': '10', 'host': '0.0.0.0', 'port': '5000', 'debug': 'true'},
            'data': {'if_index': '000300.SH', 'ic_index': '000905.SH', 'ih_index': '000016.SH', 'im_index': '000852.SH'},
            'error_handling': {'connection_exceeded_wait': '60', 'account_logout_wait': '30', 'other_error_wait': '20', 'connection_retry_wait': '5'}
        }
    
    config.read(config_path, encoding='utf-8')
    return config

# 加载配置
app_config = load_config()

def get_fut_index_name():
    all_instruments = rq.all_instruments(type='Future', market='cn', date='20250813')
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

# 定义期货与指数的对应关系
future_index_map = {
    'IF': app_config['data']['if_index'],  # 沪深300
    'IC': app_config['data']['ic_index'],  # 中证500
    'IH': app_config['data']['ih_index'],  # 上证50
    'IM': app_config['data']['im_index']   # 中证1000
}

# 全局变量存储最新数据
latest_data = {
    'futures': [],
    'indices': [],
    'premiums': [],
    'last_update': None
}

future = get_fut_index_name()

def fetch_data():
    """获取数据并计算升贴水"""
    try:

        res = THS_RQ(future, 'latest')
        index = THS_RQ('000300.SH,000016.SH,000905.SH,000852.SH', 'lastest_price')
        
        if res.errorcode != 0 or index.errorcode != 0:
            print(f"数据获取错误: res.errorcode={res.errorcode}, index.errorcode={index.errorcode}")
            return None
        
        futures_df = res.data
        index_df = index.data
        
        # 处理期货数据
        futures_data = []
        for _, row in futures_df.iterrows():
            futures_data.append({
                'code': row['thscode'],
                'price': row['latest'],
                'time': row['time']
            })
        
        # 处理指数数据
        indices_data = []
        for _, row in index_df.iterrows():
            indices_data.append({
                'code': row['thscode'],
                'price': row['lastest_price'],
                'time': row['time']
            })
        
        # 计算升贴水
        premiums_data = []
        for future_item in futures_data:
            future_code = future_item['code']
            future_price = future_item['price']
            
            for prefix, index_code in future_index_map.items():
                if future_code.startswith(prefix):
                    index_item = next((item for item in indices_data if item['code'] == index_code), None)
                    if index_item:
                        index_price = index_item['price']
                        premium = (future_price - index_price) / index_price * 100
                        absolute_diff = future_price - index_price
                        
                        premiums_data.append({
                            'future_code': future_code,
                            'index_code': index_code,
                            'future_price': future_price,
                            'index_price': index_price,
                            'premium': premium,
                            'absolute_diff': absolute_diff,
                            'future_time': future_item['time'],
                            'index_time': index_item['time']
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
            wait_time = int(app_config['error_handling']['connection_retry_wait'])
            print(f"等待{wait_time}秒后重试...")
            time.sleep(wait_time)
        return None

def update_data_loop():
    """后台数据更新循环"""
    while True:
        try:
            data = fetch_data()
            if data:
                global latest_data
                latest_data = data
                print(f"数据更新成功: {datetime.now().strftime('%H:%M:%S')}")
        except Exception as e:
            print(f"数据更新循环出错: {e}")
            # 根据错误类型采用不同的等待策略
            if "connection number exceeds" in str(e):
                wait_time = int(app_config['error_handling']['connection_exceeded_wait'])
                print(f"连接数超限，等待{wait_time}秒后重试...")
                time.sleep(wait_time)
            elif "your account has been loggout out" in str(e):
                wait_time = int(app_config['error_handling']['account_logout_wait'])
                print(f"账户被登出，等待{wait_time}秒后重试...")
                time.sleep(wait_time)
            else:
                wait_time = int(app_config['error_handling']['other_error_wait'])
                print(f"其他错误，等待{wait_time}秒后重试...")
                time.sleep(wait_time)
        
        # 正常情况下的更新间隔使用配置文件中的设置
        update_interval = int(app_config['app']['update_interval'])
        time.sleep(update_interval)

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
    # 启动后台数据更新线程
    update_thread = threading.Thread(target=update_data_loop, daemon=True)
    update_thread.start()
    
    # 启动Flask应用
    host = app_config['app']['host']
    port = int(app_config['app']['port'])
    debug = app_config['app']['debug'].lower() == 'true'
    
    print(f"启动Flask应用: {host}:{port}, debug={debug}")
    print(f"数据更新间隔: {app_config['app']['update_interval']}秒")
    
    app.run(debug=debug, host=host, port=port)