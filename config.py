from sqlalchemy import create_engine
from iFinDPy import *
import tushare as ts
import pandas as pd
pd.set_option('expand_frame_repr', False)  # 当列太多时不换行
pd.set_option('display.max_rows', 5000)  # 最多显示数据的行数

from jqdatasdk import *
import jqdatasdk as jq


import rqdatac as rq


rq.init("your token")

# if __name__ == '__main__':
#     # from functions.core.sql_manage import *
#     # # 测试 sql 连接情况
#     # test_sql_connection(sql_engine)
#     # # 测试 tushare 登录情况
#     # test_tushare_data(ts_pro)
#     print(thsLogin)
