import os
import uuid
import requests
from django.conf import settings
from gtts import gTTS
import pygame
import threading


class VoiceService:
    def __init__(self):
        self.audio_base_path = os.path.join(settings.MEDIA_ROOT, "audio")
        os.makedirs(self.audio_base_path, exist_ok=True)
        print(f"语音服务初始化，音频目录: {self.audio_base_path}")

    def text_to_speech(self, text, user):
        """文本转语音 - 修复空文件问题"""
        try:
            # 限制文本长度
            if len(text) > 200:
                text = text[:200] + "..."

            print(f"🔊 开始生成语音，文本: {text}")

            # 生成唯一文件名
            filename = f"tts_{uuid.uuid4().hex[:8]}.mp3"
            filepath = os.path.join(self.audio_base_path, filename)

            print(f"📁 目标文件路径: {filepath}")

            # 方法1: 使用 gTTS（主要方案）
            try:
                print("🔄 尝试方法1: gTTS...")
                tts = gTTS(text=text, lang="zh-cn", slow=False)
                tts.save(filepath)
                print("✅ gTTS 保存完成")
            except Exception as gtts_error:
                print(f"❌ gTTS 失败: {gtts_error}")
                # 方法1失败，尝试方法2
                return self._fallback_tts(text, user, filepath)

            # 检查文件是否生成成功
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                print(f"📊 文件大小: {file_size} 字节")

                if file_size > 100:  # 确保文件不是空的
                    audio_url = f"/media/audio/{filename}"
                    print(f"🎵 语音生成成功: {audio_url}")
                    return audio_url
                else:
                    print("❌ 生成的文件太小，可能是空的")
                    # 删除空文件
                    os.remove(filepath)
                    return self._fallback_tts(text, user, filepath)
            else:
                print("❌ 文件未生成")
                return self._fallback_tts(text, user, filepath)

        except Exception as e:
            print(f"🎵 语音生成异常: {str(e)}")
            import traceback

            print(f"详细错误: {traceback.format_exc()}")
            return None

    def _fallback_tts(self, text, user, filepath):
        """备用TTS方案"""
        try:
            print("🔄 尝试备用方案...")

            # 方法2: 使用在线TTS服务（Edge TTS替代方案）
            # 这里可以使用其他免费的TTS服务
            audio_url = self._try_edge_tts(text, filepath)
            if audio_url:
                return audio_url

            # 方法3: 返回标记让前端使用浏览器TTS
            print("🔊 使用浏览器TTS备用方案")
            return "browser_tts"

        except Exception as e:
            print(f"❌ 备用方案也失败了: {e}")
            return "browser_tts"

    def _try_edge_tts(self, text, filepath):
        """尝试使用Edge TTS（如果可用）"""
        try:
            # 安装: pip install edge-tts
            import edge_tts
            import asyncio

            print("🔄 尝试Edge TTS...")

            async def generate_audio():
                communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                await communicate.save(filepath)

            # 运行异步函数
            asyncio.run(generate_audio())

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"✅ Edge TTS 成功: {audio_url}")
                return audio_url
            else:
                return None

        except ImportError:
            print("❌ Edge TTS 未安装，跳过")
            return None
        except Exception as e:
            print(f"❌ Edge TTS 失败: {e}")
            return None

    def play_audio(self, audio_url):
        """播放音频"""
        if audio_url == "browser_tts":
            print("🔊 使用浏览器TTS播放")
            return

        def play():
            try:
                # 获取音频文件绝对路径
                if audio_url.startswith("/media/"):
                    filename = audio_url.replace("/media/", "")
                    audio_path = os.path.join(settings.MEDIA_ROOT, filename)

                    if os.path.exists(audio_path) and os.path.getsize(audio_path) > 100:
                        pygame.mixer.init(
                            frequency=22050, size=-16, channels=2, buffer=512
                        )
                        pygame.mixer.music.load(audio_path)
                        pygame.mixer.music.play()

                        while pygame.mixer.music.get_busy():
                            pygame.time.Clock().tick(10)
                    else:
                        print("❌ 音频文件不存在或为空")
            except Exception as e:
                print(f"播放音频错误: {e}")

        thread = threading.Thread(target=play)
        thread.daemon = True
        thread.start()
