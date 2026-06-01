from typing import Any, Dict, Optional

from .strategy_schema import EmotionAssessment, ReadSentenceAssessment, StrategyDecision


class PolicyEngine:
    """
    策略引擎。
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}

        thresholds = self.config.get("thresholds", {})
        self.high_emotional_risk = thresholds.get("high_emotional_risk", 0.75)
        self.pronunciation_priority_high = thresholds.get(
            "pronunciation_priority_high", 0.40
        )
        self.content_priority_high = thresholds.get("content_priority_high", 0.35)
        self.overall_low = thresholds.get("overall_low", 0.60)
        self.overall_good = thresholds.get("overall_good", 0.85)
        self.mixed_gap = thresholds.get("mixed_gap", 0.08)
        self.low_correction_readiness = thresholds.get(
            "low_correction_readiness", 0.35
        )
        self.strong_priority = thresholds.get("strong_priority", 0.55)

    def decide(
        self,
        states: Dict[str, float],
        emotion: EmotionAssessment,
        assessment: ReadSentenceAssessment,
    ) -> StrategyDecision:
        decision = StrategyDecision()

        emotional_risk = states.get("emotional_risk", 0.0)
        correction_readiness = states.get("correction_readiness", 0.5)
        confidence_need = states.get("confidence_need", 0.5)
        simplification_need = states.get("simplification_need", 0.5)
        pronunciation_priority = states.get("pronunciation_priority", 0.0)
        content_priority = states.get("content_priority", 0.0)
        reject_risk = states.get("reject_risk", 0.0)
        overall_performance = states.get("overall_performance", 0.0)

        if emotional_risk >= self.high_emotional_risk:
            decision.affect_style = "comfort"
            decision.language_level = (
                "very_simple" if simplification_need >= 0.70 else "simplified"
            )
            decision.start_with_encouragement = True
            decision.primary_focus = "confidence"
        elif confidence_need >= 0.65:
            decision.affect_style = "encourage"
            decision.language_level = (
                "simplified" if simplification_need >= 0.55 else "original"
            )
            decision.start_with_encouragement = True
            decision.primary_focus = "confidence"
        elif (
            emotion.emotion in ("trust", "anticipation", "joy")
            and overall_performance >= self.overall_good
            and correction_readiness >= 0.65
        ):
            decision.affect_style = "challenge_gently"
            decision.language_level = "original"
            decision.start_with_encouragement = False
        else:
            decision.affect_style = "neutral"
            decision.language_level = (
                "simplified" if simplification_need >= 0.60 else "original"
            )

        if reject_risk >= 1.0:
            decision.should_correct = False
            decision.correction_target = "none"
            decision.correction_timing = "skip"
            decision.correction_style = "encourage_and_retry"
            decision.affect_style = (
                "comfort"
                if emotional_risk >= self.high_emotional_risk
                else "encourage"
            )
            decision.language_level = (
                "very_simple" if simplification_need >= 0.70 else "simplified"
            )
            decision.start_with_encouragement = True
            decision.invite_retry = True
            decision.example_needed = True
            decision.primary_focus = "confidence"
            decision.secondary_focus = "none"
            decision.primary_message_goal = ["encourage", "guide", "retry"]
            decision.rationale = {
                "reason": "input_rejected",
                "emotion": emotion.emotion,
                "emotional_risk": emotional_risk,
                "correction_readiness": correction_readiness,
                "confidence_need": confidence_need,
                "simplification_need": simplification_need,
                "total_score": assessment.total_score,
                "reject_risk": reject_risk,
            }
            return decision

        strongest_priority = max(pronunciation_priority, content_priority)
        if (
            emotional_risk >= self.high_emotional_risk
            and correction_readiness < self.low_correction_readiness
            and strongest_priority < self.strong_priority
        ):
            decision.should_correct = False
            decision.correction_target = "none"
            decision.correction_timing = "skip"
            decision.correction_style = "encourage_and_retry"
            decision.start_with_encouragement = True
            decision.invite_retry = False
            decision.example_needed = False
            decision.primary_focus = "confidence"
            decision.secondary_focus = "none"
            decision.primary_message_goal = ["encourage", "guide", "continue_topic"]
            decision.rationale = {
                "reason": "low_correction_readiness_under_high_emotional_risk",
                "emotion": emotion.emotion,
                "emotional_risk": emotional_risk,
                "correction_readiness": correction_readiness,
                "pronunciation_priority": pronunciation_priority,
                "content_priority": content_priority,
                "strongest_priority": strongest_priority,
                "overall_performance": overall_performance,
            }
            return decision

        pron_high = pronunciation_priority >= self.pronunciation_priority_high
        content_high = content_priority >= self.content_priority_high
        gap = abs(pronunciation_priority - content_priority)

        if pron_high and content_high and gap <= self.mixed_gap:
            decision.should_correct = True
            decision.correction_target = "mixed"
            if emotional_risk >= self.high_emotional_risk:
                decision.primary_focus = "pronunciation"
                decision.secondary_focus = "content"
            elif pronunciation_priority >= content_priority:
                decision.primary_focus = "pronunciation"
                decision.secondary_focus = "content"
            else:
                decision.primary_focus = "content"
                decision.secondary_focus = "pronunciation"
        elif pron_high and pronunciation_priority >= content_priority:
            decision.should_correct = True
            decision.correction_target = "pronunciation"
            decision.primary_focus = "pronunciation"
            decision.secondary_focus = "none"
        elif content_high and content_priority > pronunciation_priority:
            decision.should_correct = True
            decision.correction_target = "content"
            decision.primary_focus = "content"
            decision.secondary_focus = "none"
        else:
            decision.should_correct = False
            decision.correction_target = "none"
            decision.primary_focus = (
                "confidence" if confidence_need >= 0.65 else "none"
            )
            decision.secondary_focus = "none"

        if (
            overall_performance >= self.overall_good
            and emotional_risk < self.high_emotional_risk
        ):
            if decision.should_correct:
                decision.correction_timing = "after_response"
            else:
                decision.correction_timing = "skip"

        if not decision.should_correct:
            decision.correction_timing = "skip"
            if emotion.emotion in ("trust", "anticipation", "joy"):
                decision.primary_message_goal = ["continue_topic"]
            elif confidence_need >= 0.65:
                decision.primary_message_goal = ["encourage", "guide", "continue_topic"]
            else:
                decision.primary_message_goal = ["encourage", "continue_topic"]
            decision.rationale = {
                "reason": "no_priority_exceeds_threshold",
                "emotion": emotion.emotion,
                "emotional_risk": emotional_risk,
                "correction_readiness": correction_readiness,
                "confidence_need": confidence_need,
                "simplification_need": simplification_need,
                "overall_performance": overall_performance,
                "pronunciation_priority": pronunciation_priority,
                "content_priority": content_priority,
                "reject_risk": reject_risk,
            }
            return decision

        if emotional_risk >= self.high_emotional_risk:
            decision.correction_timing = "after_response"
        elif overall_performance < self.overall_low:
            decision.correction_timing = "immediate"
        else:
            decision.correction_timing = "after_response"

        if decision.correction_target == "pronunciation":
            decision.example_needed = True
            decision.invite_retry = True
            if emotional_risk >= self.high_emotional_risk or correction_readiness < 0.45:
                decision.correction_style = "model_and_retry"
            else:
                decision.correction_style = "explicit"
        elif decision.correction_target == "content":
            decision.invite_retry = False
            decision.example_needed = False
            if emotional_risk >= self.high_emotional_risk or correction_readiness < 0.35:
                decision.correction_style = "hint"
            else:
                decision.correction_style = "recast"
        elif decision.correction_target == "mixed":
            decision.example_needed = True
            decision.invite_retry = True
            if emotional_risk >= self.high_emotional_risk or correction_readiness < 0.45:
                decision.correction_style = "model_and_retry"
            else:
                decision.correction_style = "recast"

        if emotional_risk >= self.high_emotional_risk:
            decision.start_with_encouragement = True
            decision.language_level = (
                "very_simple" if simplification_need >= 0.70 else "simplified"
            )

        decision.primary_message_goal = ["encourage", "correct", "guide"]
        if decision.invite_retry:
            decision.primary_message_goal.append("retry")

        decision.rationale = {
            "emotion": emotion.emotion,
            "emotional_risk": emotional_risk,
            "correction_readiness": correction_readiness,
            "confidence_need": confidence_need,
            "simplification_need": simplification_need,
            "pronunciation_priority": pronunciation_priority,
            "content_priority": content_priority,
            "overall_performance": overall_performance,
            "reject_risk": reject_risk,
            "selected_target": decision.correction_target,
            "primary_focus": decision.primary_focus,
            "secondary_focus": decision.secondary_focus,
            "timing": decision.correction_timing,
            "style": decision.correction_style,
            "language_level": decision.language_level,
            "affect_style": decision.affect_style,
        }
        return decision
