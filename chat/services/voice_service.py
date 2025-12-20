import os
import uuid
import hashlib
import asyncio
import edge_tts
from django.conf import settings
from mutagen.mp3 import MP3  # 用于获取MP3时长
from gtts import gTTS

class VoiceService:
    def __init__(self):
        self.audio_base_path = os.path.join(settings.MEDIA_ROOT, "audio")
        os.makedirs(self.audio_base_path, exist_ok=True)
        self.audio_cache = {}  # 内存缓存
        print(f"语音服务初始化，音频目录: {self.audio_base_path}")

    def text_to_speech(self, text, user):
        """
        文本转语音 - 返回 (audio_url, audio_duration)
        audio_duration 单位：秒
        """
        try:
            # 限制文本最大长度（防止TTS崩溃）
            if len(text) > 200:
                text = text[:200] + "..."

            # 生成缓存键
            text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
            cache_key = f"{text_hash}_zh-CN-XiaoxiaoNeural"

            # 检查内存缓存
            if cache_key in self.audio_cache:
                cached_url = self.audio_cache[cache_key]
                cached_path = cached_url.replace(
                    "/media/audio/", self.audio_base_path + "/"
                )
                if os.path.exists(cached_path):
                    print(f"✅ 使用内存缓存: {text[:30]}...")
                    duration = self._get_audio_duration(cached_path)
                    return cached_url, duration

            # 检查磁盘缓存
            filename = f"tts_{text_hash}.mp3"
            filepath = os.path.join(self.audio_base_path, filename)
            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                audio_url = f"/media/audio/{filename}"
                self.audio_cache[cache_key] = audio_url
                print(f"✅ 使用磁盘缓存: {text[:30]}...")
                duration = self._get_audio_duration(filepath)
                return audio_url, duration

            # 生成新语音
            print(f"🔊 生成新语音: {text[:50]}...")
            audio_url = self._edge_tts_fast(text, filepath)
            if audio_url:
                self.audio_cache[cache_key] = audio_url
                duration = self._get_audio_duration(filepath)
                return audio_url, duration

            # Edge TTS 失败则使用浏览器 TTS
            print("🔊 使用浏览器TTS备用方案")
            return "browser_tts", 0.0

        except Exception as e:
            print(f"🎵 语音生成异常: {str(e)}")
            return "browser_tts", 0.0

    def _edge_tts_fast(self, text, filepath):
        """使用 gTTS 替代 Edge TTS"""
        try:
            # 使用 gTTS 生成语音
            tts = gTTS(text=text, lang='zh-cn', slow=False)
            tts.save(filepath)
            
            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"✅ gTTS 成功: {audio_url}")
                return audio_url
            return None

        except Exception as e:
            print(f"❌ gTTS 失败: {e}")
            
            # 如果gTTS失败，尝试原始的Edge TTS（虽然可能被限流）
            try:
                async def generate_audio():
                    communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                    await communicate.save(filepath)

                asyncio.run(generate_audio())
                
                if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                    filename = os.path.basename(filepath)
                    audio_url = f"/media/audio/{filename}"
                    print(f"✅ Edge TTS 备用成功: {audio_url}")
                    return audio_url
            except Exception as e2:
                print(f"❌ Edge TTS 也失败: {e2}")
            
            return None

    def _get_audio_duration(self, filepath):
        """获取音频文件时长（秒）"""
        try:
            audio = MP3(filepath)
            return round(audio.info.length, 2)  # 保留两位小数
        except Exception as e:
            print(f"❌ 获取音频时长失败: {e}")
            return 0.0