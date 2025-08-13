needed_fields = []
from config import *
import time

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

future = get_fut_index_name()
print(future)

# 定义期货与指数的对应关系
future_index_map = {
    'IF': '000300.SH',  # 沪深300
    'IC': '000905.SH',  # 中证500
    'IH': '000016.SH',  # 上证50
    'IM': '000852.SH'   # 中证1000
}

while True:
    time.sleep(1)
    try:
        res = THS_RQ(future,'latest')
        index = THS_RQ('000300.SH,000016.SH,000905.SH,000852.SH','lastest_price')
        
        # 检查是否有错误
        if res.errorcode != 0 or index.errorcode != 0:
            print(f"数据获取错误: res.errorcode={res.errorcode}, index.errorcode={index.errorcode}")
            continue
        
        # 提取数据
        futures_df = res.data
        index_df = index.data
        
        print("\n=== 当前数据 ===")
        print("指数数据:")
        print(index_df)
        print("\n期货数据:")
        print(futures_df)
        
        # 计算升贴水
        print("\n=== 升贴水分析 ===")
        for _, future_row in futures_df.iterrows():
            future_code = future_row['thscode']
            future_price = future_row['latest']
            
            # 确定对应的指数
            for prefix, index_code in future_index_map.items():
                if future_code.startswith(prefix):
                    # 找到对应的指数价格
                    index_row = index_df[index_df['thscode'] == index_code]
                    if not index_row.empty:
                        index_price = index_row.iloc[0]['lastest_price']
                        # 计算升贴水 (期货价格 - 指数价格) / 指数价格 * 100%
                        premium = (future_price - index_price) / index_price * 100
                        # 计算绝对插值 (期货价格 - 指数价格)
                        absolute_diff = future_price - index_price
                        print(f"{future_code} vs {index_code}: 期货={future_price:.2f}, 指数={index_price:.2f}, 升贴水={premium:+.2f}%, 绝对差值={absolute_diff:+.2f}")
                    break
        
        print("-" * 50)
        
    except Exception as e:
        print(f"处理数据时出错: {e}")
        continue