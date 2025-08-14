import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import *
from datetime import datetime, timedelta


def get_future_last_trading_dates():
    """获取期货合约的最后交易日信息"""
    try:
        today = datetime.now().date()
        print(today)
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
                    last_trading_date = maturity_date - timedelta(days=3)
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


if __name__ == "__main__":
    print(get_future_last_trading_dates())