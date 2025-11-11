import requests
import json

# 1. 加载模型
response = requests.post("http://localhost:6006/load")
print("加载模型:", response.json())

# 2. 文字转语音
data = {
    "input": "Hello你好，欢迎使用数字学伴，我是您的助手",
    "voice": "1050",
    "prompt": "友好的",
    "language": "zh_us",
    "speed": 1.0
}

response = requests.post("http://localhost:6006/predict", json=data)

# 保存音频文件
if response.status_code == 200:
    with open("test_output.wav", "wb") as f:
        f.write(response.content)
    print("✅ 语音生成成功，保存为 test_output.wav")
else:
    print("❌ 请求失败:", response.text)





