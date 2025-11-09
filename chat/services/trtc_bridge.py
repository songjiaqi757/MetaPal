# chat/services/trtc_bridge.py
import time
import hashlib
import hmac
import base64
import json
from django.conf import settings


class TRTCBridge:
    def __init__(self):
        self.config = settings.TENCENT_TRTC_CONFIG

    def generate_user_sig(self, user_id, expire=3600 * 24):
        """生成TRTC用户签名"""
        current_time = int(time.time())
        expire_time = current_time + expire

        # 简化版签名生成（生产环境请按官方文档实现）
        raw_string = f"{user_id}{self.config['SDK_APP_ID']}{current_time}{expire_time}"
        signature = hmac.new(
            self.config["SECRET_KEY"].encode("utf-8"),
            raw_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        return {
            "user_sig": signature,
            "sdk_app_id": self.config["SDK_APP_ID"],
            "user_id": str(user_id),
            "expire_time": expire_time,
        }

    def create_video_room(self, user_id, digital_human_id=None):
        """创建视频通话房间"""
        room_id = f"room_{user_id}_{int(time.time())}"

        return {
            "room_id": room_id,
            "user_sig": self.generate_user_sig(user_id),
            "digital_human_stream": digital_human_id,
        }


# 全局实例
trtc_bridge = TRTCBridge()
