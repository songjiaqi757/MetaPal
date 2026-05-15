from .settings import *

# 开发环境覆盖设置
ALLOWED_HOSTS = ["*"]
DEBUG = True

# 如果需要，可以禁用CSRF保护（仅开发）
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://172.25.204.124:8000",
    "http://172.25.204.124:8080",
]

# 是否将识别到的情感写入对话历史（默认 False）。
# 仅用于调试分析，生产环境建议关闭。
SAVE_EMOTION_LOGS = False
