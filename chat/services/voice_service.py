import os
import uuid
import hashlib
from django.conf import settings
import asyncio
import edge_tts


class VoiceService:
    def __init__(self):
        self.audio_base_path = os.path.join(settings.MEDIA_ROOT, "audio")
        os.makedirs(self.audio_base_path, exist_ok=True)
        self.audio_cache = {}  # 内存缓存
        print(f"语音服务初始化，音频目录: {self.audio_base_path}")

    def text_to_speech(self, text, user):
        """文本转语音 - 极速优化版"""
        try:
            # 限制文本长度
            if len(text) > 200:
                text = text[:200] + "..."

            # 生成缓存键
            text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
            cache_key = f"{text_hash}_zh-CN-XiaoxiaoNeural"

            # 检查内存缓存
            if cache_key in self.audio_cache:
                cached_url = self.audio_cache[cache_key]
                if os.path.exists(
                    cached_url.replace("/media/audio/", self.audio_base_path + "/")
                ):
                    print(f"✅ 使用内存缓存: {text[:30]}...")
                    return cached_url

            # 检查磁盘缓存
            filename = f"tts_{text_hash}.mp3"
            filepath = os.path.join(self.audio_base_path, filename)

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                audio_url = f"/media/audio/{filename}"
                self.audio_cache[cache_key] = audio_url
                print(f"✅ 使用磁盘缓存: {text[:30]}...")
                return audio_url

            print(f"🔊 生成新语音: {text[:50]}...")

            # 直接使用 Edge TTS（最快方案）
            audio_url = self._edge_tts_fast(text, filepath)
            if audio_url:
                self.audio_cache[cache_key] = audio_url
                return audio_url

            # 如果 Edge TTS 失败，直接返回浏览器 TTS 标记
            print("🔊 使用浏览器TTS备用方案")
            return "browser_tts"

        except Exception as e:
            print(f"🎵 语音生成异常: {str(e)}")
            return "browser_tts"

    def _edge_tts_fast(self, text, filepath):
        """快速 Edge TTS 实现"""
        try:
            # 使用同步方式调用异步函数
            async def generate_audio():
                communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                await communicate.save(filepath)

            # 直接运行异步函数
            asyncio.run(generate_audio())

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"✅ Edge TTS 成功: {audio_url}")
                return audio_url
            return None

        except Exception as e:
            print(f"❌ Edge TTS 失败: {e}")
            return None
