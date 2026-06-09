from django.urls import path
from . import views

urlpatterns = [
    # 主页使用自动登录版本
    path("", views.chat_home_public, name="chat_home"),
    # 注册和登录相关
    path("register/", views.register, name="register"),
    path("logout/", views.custom_logout, name="logout"),
    # 会话相关
    path("<int:conversation_id>/", views.chat_session, name="chat_session"),
    path(
        "get_conversation/<int:conversation_id>/",
        views.get_conversation,
        name="get_conversation",
    ),
    # 消息相关
    path("send_message/", views.send_message, name="send_message"),
    path("text_to_speech/", views.text_to_speech, name="text_to_speech"),
    path("new_chat/", views.create_new_chat, name="create_new_chat"),
    # 删除对话路由
    path("delete_conversation/", views.delete_conversation, name="delete_conversation"),
    # Live2D 数字人音频生成 API
    path(
        "api/generate-audio/",
        views.generate_audio_api,
        name="generate_audio_api",
    ),
    # ========== 新增：字幕生成API ==========
    path(
        "api/generate_subtitles/",
        views.generate_subtitles_api,
        name="generate_subtitles",
    ),
    # 情感识别单帧分析 API
    path(
        "api/emotion/analyze/",
        views.analyze_frame,
        name="analyze_frame",
    ),
    path(
        "api/emotion/latest/",
        views.latest_emotion_state,
        name="latest_emotion_state",
    ),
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
        "digital_human/prepare_user_turn/",
        views.prepare_digital_human_user_turn,
        name="prepare_digital_human_user_turn",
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
    # ========== 新增：交互特效触发API ==========
    path(
        "api/trigger_effect/",
        views.trigger_interaction_effect,
        name="trigger_interaction_effect",
    ),
    # ========== 新增：讯飞ISE语音评测API ==========
    path(
        "api/ise-auth-token/",
        views.get_ise_auth_token,
        name="get_ise_auth_token",
    ),
    path(
        "api/save-ise-result/",
        views.save_ise_result,
        name="save_ise_result",
    ),
]
