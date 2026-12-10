from .settings import *

# 开发环境覆盖设置
ALLOWED_HOSTS = ["*"]
DEBUG = True

# 在基础配置（已包含 AutoDL 自动识别的域名）之上追加本地调试来源。
# 注意：不要直接覆盖 CSRF_TRUSTED_ORIGINS，否则 AutoDL 域名会失效。
CSRF_TRUSTED_ORIGINS = list(
    dict.fromkeys(
        CSRF_TRUSTED_ORIGINS
        + [
            "http://localhost:8000",
            "http://127.0.0.1:8000",
            "http://172.25.204.124:8000",
            "http://172.25.204.124:8080",
        ]
    )
)

# 是否将识别到的情感写入对话历史（默认 False）。
# 仅用于调试分析，生产环境建议关闭。
SAVE_EMOTION_LOGS = False
