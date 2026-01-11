"""
字幕服务 - 独立服务，不依赖现有业务逻辑
"""

import re
import json
from django.conf import settings
import zhipuai


class SubtitleService:
    """双语字幕生成服务"""

    def __init__(self):
        self.client = zhipuai.ZhipuAI(api_key=settings.ZHIPU_API_KEY)

    def translate_chinese_to_english(self, chinese_text):
        """
        使用GLM-4翻译中文到英文
        独立翻译，不影响原有AI回复流程
        """
        try:
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的翻译器，将中文翻译成英文。只返回英文翻译，不要任何解释。",
                    },
                    {"role": "user", "content": f"翻译：{chinese_text}"},
                ],
                temperature=0.3,
                max_tokens=100,
            )
            english_text = response.choices[0].message.content.strip()

            # 清理翻译结果
            english_text = english_text.replace("Translation:", "").strip()
            english_text = english_text.replace("翻译：", "").strip()
            english_text = english_text.replace('"', "").strip()

            return english_text
                    try:
                        response = create_chat_completion(
                            model="glm-4",
                            messages=[
                                {
                                    "role": "system",
                                    "content": "你是一个专业的翻译器，将中文翻译成英文。只返回英文翻译，不要任何解释。",
                                },
                                {"role": "user", "content": f"翻译：{chinese_text}"},
                            ],
                            temperature=0.3,
                            max_tokens=100,
                        )
                        # 兼容 deepseek 或 zhipuai 的返回结构
                        english_text = ""
                        try:
                            english_text = response.choices[0].message.content.strip()
                        except Exception:
                            try:
                                # 有些 SDK 可能返回 'text' 或 'content'
                                english_text = response["choices"][0]["message"]["content"].strip()
                            except Exception:
                                english_text = str(response).strip()

    def split_by_punctuation(self, text):
        """全字幕环绕"""
        if not text:
            return []

        sentences = re.split(r"[&]", text)
        # 过滤空字符串并去除空白
        sentences = [s.strip() for s in sentences if s.strip()]

        # 如果分段过多，合并短句
        if len(sentences) > 5:
            merged = []
            current = ""
            for sentence in sentences:
                if len(current) + len(sentence) < 30:
                    current += sentence + "。"
                else:
                    if current:
                        merged.append(current.rstrip("。"))
                    current = sentence + "。"
            if current:
                merged.append(current.rstrip("。"))
            sentences = merged

        return sentences

    def calculate_segment_duration(self, text, total_duration):
        """根据文本长度和总时长计算每段显示时间"""
        if not text or total_duration <= 0:
            return 3  # 默认3秒

        # 简单计算：每10个字1秒，最小2秒，最大8秒
        base_duration = max(2, min(8, len(text) / 10))

        # 如果总时长已知，平均分配
        if total_duration > 0:
            return total_duration

        return base_duration

    def generate_subtitles(self, chinese_text, audio_duration=0):
        """
        生成双语字幕数据
        Args:
            chinese_text: 中文文本
            audio_duration: 语音时长（秒），用于分段同步
        Returns:
            字幕数据字典
        """
        if not chinese_text:
            return {"full_chinese": "", "full_english": "", "segments": []}

        # 1. 翻译为英文
        english_text = self.translate_chinese_to_english(chinese_text)

        # 2. 分段处理
        chinese_sentences = self.split_by_punctuation(chinese_text)
        english_sentences = self.split_by_punctuation(english_text)

        segments = []

        if len(chinese_sentences) > 1:
            # 多段显示
            segment_count = len(chinese_sentences)

            # 计算每段时间（如果有总时长）
            if audio_duration > 0:
                segment_duration = audio_duration / segment_count
            else:
                segment_duration = 3  # 默认每段3秒

            for i, chinese_segment in enumerate(chinese_sentences):
                english_segment = (
                    english_sentences[i] if i < len(english_sentences) else ""
                )

                segments.append(
                    {
                        "chinese": chinese_segment,
                        "english": english_segment,
                        "start_time": i * segment_duration,
                        "duration": segment_duration,
                    }
                )
        else:
            # 单段显示
            segment_duration = self.calculate_segment_duration(
                chinese_text, audio_duration
            )

            segments.append(
                {
                    "chinese": chinese_text,
                    "english": english_text,
                    "start_time": 0,
                    "duration": segment_duration,
                }
            )

        return {
            "full_chinese": chinese_text,
            "full_english": english_text,
            "segments": segments,
            "total_duration": sum(segment["duration"] for segment in segments),
        }


# 全局实例
_subtitle_service_instance = None


def get_subtitle_service():
    """获取字幕服务单例"""
    global _subtitle_service_instance
    if _subtitle_service_instance is None:
        _subtitle_service_instance = SubtitleService()
    return _subtitle_service_instance
