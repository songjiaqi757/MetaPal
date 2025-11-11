from config import load_config
from src.asr import FunASRModule
from src.llm import LLMInterface
from src.tts import EmotiVoiceTTS


def test_tts_module():
    """测试TTS模块"""
    print("\n" + "=" * 60)
    print("测试TTS模块 - EmotiVoice语音合成")
    print("=" * 60)

    try:
        config = load_config()
        tts = EmotiVoiceTTS(config['tts'])  # 确保正确加载配置
        print("✓ TTS模块初始化成功")
        print(f"  设备: {tts.device}")
        print(f"  采样率: {tts.sample_rate}Hz")

        # 测试合成
        print("\n尝试合成语音...")
        test_text = "你好，我是数字学伴"

        # 合成音频并保存到文件
        output_path = "data/audio_output/test_tts_output.wav"
        if tts.synthesize_to_file(test_text, output_path, voice="7517", emotion="友好的"):
            print(f"✓ 音频保存成功，文件路径：{output_path}")

            # 获取合成的音频数据
            audio_data = tts.synthesize(test_text, voice="7556", emotion="友好的")

            # 输出音频数据长度
            audio_length = len(audio_data)
            print(f"音频数据长度（样本数量）: {audio_length}")

            # 输出音频时长（秒）
            audio_duration = audio_length / tts.sample_rate  # 音频时长 = 样本数量 / 采样率
            print(f"音频时长: {audio_duration:.2f} 秒")
        else:
            print("✗ 音频保存失败")

        return True

    except Exception as e:
        print(f"✗ TTS模块测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
