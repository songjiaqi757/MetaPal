import os
from pathlib import Path
from urllib.parse import urlparse


def _env_bool(name: str, default: bool = False) -> bool:
    """读取布尔型环境变量，支持 1/true/yes/on。"""
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name: str):
    """读取逗号分隔的列表型环境变量。"""
    raw = os.environ.get(name, "")
    return [item.strip() for item in raw.split(",") if item.strip()]


BASE_DIR = Path(__file__).resolve().parent.parent

# 部署时建议通过环境变量覆盖（AutoDL 上也应设置 DJANGO_SECRET_KEY）
# 注意：使用 or 而不是 get 的默认值，避免 .env 里写成 DJANGO_SECRET_KEY= 空串时
# 把 SECRET_KEY 覆盖为空，导致 Django 抛出 ImproperlyConfigured。
SECRET_KEY = (
    os.environ.get("DJANGO_SECRET_KEY")
    or "django-insecure-MetaPal-project-2024-mac-version"
)

# AutoDL 上默认 DEBUG=True，由 runserver 直接托管静态/媒体文件；
# 如需关闭请设置 DJANGO_DEBUG=0（此时需要 nginx/whitenoise 托管静态文件）。
DEBUG = _env_bool("DJANGO_DEBUG", True)

# 是否允许写入调试追踪 JSON 文件（media/debug_traces/*.json）
# 默认关闭，设置为 True 可在需要时启用。避免在开发环境下无意生成大量文件。
ENABLE_DEBUG_TRACES = _env_bool("ENABLE_DEBUG_TRACES", False)


# ================== 🔹 AutoDL 部署自动适配 ==================
# AutoDL 实例会注入 AutoDLService6006URL / AutoDLServiceURL，例如：
#   https://u1254606-9ada-57036ced.nmb1.seetacloud.com:8443
# 这里自动解析主机名与来源，实例重建后无需手改 ALLOWED_HOSTS / CSRF。
def _autodl_service_urls():
    urls = []
    for key in (
        "AutoDLService6006URL",
        "AutoDLServiceURL",
        "AutoDLService6008URL",
        "AUTODL_SERVICE_URL",  # 手动覆盖
    ):
        value = os.environ.get(key, "").strip().rstrip("/")
        if value and value not in urls:
            urls.append(value)
    return urls


AUTODL_SERVICE_URLS = _autodl_service_urls()


# ================== 🔹 允许的主机 ==================
# 可用 DJANGO_ALLOWED_HOSTS=a.com,b.com 完全覆盖
ALLOWED_HOSTS = _env_list("DJANGO_ALLOWED_HOSTS") or [
    '172.23.166.144',           # 内网 IP（科华服务器）
    'localhost',
    '127.0.0.1',
    '172.30.174.0',             # CloudStudio 内网 IP
    '.app.cloudstudio.work',    # CloudStudio 通配符域名
    'adb0f9b7223d47928f0c11ad48ca2db3--8000.ap-shanghai2.cloudstudio.club',  # 公网域名
    '.seetacloud.com',          # AutoDL 自定义服务域名（通配符）
    '.autodl.com',
]

# 自动追加当前实例的真实域名（AutoDL 域名随实例变化）
AUTODL_HOSTS = []
for _service_url in AUTODL_SERVICE_URLS:
    _host = urlparse(_service_url).hostname
    if _host and _host not in AUTODL_HOSTS:
        AUTODL_HOSTS.append(_host)
        if _host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(_host)

# ================== 🔹 CSRF 信任的来源 ==================
# 可用 DJANGO_CSRF_TRUSTED_ORIGINS=https://a.com,https://b.com 完全覆盖
CSRF_TRUSTED_ORIGINS = _env_list("DJANGO_CSRF_TRUSTED_ORIGINS") or [
    'http://172.23.166.144:30188',
    'http://localhost:8000',
    'http://127.0.0.1:8000',
    'http://172.30.174.0:8000',
    'https://*.app.cloudstudio.work',
    'https://adb0f9b7223d47928f0c11ad48ca2db3--8000.ap-shanghai2.cloudstudio.club',
    'https://*.seetacloud.com',  # AutoDL 自定义服务（HTTPS）
]

for _service_url in AUTODL_SERVICE_URLS:
    _parsed = urlparse(_service_url)
    if _parsed.scheme and _parsed.netloc:
        _origin = f"{_parsed.scheme}://{_parsed.netloc}"
        if _origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(_origin)

# ================== 🔹 反向代理 / HTTPS ==================
# AutoDL 的自定义服务由反向代理转发到容器 6006 端口；
# 学校服务器上由 Caddy/Nginx 在 443 终结 TLS。
# 两种情况都信任代理头；本地直连时保持关闭，避免被伪造。
BEHIND_TLS_PROXY = _env_bool("DJANGO_BEHIND_TLS_PROXY", False)
if AUTODL_SERVICE_URLS or BEHIND_TLS_PROXY:
    USE_X_FORWARDED_HOST = _env_bool("DJANGO_USE_X_FORWARDED_HOST", True)
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# HTTPS 部署时设置 DJANGO_SECURE_COOKIES=1；本地 HTTP 调试保持 0。
SECURE_COOKIES = _env_bool(
    "DJANGO_SECURE_COOKIES", bool(AUTODL_SERVICE_URLS) or BEHIND_TLS_PROXY
)
SESSION_COOKIE_SECURE = SECURE_COOKIES
CSRF_COOKIE_SECURE = SECURE_COOKIES
SESSION_COOKIE_SAMESITE = os.environ.get(
    "DJANGO_SESSION_COOKIE_SAMESITE", "None" if SECURE_COOKIES else "Lax"
)
CSRF_COOKIE_SAMESITE = os.environ.get(
    "DJANGO_CSRF_COOKIE_SAMESITE", "None" if SECURE_COOKIES else "Lax"
)

# 应用程序
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "chat",
    "demo",
    "django_extensions",
]

# ================== 🔹 iframe 嵌入白名单 ==================
# Django 默认返回 X-Frame-Options: DENY，会拒绝所有 iframe（包括同源）。
# 学伴页面需要被课堂/学校门户等父页面嵌入，因此改用 CSP frame-ancestors：
#   DJANGO_FRAME_ANCESTORS=*
#       允许任意父页面（默认值，适合演示；存在点击劫持风险）。
#   DJANGO_FRAME_ANCESTORS=https://lms.example.edu.cn,https://portal.example.edu.cn
#       只允许列出的来源（生产环境推荐）。
#   DJANGO_FRAME_ANCESTORS=self   仅同源嵌入。
#   DJANGO_FRAME_ANCESTORS=none   禁止任何嵌入。
def _frame_ancestors():
    items = _env_list("DJANGO_FRAME_ANCESTORS")
    if not items:
        return ["*"]

    normalized = []
    for item in items:
        # 避免通过环境变量注入非法响应头。
        if not item or any(ch in item for ch in "\r\n"):
            continue
        lowered = item.lower()
        if lowered in {"self", "'self'"}:
            normalized.append("'self'")
        elif lowered in {"none", "'none'"}:
            # CSP 要求 'none' 必须单独出现，混用时按“禁止嵌入”处理。
            return ["'none'"]
        elif item == "*":
            # 通配符单独生效，无需再列其他来源。
            return ["*"]
        else:
            normalized.append(item)
    return normalized or ["*"]


FRAME_ANCESTORS = _frame_ancestors()

# 中间件
MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "MetaPal.middleware.FrameAncestorsMiddleware",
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
STATIC_ROOT = (
    os.environ.get("METAPAL_STATIC_ROOT")
    or os.path.join(BASE_DIR, "staticfiles")
)

# 媒体文件（TTS 音频、调试轨迹、情感状态等）
# AutoDL 系统盘较小，可指向数据盘：
#   export METAPAL_MEDIA_ROOT=/root/autodl-tmp/MetaPal/media
MEDIA_URL = "/media/"
MEDIA_ROOT = (
    os.environ.get("METAPAL_MEDIA_ROOT")
    or os.path.join(BASE_DIR, "media")
)

# 登录配置
LOGIN_REDIRECT_URL = "/chat/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
LOGIN_URL = "/accounts/login/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ================== 🔹 CORS 配置 ==================
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOWED_ORIGINS = [
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://172.30.174.0:8000",
    'http://172.23.166.144:30188',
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

# 你的 API Key（部署时建议用环境变量覆盖，避免密钥进入代码库）
ZHIPU_API_KEY = (
    os.environ.get("ZHIPU_API_KEY")
    or "ef7afb499634472e95848f76ed706ce4.KDcQbkINvZuWkUj6"
)

# Deepseek API Key
DEEPSEEK_API_KEY = (
    os.environ.get("DEEPSEEK_API_KEY")
    or "sk-3763c990472343749048edbe8cece233"
)
DEEPSEEK_BASE_URL = (
    os.environ.get("DEEPSEEK_BASE_URL") or "https://api.deepseek.com"
)
DEEPSEEK_MODEL = os.environ.get("DEEPSEEK_MODEL") or "deepseek-chat"

# 讯飞ISE语音评测配置
XUNFEI_ISE_APP_ID = os.environ.get("XUNFEI_ISE_APP_ID") or "365937d9"
XUNFEI_ISE_API_KEY = (
    os.environ.get("XUNFEI_ISE_API_KEY")
    or "418c0c913acca49edc1cd546bef31aa4"
)
XUNFEI_ISE_API_SECRET = (
    os.environ.get("XUNFEI_ISE_API_SECRET")
    or "NzQ5ZTg0MmIxMTg2MzY2MDE3NTE1YzA3"
)
XUNFEI_ISE_WS_URL = "wss://ise-api.xfyun.cn/v2/open-ise"

# 数字人 / OpenAvatarChat 服务地址（若单独部署，可用环境变量覆盖）
OPENAVATARCHAT_URL = (
    os.environ.get("OPENAVATARCHAT_URL")
    or "http://localhost:8282/gradio"
)

# 情感识别模型路径（可选；留空则使用 emotion-recognition/ 下的默认文件）
EMOTION_MODEL_PATH = os.environ.get("EMOTION_MODEL_PATH", "")
MEDIAPIPE_FACE_LANDMARKER_PATH = os.environ.get(
    "MEDIAPIPE_FACE_LANDMARKER_PATH", ""
)

# 是否将识别到的情感写入对话历史（调试分析用，生产环境建议关闭）
SAVE_EMOTION_LOGS = _env_bool("SAVE_EMOTION_LOGS", False)
