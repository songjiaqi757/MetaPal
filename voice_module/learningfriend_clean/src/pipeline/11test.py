import pytest
from unittest.mock import MagicMock
from src.pipeline.conversation import ConversationPipeline

@pytest.fixture
def mock_llm():
    """模拟 LLM 模块"""
    mock = MagicMock()
    mock.chat.return_value = "这是 LLM 的回复"  # 模拟 LLM 回复
    return mock


@pytest.fixture
def mock_tts():
    """模拟 TTS 模块"""
    mock = MagicMock()
    mock.synthesize.return_value = b'\x00\x01'  # 模拟音频数据（原始 bytes）
    mock.sample_rate = 24000
    return mock


@pytest.fixture
def conversation_pipeline(mock_llm, mock_tts):
    """创建 ConversationPipeline 实例，注入 mock 模块"""
    config = {
        "asr": {},  # 这里不使用 ASR
        "llm": {},
        "tts": {"voice": "7556", "emotion": "友好的"},
        "conversation": {"max_history": 5, "save_audio": False}
    }

    # 使用模拟对象创建 ConversationPipeline
    pipeline = ConversationPipeline(config)
    pipeline.llm = mock_llm
    pipeline.tts = mock_tts

    return pipeline


def test_llm_to_tts(conversation_pipeline):
    """测试 LLM 的输出能否正确传递到 TTS 模块"""

    # 模拟用户输入
    user_message = "你今天开心吗"

    # 获取 LLM 响应
    llm_response = conversation_pipeline.llm.chat(user_message)

    # 验证 LLM 输出
    assert llm_response == "这是 LLM 的回复", f"Expected LLM response to be '这是 LLM 的回复', but got {llm_response}"

    # 将 LLM 响应传递给 TTS
    tts_audio = conversation_pipeline.tts.synthesize(llm_response, voice="7556", emotion="友好的")

    # 验证 TTS 模块的合成是否被调用
    conversation_pipeline.tts.synthesize.assert_called_once_with("这是 LLM 的回复", voice="7556", emotion="友好的")

    # 验证 TTS 是否正确生成了音频数据（bytes）
    assert tts_audio == b'\x00\x01', f"Expected TTS output to be b'\\x00\\x01', but got {tts_audio}"

    # 保存音频数据到文件
    output_path = "output_audio.wav"  # 你可以修改为绝对路径，如 D:/output_audio.wav
    with open(output_path, 'wb') as f:
        f.write(tts_audio)  # 将生成的音频写入文件

    print(f"音频已保存为 {output_path}")
