from django.db import models
from django.contrib.auth.models import User

# class Conversation(models.Model):
#     user = models.ForeignKey(User, on_delete=models.CASCADE)
#     title = models.CharField(max_length=200)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)


#     def __str__(self):
#         return f"{self.title} - {self.user.username}"
# chat/models.py
class Conversation(models.Model):
    # 添加对话类型字段
    CONVERSATION_TYPES = [
        ("text", "文字对话"),
        ("video_call", "视频通话"),
        ("voice_call", "语音通话"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="conversations"
    )
    title = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # 新增字段
    conversation_type = models.CharField(
        max_length=20, choices=CONVERSATION_TYPES, default="text"
    )

    def __str__(self):
        return f"{self.title} ({self.user.username})"

    class Meta:
        ordering = ["-updated_at"]


class Message(models.Model):
    MESSAGE_TYPES = [
        ("user", "用户消息"),
        ("assistant", "助手回复"),
        ("system", "系统消息"),
    ]

    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="messages"
    )
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES)
    content = models.TextField()
    audio_url = models.URLField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["timestamp"]

    def __str__(self):
        return f"{self.message_type}: {self.content[:50]}"


class VoiceSettings(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    voice_speed = models.FloatField(default=1.0)
    voice_pitch = models.FloatField(default=1.0)
    voice_style = models.CharField(max_length=50, default="friendly")

    def __str__(self):
        return f"{self.user.username} 的语音设置"
