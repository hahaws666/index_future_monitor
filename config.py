from sqlalchemy import create_engine
from iFinDPy import *
import tushare as ts
import pandas as pd
pd.set_option('expand_frame_repr', False)  # 当列太多时不换行
pd.set_option('display.max_rows', 5000)  # 最多显示数据的行数

from jqdatasdk import *
import jqdatasdk as jq


import rqdatac as rq


# # 连接sql
# sql_engine = create_engine("mysql+pymysql://remote_user:sql9shao168@192.168.110.230:3306/findatabase?charset=utf8mb4")

# # 连接tushare  ，获取数据的时候pro作为参数传入
# ts_pro = ts.pro_api('7a37c632fd0bea6ef7c085f4f3496237f32b54c31481f3bf5dcc5e1d')

# 连接ifind  ,登录后无需传参 ，直接获取
# thsLogin = THS_iFinDLogin("xzsmjj001","tUk6aHkd")
# thsLogin = THS_iFinDLogin("sdyhsm007","MRty22SD")

# # 连接joinquant
# account = '13564766872'
# password = 'Gtjaqh@123'
# joinquant = jq.auth(account,password) 

# # 连接rqdatac
ricequant = rq.init('license','FTp2uHaRsHQhI9XoFCwKkJNyYdaZ9f6oMHT4kPr1Pq95n2VHHH_KnxinjLrktuwQ1AuW72X5vSrS01MGqOw8OWRD8W3B_EWHNBWGz5vE2A3cLKxEz25vNYeXIbzDbt5v8crTY1OOkjjypfOnfnItH5r95_8C3ck0QmGHgMyMbTw=U_T-NcVYHMdYw9LovsISVLqco69JY8b6093uhl6PUG4S2gEXQOO_RAuTwjbFEK-GXnzutyBAP-s-3JpXpkjdnfQ96Ypjzl6J1DULxSGzqWQo6LWJwVw8YB125DfT5oSHqk9lUsgriFojSQqG92uKh8HKpZK4fVvNhp3Lv2U410c=')  # 初始化


# if __name__ == '__main__':
#     # from functions.core.sql_manage import *
#     # # 测试 sql 连接情况
#     # test_sql_connection(sql_engine)
#     # # 测试 tushare 登录情况
#     # test_tushare_data(ts_pro)
#     print(thsLogin)
