#!/usr/bin/env python3
import time
import requests

# 你的 Django 公网地址（确保 runserver 绑定 0.0.0.0 才能被公网访问）
HEARTBEAT_URL = "https://lnqnfd-olqbri-8000.app.cloudstudio.work/"

# 心跳间隔（秒）——建议 60 或 120 秒
INTERVAL = 1200  

def heartbeat():
    while True:
        try:
            resp = requests.get(HEARTBEAT_URL, timeout=10)
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Heartbeat sent to {HEARTBEAT_URL}, status={resp.status_code}")
        except Exception as e:
            print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Heartbeat failed: {e}")
        time.sleep(INTERVAL)

if __name__ == "__main__":
    heartbeat()
