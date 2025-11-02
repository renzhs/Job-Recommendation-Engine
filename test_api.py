import requests
import json

# Boss直聘API配置
BASE_URL = "https://www.zhipin.com/wapi/zpgeek/search/joblist.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Referer": "https://www.zhipin.com/"
}

def test_api():
    print("测试Boss直聘API请求...")
    try:
        params = {
            "query": "Python",
            "city": "101010100",  # 北京
            "page": 1,
            "ka": "page-1"
        }
        
        response = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=10)
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"JSON解析成功: {json.dumps(data, ensure_ascii=False, indent=2)}")
            except json.JSONDecodeError as e:
                print(f"JSON解析失败: {e}")
        else:
            print(f"请求失败，状态码: {response.status_code}")
            
    except Exception as e:
        print(f"请求发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api()