from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views
from chat import views as chat_views
from MetaPal import media as media_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("chat/", include("chat.urls")),
    path("demo/", include("demo.urls")),
    # 认证相关URL
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html", redirect_authenticated_user=True
        ),
        name="login",
    ),
    # 简化注销 - 直接重定向到登录页
    path(
        "accounts/logout/",
        auth_views.LogoutView.as_view(next_page="/accounts/login/"),
        name="logout",
    ),
    path("accounts/register/", chat_views.register, name="register"),
    path("", RedirectView.as_view(url="/chat/")),
]

# Range-capable views: Safari/iOS needs 206 responses for audio/video.
# The views themselves only serve files while DEBUG is enabled.
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", media_views.serve_media, name="serve-media"),
    re_path(
        r"^emotion_assets/(?P<path>.*)$",
        media_views.serve_emotion_assets,
        name="serve-emotion-assets",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
