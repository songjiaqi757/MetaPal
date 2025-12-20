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

            # 生成新语音 - 优先使用Edge TTS
            print(f"🔊 生成新语音 (优先Edge TTS): {text[:50]}...")
            
            # 尝试Edge TTS
            audio_url = self._edge_tts_generate(text, filepath)
            
            # 如果Edge TTS失败，使用gTTS作为备用
            if not audio_url:
                print("🔊 Edge TTS失败，尝试gTTS备用方案...")
                audio_url = self._gtts_generate(text, filepath)
            
            if audio_url:
                self.audio_cache[cache_key] = audio_url
                duration = self._get_audio_duration(filepath)
                return audio_url, duration

            # 所有方案都失败则使用浏览器 TTS
            print("🔊 所有TTS方案失败，使用浏览器TTS")
            return "browser_tts", 0.0

        except Exception as e:
            print(f"🎵 语音生成异常: {str(e)}")
            return "browser_tts", 0.0

    def _edge_tts_generate(self, text, filepath):
        """优先使用Edge TTS生成语音"""
        try:
            # 异步生成Edge TTS音频
            async def generate_audio():
                communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                await communicate.save(filepath)

            asyncio.run(generate_audio())
            
            # 检查生成的文件
            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"✅ Edge TTS 成功: {audio_url}")
                return audio_url
            else:
                print("❌ Edge TTS 生成的文件无效")
                return None

        except Exception as e:
            print(f"❌ Edge TTS 失败: {e}")
            return None

    def _gtts_generate(self, text, filepath):
        """使用gTTS作为备用方案"""
        try:
            # 使用 gTTS 生成语音
            tts = gTTS(text=text, lang='zh-cn', slow=False)
            tts.save(filepath)
            
            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"✅ gTTS 备用方案成功: {audio_url}")
                return audio_url
            else:
                print("❌ gTTS 生成的文件无效")
                return None

        except Exception as e:
            print(f"❌ gTTS 也失败: {e}")
            return None

    def _get_audio_duration(self, filepath):
        """获取音频文件时长（秒）"""
        try:
            audio = MP3(filepath)
            return round(audio.info.length, 2)  # 保留两位小数
        except Exception as e:
            print(f"❌ 获取音频时长失败: {e}")
            return 0.0

    # 可选：添加一个方法来清除内存缓存
    def clear_cache(self):
        """清除内存缓存"""
        self.audio_cache.clear()
        print("✅ 语音缓存已清除")

    # 可选：添加一个方法来获取缓存统计信息
    def get_cache_stats(self):
        """获取缓存统计信息"""
        return {
            'memory_cache_size': len(self.audio_cache),
            'audio_base_path': self.audio_base_path,
            'disk_cache_files': len(os.listdir(self.audio_base_path)) 
                if os.path.exists(self.audio_base_path) else 0
        }