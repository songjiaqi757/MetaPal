from django.db import models
from django.contrib.auth.models import User


class Conversation(models.Model):
    # 对话类型枚举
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

    # 🔥 新增字段：音频时长（秒）
    audio_duration = models.FloatField(default=0.0)

    # 🔥 讯飞ISE语音评测结果字段
    ise_total_score = models.FloatField(null=True, blank=True, verbose_name="ISE总评分")
    ise_accuracy_score = models.FloatField(null=True, blank=True, verbose_name="准确度")
    ise_fluency_score = models.FloatField(null=True, blank=True, verbose_name="流利度")
    ise_integrity_score = models.FloatField(null=True, blank=True, verbose_name="完整度")
    ise_emotion_score = models.FloatField(null=True, blank=True, verbose_name="情感分数")
    ise_phone_score = models.FloatField(null=True, blank=True, verbose_name="音素分数")
    ise_tone_score = models.FloatField(null=True, blank=True, verbose_name="声调分数")
    ise_audio_duration = models.IntegerField(null=True, blank=True, verbose_name="音频时长(ms)")
    ise_is_rejected = models.BooleanField(default=False, verbose_name="是否被拒绝")
    ise_result_xml = models.TextField(null=True, blank=True, verbose_name="完整XML结果")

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
