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

        print("🔧 开始初始化复旦三大模块...")

        # 动态导入复旦三大模块
        try:
            import sys

            fudan_path = (
                "/Users/shaohui/Desktop/HiEcho/voice_module/learningfriend_clean"
            )
            sys.path.append(fudan_path)

            # 导入三大模块
            from src.asr.funasr_module import FunASRModule
            from src.llm.llm_interface import LLMInterface

            # 尝试导入TTS，失败就用Edge TTS
            self.tts_engine = None
            try:
                from src.tts.api import EmotiVoiceTTS

                self.tts_engine = EmotiVoiceTTS()
                print("✅ 复旦TTS初始化成功")
            except Exception as e:
                print(f"⚠️ 复旦TTS初始化失败: {e}")
                print("🔧 使用Edge TTS作为备用方案")

            self.asr_engine = FunASRModule()
            self.llm_engine = LLMInterface()

            self.fudan_loaded = True

            # 🔍 验证模块信息
            self._verify_modules()

        except Exception as e:
            print(f"❌ 复旦模块初始化失败: {e}")
            self.fudan_loaded = False

        print(f"语音服务初始化完成")

    def _verify_modules(self):
        """验证三大模块的具体信息"""
        print("🔍 开始验证模块信息...")

        # 验证ASR模块
        try:
            asr_info = str(type(self.asr_engine))
            print(f"🎤 ASR模块类型: {asr_info}")
            if "FunASRModule" in asr_info:
                print("✅ ASR确认使用: 复旦FunASR")
            else:
                print("❌ ASR可能不是复旦模块")
        except Exception as e:
            print(f"❌ ASR验证失败: {e}")

        # 验证LLM模块
        try:
            llm_info = str(type(self.llm_engine))
            print(f"🧠 LLM模块类型: {llm_info}")
            if "LLMInterface" in llm_info:
                print("✅ LLM确认使用: 复旦LLM接口")
                # 打印LLM配置信息
                if hasattr(self.llm_engine, "config"):
                    config = self.llm_engine.config
                    provider = config.get("provider", "未知")
                    model = config.get(provider, {}).get("model", "未知")
                    print(f"  提供商: {provider}, 模型: {model}")
            else:
                print("❌ LLM可能不是复旦模块")
        except Exception as e:
            print(f"❌ LLM验证失败: {e}")

        # 验证TTS模块
        if self.tts_engine:
            try:
                tts_info = str(type(self.tts_engine))
                print(f"🔊 TTS模块类型: {tts_info}")
                if "EmotiVoiceTTS" in tts_info:
                    print("✅ TTS确认使用: 复旦EmotiVoice")
                else:
                    print("❌ TTS可能不是复旦模块")
            except Exception as e:
                print(f"❌ TTS验证失败: {e}")
        else:
            print("🔊 TTS使用: Edge TTS备用方案")

    def speech_to_text(self, audio_data):
        """语音转文本 - 使用复旦ASR"""
        if not self.fudan_loaded:
            print("❌ 复旦ASR未加载")
            return None

        try:
            print("🎤 复旦ASR识别中...")
            # 🔍 记录音频数据信息
            print(f"  音频数据大小: {len(audio_data)} bytes")

            text = self.asr_engine.transcribe(audio_data)
            print(f"✅ 复旦ASR识别结果: '{text}'")

            # 🔍 验证识别质量
            if text and len(text.strip()) > 0:
                print(f"  识别质量: 良好 (长度: {len(text)})")
            else:
                print("  识别质量: 较差 (空结果)")

            return text
        except Exception as e:
            print(f"❌ 复旦ASR失败: {e}")
            return None

    def generate_response(self, user_input):
        """生成AI回复 - 使用复旦LLM"""
        if not self.fudan_loaded:
            print("❌ 复旦LLM未加载")
            return "抱歉，AI服务暂时不可用。"

        try:
            print(f"🧠 复旦LLM思考中... 输入: '{user_input}'")

            response = self.llm_engine.chat(user_input)

            # 🔍 验证回复特征
            print(f"✅ 复旦LLM回复: '{response}'")
            print(f"  回复长度: {len(response)} 字符")

            # 检查是否是复旦LLM的典型回复模式
            if "DeepSeek" in response or "deepseek" in response.lower():
                print("  🔥 检测到DeepSeek模型特征")
            elif len(response) > 100:
                print("  📝 回复较长，可能是大模型生成")
            else:
                print("  💬 标准长度回复")

            return response
        except Exception as e:
            print(f"❌ 复旦LLM失败: {e}")
            return "抱歉，我现在无法回应您的问题。"

    def text_to_speech(self, text, user):
        """文本转语音"""
        print(f"🔊 TTS调用: {text[:50]}...")

        # 🔍 记录当前TTS引擎状态
        if self.tts_engine:
            print("  🚀 尝试使用复旦TTS")
        else:
            print("  🔙 使用Edge TTS备用方案")

        try:
            if len(text) > 200:
                text = text[:200] + "..."

            text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
            cache_key = f"tts_{text_hash}"

            # 检查缓存
            if cache_key in self.audio_cache:
                cached_url = self.audio_cache[cache_key]
                if os.path.exists(
                    cached_url.replace("/media/audio/", self.audio_base_path + "/")
                ):
                    print(f"✅ 使用缓存: {text[:30]}...")
                    return cached_url

            filename = f"tts_{text_hash}.mp3"
            filepath = os.path.join(self.audio_base_path, filename)

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                audio_url = f"/media/audio/{filename}"
                self.audio_cache[cache_key] = audio_url
                print(f"✅ 使用磁盘缓存: {text[:30]}...")
                return audio_url

            print(f"🔊 生成新语音: {text[:50]}...")

            # 尝试复旦TTS
            if self.fudan_loaded and self.tts_engine:
                try:
                    print("🚀 复旦TTS合成中...")
                    audio_data = self.tts_engine.synthesize(text)

                    if audio_data and len(audio_data) > 1000:
                        with open(filepath, "wb") as f:
                            f.write(audio_data)

                        audio_url = f"/media/audio/{filename}"
                        self.audio_cache[cache_key] = audio_url
                        print(f"🎉 复旦TTS生成成功: {audio_url}")
                        print(f"  音频文件大小: {len(audio_data)} bytes")
                        return audio_url
                    else:
                        print("❌ 复旦TTS返回无效数据")
                except Exception as e:
                    print(f"❌ 复旦TTS失败: {e}")

            # 使用Edge TTS
            print("🔙 使用Edge TTS...")
            return self._edge_tts_fallback(text, filepath)

        except Exception as e:
            print(f"🎵 TTS异常: {str(e)}")
            return self._edge_tts_fallback(text)

    def _edge_tts_fallback(self, text, filepath=None):
        """Edge TTS降级方案"""
        try:
            text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
            if filepath is None:
                filename = f"tts_{text_hash}.mp3"
                filepath = os.path.join(self.audio_base_path, filename)

            print(f"🔊 Edge TTS生成: {text[:30]}...")

            async def generate_audio():
                communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                await communicate.save(filepath)

            asyncio.run(generate_audio())

            if os.path.exists(filepath) and os.path.getsize(filepath) > 100:
                filename = os.path.basename(filepath)
                audio_url = f"/media/audio/{filename}"
                print(f"✅ Edge TTS成功: {audio_url}")
                return audio_url
            return "browser_tts"

        except Exception as e:
            print(f"❌ Edge TTS失败: {e}")
            return "browser_tts"

    # 其他方法保持不变...
    def speech_to_text(self, audio_data):
        """语音转文本 - 使用复旦ASR"""
        if not self.fudan_loaded:
            print("❌ 复旦ASR未加载")
            return None

        try:
            print("🎤 复旦ASR识别中...")
            text = self.asr_engine.transcribe(audio_data)
            print(f"✅ 复旦ASR识别结果: {text}")
            return text
        except Exception as e:
            print(f"❌ 复旦ASR失败: {e}")
            return None

    def generate_response(self, user_input):
        """生成AI回复 - 使用复旦LLM"""
        if not self.fudan_loaded:
            print("❌ 复旦LLM未加载")
            return "抱歉，AI服务暂时不可用。"

        try:
            print("🧠 复旦LLM思考中...")
            response = self.llm_engine.chat(user_input)
            print(f"✅ 复旦LLM回复: {response}")
            return response
        except Exception as e:
            print(f"❌ 复旦LLM失败: {e}")
            return "抱歉，我现在无法回应您的问题。"

    def process_voice_message(self, audio_data, user):
        """完整语音消息处理：复旦ASR → 复旦LLM → 复旦TTS"""
        if not self.fudan_loaded:
            print("❌ 复旦模块未加载")
            return {
                "text": "",
                "response": "语音处理服务暂不可用",
                "audio_url": "browser_tts",
            }

        try:
            # 1. ASR 语音识别（复旦）
            text = self.speech_to_text(audio_data)
            if not text or len(text.strip()) == 0:
                return {
                    "text": "",
                    "response": "抱歉，我没有听清楚您说的话",
                    "audio_url": "browser_tts",
                }

            # 2. LLM 智能对话（复旦）
            response = self.generate_response(text)

            # 3. TTS 语音合成（复旦）
            audio_url = self.text_to_speech(response, user)

            return {"text": text, "response": response, "audio_url": audio_url}

        except Exception as e:
            print(f"❌ 完整语音处理链路失败: {e}")
            return {
                "text": "",
                "response": "语音处理失败，请重试",
                "audio_url": "browser_tts",
            }

    def _edge_tts_fast(self, text, filepath):
        """保留原有Edge TTS实现"""
        return self._edge_tts_fallback(text, filepath)
