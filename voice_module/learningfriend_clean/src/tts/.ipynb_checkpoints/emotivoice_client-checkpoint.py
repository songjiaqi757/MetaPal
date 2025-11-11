"""
EmotiVoice TTS 客户端
调用运行中的 EmotiVoice TTS API 服务
"""

import logging
import requests
import numpy as np
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class EmotiVoiceClient:
    """EmotiVoice TTS 服务客户端"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化 TTS 客户端

        Args:
            config: TTS 配置字典
        """
        self.config = config
        self.tts_url = config.get('tts_url', 'http://localhost:6006')
        self.default_voice = config.get('default_voice', '7556')
        self.default_emotion = config.get('default_emotion', '友好的')
        self.sample_rate = 16000  # EmotiVoice 默认采样率

        # 确保 TTS 服务已加载模型
        self._ensure_tts_loaded()

    def _ensure_tts_loaded(self):
        """确保 TTS 模型已加载"""
        try:
            response = requests.post(f"{self.tts_url}/load", timeout=10)
            if response.status_code == 200:
                logger.info("✅ TTS 模型加载成功")
            else:
                logger.warning(f"TTS 模型加载状态异常: {response.status_code}")
        except Exception as e:
            logger.error(f"TTS 模型加载失败: {e}")

    def synthesize(self, text: str, voice: str = None, emotion: str = None) -> np.ndarray:
        """
        调用 TTS API 合成语音

        Args:
            text: 要合成的文本
            voice: 说话人ID
            emotion: 情感提示

        Returns:
            音频数据数组
        """
        try:
            payload = {
                "input": text,
                "voice": voice or self.default_voice,
                "prompt": emotion or self.default_emotion,
                "language": "zh_us",
                "response_format": "wav",
                "speed": 1.0
            }

            logger.info(f"调用 TTS API: {text[:50]}...")
            response = requests.post(
                f"{self.tts_url}/predict",
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                # 将音频数据转换为 numpy 数组
                audio_data = np.frombuffer(response.content, dtype=np.int16)
                logger.info(f"TTS 合成成功，音频长度: {len(audio_data)}")
                return audio_data
            else:
                error_msg = f"TTS API 调用失败: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)

        except Exception as e:
            logger.error(f"TTS 合成失败: {e}")
            raise

    def synthesize_to_file(self, text: str, output_path: str, voice: str = None, emotion: str = None) -> bool:
        """
        合成语音并保存到文件

        Args:
            text: 要合成的文本
            output_path: 输出文件路径
            voice: 说话人ID
            emotion: 情感提示

        Returns:
            是否成功
        """
        try:
            audio_data = self.synthesize(text, voice, emotion)

            # 保存音频文件
            import soundfile as sf
            sf.write(output_path, audio_data, self.sample_rate)
            logger.info(f"音频已保存: {output_path}")
            return True

        except Exception as e:
            logger.error(f"保存音频失败: {e}")
            return False

    def get_available_voices(self) -> list:
        """
        获取可用的说话人列表
        注意：需要 TTS 服务支持此接口
        """
        # 这里可以根据您的 TTS 服务实际情况实现
        # 目前返回默认的说话人
        return [self.default_voice]

    def get_available_emotions(self) -> list:
        """
        获取可用的情感列表
        """
        return ["友好的", "开心的", "悲伤的", "严肃的", "兴奋的", "平静的"]

    def test_connection(self) -> bool:
        """测试 TTS 服务连接"""
        try:
            response = requests.get(f"{self.tts_url}/", timeout=5)
            return response.status_code == 200
        except:
            return False

    def set_speaker(self, speaker_id: str):
        """设置默认说话人"""
        self.default_voice = speaker_id
        logger.info(f"设置默认说话人为: {speaker_id}")

    def set_emotion(self, emotion: str):
        """设置默认情感"""
        self.default_emotion = emotion
        logger.info(f"设置默认情感为: {emotion}")

    def set_speed(self, speed: float):
        """设置语速（当前版本暂不支持）"""
        logger.info(f"语速设置请求: {speed} (当前版本暂不支持)")

    def get_config(self) -> Dict[str, Any]:
        """获取当前配置"""
        return {
            "tts_url": self.tts_url,
            "default_voice": self.default_voice,
            "default_emotion": self.default_emotion,
            "sample_rate": self.sample_rate
        }