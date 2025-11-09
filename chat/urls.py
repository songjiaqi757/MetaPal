from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat_home, name="chat_home"),
    path("register/", views.register, name="register"),
    path("<int:conversation_id>/", views.chat_session, name="chat_session"),
    path(
        "get_conversation/<int:conversation_id>/",
        views.get_conversation,
        name="get_conversation",
    ),  # 新增
    path("send_message/", views.send_message, name="send_message"),
    path("text_to_speech/", views.text_to_speech, name="text_to_speech"),
    path("new_chat/", views.create_new_chat, name="create_new_chat"),
    # ... 现有路由 ...
    # 数字人视频通话路由
    path(
        "digital_human/start_video_call/",
        views.start_digital_human_video_call,
        name="start_digital_human_video_call",
    ),
    path(
        "digital_human/video_response/",
        views.digital_human_video_response,
        name="digital_human_video_response",
    ),
    path(
        "digital_human/end_call/",
        views.end_digital_human_call,
        name="end_digital_human_call",
    ),
    path(
        "digital_human/status/",
        views.get_digital_human_status,
        name="get_digital_human_status",
    ),
]
