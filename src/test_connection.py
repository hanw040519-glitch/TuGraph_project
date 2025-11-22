import requests
import json

TUGRAPH_HOST = "127.0.0.1"
TUGRAPH_PORT = 7071
USERNAME = "admin"
PASSWORD = "73@TuGraph"

def test_connection():
    print("测试TuGraph连接")
    
    login_url = f"http://{TUGRAPH_HOST}:{TUGRAPH_PORT}/login"
    login_data = {"user": USERNAME, "password": PASSWORD}
    
    try:
        response = requests.post(login_url, json=login_data, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            token = result.get("jwt")
            print("连接成功")
            print(f"Token: {token[:50]}...")
            
            test_query(token)
            return True
        else:
            print(f"登录失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False
            
    except Exception as e:
        print(f"连接失败: {str(e)}")
        return False

def test_query(token):
    print("\n测试Cypher查询")
    
    cypher_url = f"http://{TUGRAPH_HOST}:{TUGRAPH_PORT}/cypher"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    cypher_query = {
        "graph": "default",
        "script": "CALL dbms.graph.listGraphs()"
    }
    
    try:
        response = requests.post(cypher_url, headers=headers, json=cypher_query, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print("查询成功")
            print(f"可用图数据库: {json.dumps(result, indent=2, ensure_ascii=False)}")
        else:
            print(f"查询失败: {response.status_code}")
            print(f"响应: {response.text}")
            
    except Exception as e:
        print(f"查询异常: {str(e)}")

if __name__ == "__main__":
    test_connection()
    print("\n测试完成")