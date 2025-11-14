#!/usr/bin/env python3
import os
import time
import random
import requests
import pathlib

# 公网地址建议设为轻量健康检查接口（返回 204/OK），可多个逗号分隔
HEARTBEAT_URLS = os.getenv("HEARTBEAT_URLS",
    "https://lnqnfd-olqbri-8000.app.cloudstudio.work/healthz/").split(",")

# 容器本地地址（触发内部网络/端口活动），按你的端口替换
LOCAL_URLS = os.getenv("LOCAL_URLS",
    "http://127.0.0.1:8000/healthz").split(",")

# 间隔与抖动（秒）
INTERVAL = int(os.getenv("INTERVAL", "120"))  # 2分钟，需小于闲置阈值（你看到的是5分钟）
JITTER = int(os.getenv("JITTER", "30"))       # 0~30秒随机抖动

# 工作空间保活文件（触发文件变动）
TOUCH_FILE = os.getenv("TOUCH_FILE", "/workspace/.keepalive/heartbeat.log")

def send(session, url):
    url = url.strip()
    if not url:
        return None, None
    try:
        resp = session.head(url, timeout=8, allow_redirects=False)
        if resp.status_code in (405, 501):
            resp = session.get(url, timeout=8, allow_redirects=False)
        return url, resp.status_code
    except Exception as e:
        return url, f"ERROR: {e}"

def touch(path):
    try:
        p = pathlib.Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} keepalive")
        return True
    except Exception as e:
        print(f"touch error: {e}")
        return False

def heartbeat():
    session = requests.Session()
    session.headers.update({
        "User-Agent": "CloudKeepalive/1.0",
        "Accept": "*/*",
        "Connection": "close",
    })
    while True:
        results = []
        # 公网心跳
        for u in HEARTBEAT_URLS:
            r = send(session, u)
            if r[0]:
                results.append(r)
        # 容器本地心跳
        for u in LOCAL_URLS:
            r = send(session, u)
            if r[0]:
                results.append(r)
        # 文件变动
        touched = touch(TOUCH_FILE)

        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] results={results}, touch={touched}")

        sleep_for = INTERVAL + random.randint(0, JITTER)
        time.sleep(sleep_for)

if __name__ == "__main__":
    heartbeat()
