from iFinDPy import *
import time

def test_ifind_login():
    print("=== iFinD登录测试 ===")
    
    # 测试账号1
    print("测试账号1: xzsmjj001")
    try:
        result1 = THS_iFinDLogin("xzsmjj001","tUk6aHkd")
        print(f"登录结果: {result1}")
        if result1 == 0:
            print("✓ 账号1登录成功")
        else:
            print(f"✗ 账号1登录失败，错误码: {result1}")
    except Exception as e:
        print(f"账号1登录异常: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试账号2
    print("测试账号2: cdyhapi001")
    try:
        result2 = THS_iFinDLogin("cdyhapi001","2w12mPeP")
        print(f"登录结果: {result2}")
        if result2 == 0:
            print("✓ 账号2登录成功")
        else:
            print(f"✗ 账号2登录失败，错误码: {result2}")
    except Exception as e:
        print(f"账号2登录异常: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试网络连接
    print("测试网络连接...")
    try:
        # 尝试获取一个简单的数据来测试连接
        test_data = THS_DateSerial('20240101', '20240102', '', '')
        print(f"网络连接测试结果: {test_data}")
        if test_data is not None and len(test_data) > 0:
            print("✓ 网络连接正常")
        else:
            print("✗ 网络连接异常")
    except Exception as e:
        print(f"网络连接测试异常: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 检查iFinD版本
    try:
        # 尝试获取一些基本信息
        print("尝试获取iFinD基本信息...")
        # 这里可以尝试其他函数来测试连接状态
    except Exception as e:
        print(f"获取版本信息异常: {e}")
    
    print("\n" + "="*50 + "\n")
    print("=== 问题诊断建议 ===")
    print("1. 检查iFinD客户端是否已启动")
    print("2. 检查网络连接是否正常")
    print("3. 检查账号密码是否正确")
    print("4. 检查账号是否有API访问权限")
    print("5. 尝试重启iFinD客户端")

if __name__ == "__main__":
    test_ifind_login() 