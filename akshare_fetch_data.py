import akshare as ak
import json
import os
from datetime import datetime

def get_latest_dividend_yield(symbol="000016"):
    """
    获取指定指数的最新日期和股息率
    
    Args:
        symbol (str): 指数代码，默认为"000016"（上证50）
    
    Returns:
        dict: 包含最新日期和股息率的字典
        {
            'date': '2025-01-XX',  # 最新日期
            'dividend_yield': 3.39  # 股息率
        }
    """
    try:
        # 获取指数数据
        df = ak.stock_zh_index_value_csindex(symbol=symbol)
        
        if df.empty:
            return {'date': None, 'dividend_yield': None}
        
        # 获取最新数据（假设第一行是最新的）
        latest_data = df.iloc[0]
        
        # 提取日期和股息率
        # 注意：列名可能需要根据实际返回的数据结构调整
        date_column = None
        dividend_column = None
        
        # 查找包含日期的列
        for col in df.columns:
            if '日期' in col or 'date' in col.lower() or '时间' in col:
                date_column = col
                break
        
        # 查找包含股息率的列
        for col in df.columns:
            if '股息率2' in col or 'dividend2' in col.lower() or '收益率2' in col:
                dividend_column = col
                break
        
        if date_column and dividend_column:
            latest_date = latest_data[date_column]
            dividend_yield = latest_data[dividend_column]
            
            return {
                'date': str(latest_date),
                'dividend_yield': float(dividend_yield) if dividend_yield is not None else None
            }
        else:
            # 如果找不到对应列，返回列名信息用于调试
            return {
                'date': None,
                'dividend_yield': None,
                'available_columns': list(df.columns),
                'error': '未找到日期或股息率列'
            }
            
    except Exception as e:
        return {
            'date': None,
            'dividend_yield': None,
            'error': str(e)
        }

def save_dividend_data_to_json(index_list, save_dir="C:\\Users\\9shao02\\Desktop\\wh\\datas"):
    """
    获取多个指数的股息率数据并保存到JSON文件
    
    Args:
        index_list (list): 指数代码列表
        save_dir (str): 保存目录路径
    """
    # 确保保存目录存在
    os.makedirs(save_dir, exist_ok=True)
    
    # 固定文件名
    filename = "dividend_data.json"
    filepath = os.path.join(save_dir, filename)
    
    # 检查文件是否存在
    if os.path.exists(filepath):
        print(f"📁 将更新现有文件: {filename}")
    else:
        print(f"📁 创建新文件: {filename}")
    
    # 存储所有指数的数据
    all_data = {
        "fetch_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "indices": {}
    }
    
    print(f"开始获取 {len(index_list)} 个指数的股息率数据...")
    
    for index in index_list:
        try:
            result = get_latest_dividend_yield(index)
            
            # 添加到数据字典
            all_data["indices"][index] = {
                "date": result['date'],
                "dividend_yield": result['dividend_yield'],
                "status": "success"
            }
            
            # 打印结果
            print(f"{index} 最新日期: {result['date']}")
            print(f"{index} 股息率: {result['dividend_yield']}%")
            
            if 'error' in result:
                print(f"⚠️  {index} 错误信息: {result['error']}")
                all_data["indices"][index]["status"] = "error"
                all_data["indices"][index]["error"] = result['error']
            
        except Exception as e:
            print(f"❌ 获取 {index} 数据时出错: {e}")
            all_data["indices"][index] = {
                "date": None,
                "dividend_yield": None,
                "status": "error",
                "error": str(e)
            }
    
    # 保存到JSON文件
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 数据已成功保存到: {filepath}")
        print(f"📊 共获取 {len(index_list)} 个指数的数据")
        
        # 统计成功和失败的数量
        success_count = sum(1 for data in all_data["indices"].values() if data["status"] == "success")
        error_count = len(index_list) - success_count
        
        print(f"✅ 成功: {success_count} 个")
        print(f"❌ 失败: {error_count} 个")
        
    except Exception as e:
        print(f"❌ 保存JSON文件时出错: {e}")

# 测试函数
if __name__ == "__main__":
    # 定义要获取的指数列表
    index_list = ["000905", "000300", "000016", "000852"]
    
    # 获取数据并保存到JSON
    save_dividend_data_to_json(index_list)
    
    print("\n" + "="*50)
    print("程序执行完成！")
    