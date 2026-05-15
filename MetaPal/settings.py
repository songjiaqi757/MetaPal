import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-MetaPal-project-2024-mac-version"

DEBUG = True

# ================== 🔹 自动适配 CloudStudio & 本地域名 ==================
current_host = os.environ.get("HTTP_HOST") or os.environ.get("HTTP_X_FORWARDED_HOST")
if current_host:
    # 去掉端口（如果有）
    current_host = current_host.split(":")[0]
    ALLOWED_HOSTS = [
        current_host,
        ".app.cloudstudio.work",
        "localhost",
        "127.0.0.1",
        "172.30.174.0",
    ]
else:
    ALLOWED_HOSTS = [".app.cloudstudio.work", "localhost", "127.0.0.1", "172.30.174.0"]

# ✅ 自动生成 CSRF_TRUSTED_ORIGINS，包括当前公网域名
CSRF_TRUSTED_ORIGINS = []

# 把 ALLOWED_HOSTS 里属于 CloudStudio 的域名转成 https://xxx.app.cloudstudio.work 格式
for host in ALLOWED_HOSTS:
    if host.startswith("."):
        # 通配符域名
        CSRF_TRUSTED_ORIGINS.append(f"https://*{host}")
    elif ".app.cloudstudio.work" in host:
        CSRF_TRUSTED_ORIGINS.append(f"https://{host}")

# 本地调试也加入
CSRF_TRUSTED_ORIGINS += ["http://localhost", "http://127.0.0.1", "http://172.30.174.0"]

# ================== 🔹 手动追加新的公网地址 ==================
NEW_PUBLIC_HOST = "adb0f9b7223d47928f0c11ad48ca2db3--8000.ap-shanghai2.cloudstudio.club"

if NEW_PUBLIC_HOST not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(NEW_PUBLIC_HOST)

new_origin = f"https://{NEW_PUBLIC_HOST}"
if new_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(new_origin)
# ============================================================

# 应用程序
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",  # CORS 支持
    "chat",  # 你的聊天应用
    "demo",  # 演示应用
]

# 中间件
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "MetaPal.urls"

# 模板设置
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "MetaPal.wsgi.application"

# 数据库
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# 密码验证
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# 国际化
LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

# 静态文件
STATIC_URL = "/static/"
STATICFILES_DIRS = [os.path.join(BASE_DIR, "static")]
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")

# 媒体文件
MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# 登录配置
LOGIN_REDIRECT_URL = "/chat/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
LOGIN_URL = "/accounts/login/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ================== 🔹 CORS 配置 ==================
CORS_ALLOW_ALL_ORIGINS = True  # 开发阶段允许所有
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://172.30.174.0:8000",
]
CORS_ALLOW_METHODS = ["DELETE", "GET", "OPTIONS", "PATCH", "POST", "PUT"]
CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]
CORS_ALLOW_CREDENTIALS = True
# ==================================================

# 你的 API Key
ZHIPU_API_KEY = "ef7afb499634472e95848f76ed706ce4.KDcQbkINvZuWkUj6"

# Deepseek API Key：优先使用环境变量，不建议直接把真实密钥提交到代码库。
# 你可以在部署环境中设置环境变量 `DEEPSEEK_API_KEY`，否则会回落到下面的默认值（你提供的）。
DEEPSEEK_API_KEY = os.environ.get(
    "DEEPSEEK_API_KEY",
    "sk-3763c990472343749048edbe8cece233",
)

# ================== 🔹 讯飞ISE语音评测配置 ==================
XUNFEI_ISE_APP_ID = os.environ.get("XUNFEI_ISE_APP_ID", "365937d9")
XUNFEI_ISE_API_KEY = os.environ.get(
    "XUNFEI_ISE_API_KEY", "418c0c913acca49edc1cd546bef31aa4"
)
XUNFEI_ISE_API_SECRET = os.environ.get(
    "XUNFEI_ISE_API_SECRET", "NzQ5ZTg0MmIxMTg2MzY2MDE3NTE1YzA3"
)
XUNFEI_ISE_WS_URL = "wss://ise-api.xfyun.cn/v2/open-ise"
# ============================================================
