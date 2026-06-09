import asyncio
import hashlib
import os

import edge_tts
from django.conf import settings
from gtts import gTTS
from mutagen.mp3 import MP3


class VoiceService:
    def __init__(self):
        self.audio_base_path = os.path.join(settings.MEDIA_ROOT, "audio")
        os.makedirs(self.audio_base_path, exist_ok=True)
        self.audio_cache = {}
        print(f"Voice service initialized, audio dir: {self.audio_base_path}")

    def text_to_speech(self, text, user):
        """Generate TTS audio and return (audio_url, audio_duration_seconds)."""
        try:
            text = (text or "").strip()
            if not text:
                return "browser_tts", 0.0

            if len(text) > 200:
                text = text[:200] + "..."

            text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
            cache_key = f"{text_hash}_zh-CN-XiaoxiaoNeural"

            if cache_key in self.audio_cache:
                cached_url = self.audio_cache[cache_key]
                cached_path = cached_url.replace(
                    "/media/audio/", self.audio_base_path + os.sep
                )
                if os.path.exists(cached_path):
                    print(f"TTS memory cache hit: {text[:30]}...")
                    duration = self._get_audio_duration(cached_path)
                    return cached_url, duration

            filename = f"tts_{text_hash}.mp3"
            filepath = os.path.join(self.audio_base_path, filename)
            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                audio_url = f"/media/audio/{filename}"
                self.audio_cache[cache_key] = audio_url
                print(f"TTS disk cache hit: {text[:30]}...")
                duration = self._get_audio_duration(filepath)
                return audio_url, duration

            print(f"Generating TTS audio with Edge TTS: {text[:50]}...")
            audio_url = self._edge_tts_generate(text, filepath)

            if not audio_url:
                print("Edge TTS failed, trying gTTS fallback...")
                audio_url = self._gtts_generate(text, filepath)

            if audio_url:
                self.audio_cache[cache_key] = audio_url
                duration = self._get_audio_duration(filepath)
                return audio_url, duration

            print("All TTS engines failed, falling back to browser TTS.")
            return "browser_tts", 0.0
        except Exception as e:
            print(f"TTS generation error: {e}")
            return "browser_tts", 0.0

    def _edge_tts_generate(self, text, filepath):
        try:
            async def generate_audio():
                communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                await communicate.save(filepath)

            asyncio.run(generate_audio())

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"Edge TTS success: {audio_url}")
                return audio_url

            print("Edge TTS generated an invalid file.")
            return None
        except Exception as e:
            print(f"Edge TTS failed: {e}")
            return None

    def _gtts_generate(self, text, filepath):
        try:
            tts = gTTS(text=text, lang="zh-cn", slow=False)
            tts.save(filepath)

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"gTTS fallback success: {audio_url}")
                return audio_url

            print("gTTS generated an invalid file.")
            return None
        except Exception as e:
            print(f"gTTS failed: {e}")
            return None

    def _get_audio_duration(self, filepath):
        try:
            audio = MP3(filepath)
            return round(audio.info.length, 2)
        except Exception as e:
            print(f"Failed to read audio duration: {e}")
            return 0.0

    def clear_cache(self):
        self.audio_cache.clear()
        print("TTS memory cache cleared.")

    def get_cache_stats(self):
        return {
            "memory_cache_size": len(self.audio_cache),
            "audio_base_path": self.audio_base_path,
            "disk_cache_files": (
                len(os.listdir(self.audio_base_path))
                if os.path.exists(self.audio_base_path)
                else 0
            ),
        }
