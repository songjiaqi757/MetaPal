# chat/services/digital_human.py
import time
import hashlib
import hmac
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class DigitalHumanService:
    def __init__(self):
        self.current_expression = "neutral"
        self.is_speaking = False
        self.is_video_active = False
        self.current_session_id = None

    def update_expression(self, expression):
        """更新数字人表情"""
        valid_expressions = ["neutral", "happy", "sad", "surprised", "speaking"]
        if expression in valid_expressions:
            self.current_expression = expression
            return True
        return False

    def start_speaking(self):
        """开始说话动画"""
        self.is_speaking = True
        self.update_expression("speaking")

    def stop_speaking(self):
        """停止说话动画"""
        self.is_speaking = False
        self.update_expression("neutral")

    def get_digital_human_state(self):
        """获取数字人状态"""
        return {
            "expression": self.current_expression,
            "is_speaking": self.is_speaking,
            "is_video_active": self.is_video_active,
            "session_id": self.current_session_id,
        }

    # ==================== 新增视频通话功能 ====================

    def generate_user_sig(self, user_id, expire=3600 * 24):
        """生成TRTC用户签名"""
        try:
            current_time = int(time.time())
            expire_time = current_time + expire

            trtc_config = getattr(settings, "TENCENT_TRTC_CONFIG", {})
            sdk_app_id = trtc_config.get("SDK_APP_ID", "1600112397")
            secret_key = trtc_config.get(
                "SECRET_KEY",
                "16bc1a97dc57b231f22d7b44860957942eaeaac56123b7227635860b38d41e3d",
            )

            # 简化版签名生成
            raw_string = f"{user_id}{sdk_app_id}{current_time}{expire_time}"
            signature = hmac.new(
                secret_key.encode("utf-8"), raw_string.encode("utf-8"), hashlib.sha256
            ).hexdigest()

            return {
                "user_sig": signature,
                "sdk_app_id": sdk_app_id,
                "user_id": str(user_id),
                "expire_time": expire_time,
            }
        except Exception as e:
            logger.error(f"生成用户签名失败: {str(e)}")
            return self._get_fallback_sig(user_id)

    def _get_fallback_sig(self, user_id):
        """备用签名生成"""
        return {
            "user_sig": f"fallback_sig_{user_id}_{int(time.time())}",
            "sdk_app_id": "1600112397",
            "user_id": str(user_id),
            "expire_time": int(time.time()) + 3600 * 24,
        }

    def create_video_room(self, user_id):
        """创建视频通话房间"""
        room_id = f"digital_human_{user_id}_{int(time.time())}"
        return {"room_id": room_id, "user_sig": self.generate_user_sig(user_id)}

    def generate_digital_human_stream(self, text, session_id=None):
        """
        生成数字人视频流
        基于文本内容生成相应的数字人响应
        """
        try:
            self.current_session_id = session_id
            self.is_video_active = True

            # 根据文本内容调整表情
            if any(word in text.lower() for word in ["高兴", "开心", "哈哈", "笑"]):
                self.update_expression("happy")
            elif any(word in text.lower() for word in ["悲伤", "难过", "伤心"]):
                self.update_expression("sad")
            elif any(word in text.lower() for word in ["惊讶", "惊奇", "哇"]):
                self.update_expression("surprised")
            else:
                self.update_expression("neutral")

            # 开始说话动画
            self.start_speaking()

            # 模拟说话持续时间（根据文本长度）
            speaking_duration = min(len(text) * 0.1, 5)  # 最大5秒

            return {
                "type": "interactive",
                "session_id": session_id,
                "status": "speaking",
                "config": {
                    "video_source": "digital_human_avatar",
                    "audio_enabled": True,
                    "video_enabled": True,
                    "interactive": True,
                    "expression": self.current_expression,
                    "speaking_duration": speaking_duration,
                },
                "visual_feedback": {
                    "lip_sync": True,
                    "facial_expression": self.current_expression,
                    "head_movement": True,
                    "gestures": "minimal",
                },
            }

        except Exception as e:
            logger.error(f"生成数字人流失败: {str(e)}")
            return self._get_fallback_stream(session_id)

    def _get_fallback_stream(self, session_id):
        """备用流配置"""
        return {
            "type": "fallback",
            "session_id": session_id,
            "status": "available",
            "config": {
                "video_source": "static_avatar",
                "audio_enabled": True,
                "video_enabled": True,
                "interactive": False,
            },
        }

    def stop_video_stream(self):
        """停止视频流"""
        self.is_video_active = False
        self.stop_speaking()
        self.current_session_id = None

        return {"status": "stopped", "message": "数字人视频流已停止"}

    def process_user_input(self, user_message, session_id=None):
        """
        处理用户输入并生成数字人响应
        集成到视频通话中
        """
        try:
            # 更新会话ID
            self.current_session_id = session_id

            # 生成数字人视频流响应
            stream_response = self.generate_digital_human_stream(
                user_message, session_id
            )

            # 模拟说话结束（在实际应用中应该由音频播放完毕触发）
            def schedule_speech_stop(duration):
                import threading

                def stop_speech():
                    time.sleep(duration)
                    self.stop_speaking()

                threading.Thread(target=stop_speech).start()

            speaking_duration = stream_response.get("config", {}).get(
                "speaking_duration", 3
            )
            schedule_speech_stop(speaking_duration)

            return {
                "success": True,
                "stream_config": stream_response,
                "digital_human_state": self.get_digital_human_state(),
            }

        except Exception as e:
            logger.error(f"处理用户输入失败: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "stream_config": self._get_fallback_stream(session_id),
            }

    def get_video_call_status(self):
        """获取视频通话状态"""
        return {
            "video_active": self.is_video_active,
            "speaking": self.is_speaking,
            "expression": self.current_expression,
            "session_id": self.current_session_id,
            "timestamp": time.time(),
        }


# 全局实例
digital_human_service = DigitalHumanService()
