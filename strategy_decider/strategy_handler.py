from typing import Any, Dict, Optional

from .policy_engine import PolicyEngine
from .signal_normalizer import SignalNormalizer
from .strategy_schema import (
    EmotionAssessment,
    ReadSentenceAssessment,
    StrategyDecision,
)


class StrategyDecisionHandler:
    """
    决策模块入口。
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.normalizer = SignalNormalizer()
        self.policy_engine = PolicyEngine(self.config)

    def _to_dict(self, obj: Any) -> Dict[str, Any]:
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        if hasattr(obj, "dict"):
            return obj.dict()
        return {}

    def _build_prompt_hint(self, decision: StrategyDecision) -> str:
        lines = ["你是一个温和、耐心的语言学习伙伴。"]

        if decision.affect_style == "comfort":
            lines.append("先安抚用户情绪，避免批评式表达。")
        elif decision.affect_style == "encourage":
            lines.append("先鼓励用户，突出其已经做对的部分。")
        elif decision.affect_style == "challenge_gently":
            lines.append("在支持的基础上适度提出挑战。")
        else:
            lines.append("保持自然、友好的语气。")

        if decision.language_level == "very_simple":
            lines.append("使用非常简单的中文短句，每句话尽量短。")
        elif decision.language_level == "simplified":
            lines.append("使用简洁易懂的中文，不要讲太长。")
        else:
            lines.append("可以使用正常难度的中文表达。")

        if decision.start_with_encouragement:
            lines.append("回复开头先肯定用户的努力，再进入反馈。")

        if not decision.should_correct:
            if decision.invite_retry:
                lines.append("本轮不要显式纠错，先鼓励用户重新尝试。")
            else:
                lines.append("本轮不要显式纠错，优先继续对话或轻度引导。")
            if decision.primary_focus == "confidence":
                lines.append("重点帮助用户建立信心。")
            lines.append("不要列出错误清单。")
            return " ".join(lines)

        target_map = {
            "none": "无",
            "pronunciation": "发音",
            "content": "表达内容",
            "mixed": "发音和表达内容",
        }
        focus_map = {
            "none": "无",
            "pronunciation": "发音",
            "content": "表达内容",
            "confidence": "信心建立",
        }

        lines.append(f"本轮检测到需要关注：{target_map[decision.correction_target]}。")
        if decision.correction_target == "mixed":
            lines.append(
                f"虽然发音和表达内容都需要关注，但本轮回复只重点处理："
                f"{focus_map[decision.primary_focus]}。"
            )
            if decision.secondary_focus != "none":
                lines.append(
                    f"{focus_map[decision.secondary_focus]}只作为内部参考，不要在本轮展开讲太多。"
                )
        else:
            lines.append(f"本轮优先处理：{focus_map[decision.primary_focus]}。")

        if decision.correction_timing == "immediate":
            lines.append("可以较快进入反馈，但仍要保持礼貌。")
        elif decision.correction_timing == "after_response":
            lines.append("先回应用户内容，再给出简短反馈。")
        else:
            lines.append("本轮跳过显式纠错。")

        style_map = {
            "explicit": "可以直接指出一个最主要的问题，但不要批评用户。",
            "recast": "用自然重述的方式给出更好的表达。",
            "hint": "只给提示，引导用户自己调整，不直接给太多答案。",
            "model_and_retry": "先示范一次正确说法，再邀请用户重试。",
            "encourage_and_retry": "先鼓励，再请用户重新尝试。",
        }
        lines.append(style_map[decision.correction_style])

        if decision.example_needed:
            lines.append("给一个简短示例，示例不要太长。")
        if decision.invite_retry:
            lines.append("最后邀请用户再试一次。")

        lines.append("本轮最多纠正一个主要问题，不要同时纠多个点。")
        lines.append("不要使用严厉、否定或考试批改式语气。")
        return " ".join(lines)

    def on_user_turn_end(self, session_ctx: Any, shared_states: Dict[str, Any]) -> None:
        _ = session_ctx
        raw_emotion = shared_states.get("emotion_assessment")
        raw_assessment = shared_states.get("read_sentence_assessment")
        if not raw_emotion or not raw_assessment:
            return

        try:
            if isinstance(raw_emotion, dict):
                emotion = EmotionAssessment.from_raw(raw_emotion)
            elif isinstance(raw_emotion, EmotionAssessment):
                emotion = raw_emotion
            else:
                return
        except Exception as exc:
            shared_states["strategy_error"] = {
                "stage": "build_emotion_assessment",
                "error": str(exc),
            }
            return

        try:
            if isinstance(raw_assessment, dict):
                assessment = ReadSentenceAssessment.from_raw(raw_assessment)
            elif isinstance(raw_assessment, ReadSentenceAssessment):
                assessment = raw_assessment
            else:
                return
        except Exception as exc:
            shared_states["strategy_error"] = {
                "stage": "build_read_sentence_assessment",
                "error": str(exc),
            }
            return

        try:
            signals = self.normalizer.normalize(emotion=emotion, assessment=assessment)
        except Exception as exc:
            shared_states["strategy_error"] = {
                "stage": "normalize_signals",
                "error": str(exc),
            }
            return

        states = {
            "emotional_risk": signals.emotional_risk,
            "correction_readiness": signals.correction_readiness,
            "confidence_need": signals.confidence_need,
            "simplification_need": signals.simplification_need,
            "pronunciation_priority": signals.pronunciation_priority,
            "content_priority": signals.content_priority,
            "reject_risk": signals.reject_risk,
            "overall_performance": signals.overall_performance,
        }

        try:
            decision = self.policy_engine.decide(
                states=states,
                emotion=emotion,
                assessment=assessment,
            )
        except Exception as exc:
            shared_states["strategy_error"] = {
                "stage": "policy_decision",
                "error": str(exc),
            }
            return

        shared_states["strategy_decision"] = decision
        shared_states["strategy_decision_dict"] = self._to_dict(decision)
        shared_states["strategy_prompt_hint"] = self._build_prompt_hint(decision)
        shared_states["normalized_signals"] = signals
        shared_states["normalized_signals_dict"] = self._to_dict(signals)
        shared_states.pop("strategy_error", None)
