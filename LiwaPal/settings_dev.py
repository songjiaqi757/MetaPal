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
