#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试脚本：检查期货最后交易日获取问题
"""
 
import rqdatac as rq
import pandas as pd

# 初始化 rqdatac
rq.init('license','FTp2uHaRsHQhI9XoFCwKkJNyYdaZ9f6oMHT4kPr1Pq95n2VHHH_KnxinjLrktuwQ1AuW72X5vSrS01MGqOw8OWRD8W3B_EWHNBWGz5vE2A3cLKxEz25vNYeXIbzDbt5v8crTY1OOkjjypfOnfnItH5r95_8C3ck0QmGHgMyMbTw=U_T-NcVYHMdYw9LovsISVLqco69JY8b6093uhl6PUG4S2gEXQOO_RAuTwjbFEK-GXnzutyBAP-s-3JpXpkjdnfQ96Ypjzl6J1DULxSGzqWQo6LWJwVw8YB125DfT5oSHqk9lUsgriFojSQqG92uKh8HKpZK4fVvNhp3Lv2U410c=')

def debug_last_trading_dates():
    """调试最后交易日获取问题"""
    print("🔍 开始调试最后交易日获取问题...")
    
    try:
        # 1. 检查 rq.all_instruments 返回的数据结构
        print("\n1️⃣ 检查 rq.all_instruments 返回的数据结构:")
        all_instruments = rq.all_instruments(type='Future', market='cn', date='20250813')
        print(f"总期货合约数量: {len(all_instruments)}")
        print(f"列名: {list(all_instruments.columns)}")
        
        # 2. 检查前几行数据
        print("\n2️⃣ 检查前几行数据:")
        print(all_instruments.head())
        
        # 3. 检查是否包含 ths_last_td_date_future 字段
        print("\n3️⃣ 检查是否包含 ths_last_td_date_future 字段:")
        if 'ths_last_td_date_future' in all_instruments.columns:
            print("✅ 找到 ths_last_td_date_future 字段")
            # 检查该字段的数据
            print("ths_last_td_date_future 字段数据示例:")
            print(all_instruments['ths_last_td_date_future'].head(10))
        else:
            print("❌ 未找到 ths_last_td_date_future 字段")
            print("可用的日期相关字段:")
            date_columns = [col for col in all_instruments.columns if 'date' in col.lower() or 'maturity' in col.lower()]
            for col in date_columns:
                print(f"  - {col}: {all_instruments[col].head(3).tolist()}")
        
        # 4. 检查指数期货数据
        print("\n4️⃣ 检查指数期货数据:")
        index_future = all_instruments[
            (all_instruments['order_book_id'].str.contains('IF')) |
            (all_instruments['order_book_id'].str.contains('IC')) |
            (all_instruments['order_book_id'].str.contains('IM')) |
            (all_instruments['order_book_id'].str.contains('IH'))
        ]
        index_future = index_future[index_future['order_book_id'].str.len() == 6]
        print(f"指数期货合约数量: {len(index_future)}")
        
        if len(index_future) > 0:
            print("指数期货合约示例:")
            print(index_future[['order_book_id', 'maturity_date']].head())
            
            # 检查是否有 ths_last_td_date_future 字段
            if 'ths_last_td_date_future' in index_future.columns:
                print("\nths_last_td_date_future 数据:")
                print(index_future[['order_book_id', 'ths_last_td_date_future']].head())
            else:
                print("\n❌ 指数期货数据中没有 ths_last_td_date_future 字段")
        
        # 5. 尝试其他可能的字段名
        print("\n5️⃣ 尝试其他可能的字段名:")
        possible_fields = ['last_trading_date', 'last_td_date', 'trading_end_date', 'expiry_date']
        for field in possible_fields:
            if field in all_instruments.columns:
                print(f"✅ 找到 {field} 字段")
                sample_data = all_instruments[field].dropna().head(3)
                print(f"  {field} 数据示例: {sample_data.tolist()}")
            else:
                print(f"❌ 未找到 {field} 字段")
        
        # 6. 检查数据类型
        print("\n6️⃣ 检查数据类型:")
        if len(index_future) > 0:
            for col in index_future.columns:
                if 'date' in col.lower():
                    print(f"{col}: {index_future[col].dtype}")
                    print(f"  非空值数量: {index_future[col].notna().sum()}")
                    print(f"  空值数量: {index_future[col].isna().sum()}")
        
    except Exception as e:
        print(f"❌ 调试过程中出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_last_trading_dates() 