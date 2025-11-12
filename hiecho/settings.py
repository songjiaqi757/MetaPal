import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-hiecho-project-2024-mac-version"

DEBUG = True

# ALLOWED_HOSTS = ["localhost", "127.0.0.1", "0.0.0.0"]
ALLOWED_HOSTS = ["*"]  # 开发阶段允许所有主机访问

# ✅ 添加 CORS 支持
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",  # ✅ 新增 CORS 支持
    "chat",
]

# ✅ 更新中间件顺序（CorsMiddleware 要放在最前面）
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # ✅ 新增 CORS 中间件
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "hiecho.urls"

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

WSGI_APPLICATION = "hiecho.wsgi.application"

# ✅ 使用 SQLite - 简单可靠
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

# ✅ 静态文件配置 - 修复路径问题
STATIC_URL = "/static/"
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "static"),  # 开发环境的静态文件目录
]
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")  # 生产环境收集静态文件的目录

MEDIA_URL = "/media/"
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# 认证重定向设置
LOGIN_REDIRECT_URL = "/chat/"  # 登录后跳转到聊天页面
LOGOUT_REDIRECT_URL = "/accounts/login/"  # 注销后跳转到登录页面
LOGIN_URL = "/accounts/login/"  # 需要登录时的跳转页面

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ✅ CORS 配置 - 允许前端访问 API
CORS_ALLOW_ALL_ORIGINS = True  # 开发环境允许所有来源

# 或者指定具体的前端地址（推荐用于生产环境）
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

# ✅ 允许的请求方法
CORS_ALLOW_METHODS = [
    "DELETE",
    "GET",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
]

# ✅ 允许的请求头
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

# ✅ 允许携带认证信息（如果需要）
CORS_ALLOW_CREDENTIALS = True

# ✅ CSRF 信任的源（如果前端在不同端口）
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]

ZHIPU_API_KEY = "ef7afb499634472e95848f76ed706ce4.KDcQbkINvZuWkUj6"
