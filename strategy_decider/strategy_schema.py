from typing import Any, Dict, List, Literal

from pydantic import BaseModel, Field


def to_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    if isinstance(value, str):
        value = value.strip()
        if value == "":
            return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def to_bool(value: Any, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        value = value.strip().lower()
        if value in ("true", "1", "yes", "y", "是", "rejected"):
            return True
        if value in ("false", "0", "no", "n", "否", "not_rejected"):
            return False
    return default


def clamp_score(value: Any, default: float = 0.0) -> float:
    score = to_float(value, default=default)
    return max(0.0, min(100.0, score))


EmotionLabel = Literal[
    "joy",
    "trust",
    "fear",
    "surprise",
    "sadness",
    "disgust",
    "anger",
    "anticipation",
    "neutral",
]

_ALLOWED_EMOTIONS = {
    "joy",
    "trust",
    "fear",
    "surprise",
    "sadness",
    "disgust",
    "anger",
    "anticipation",
    "neutral",
}

_EMOTION_ALIASES = {
    "happy": "joy",
    "happiness": "joy",
    "sad": "sadness",
    "angry": "anger",
    "calm": "neutral",
    "normal": "neutral",
    "unknown": "neutral",
    "confused": "surprise",
    "frustrated": "anger",
    "anxious": "fear",
}


def normalize_emotion_label(value: Any) -> EmotionLabel:
    if value is None:
        return "neutral"
    emotion = str(value).strip().lower()
    if emotion in _EMOTION_ALIASES:
        emotion = _EMOTION_ALIASES[emotion]
    if emotion not in _ALLOWED_EMOTIONS:
        emotion = "neutral"
    return emotion  # type: ignore[return-value]


class EmotionAssessment(BaseModel):
    emotion: EmotionLabel = "neutral"

    @classmethod
    def from_raw(cls, raw: Dict[str, Any]) -> "EmotionAssessment":
        emotion = raw.get("emotion", raw.get("top_emotion", "neutral"))
        return cls(emotion=normalize_emotion_label(emotion))


class ReadSentenceAssessment(BaseModel):
    has_assessment: bool = False
    accuracy_score: float = 0.0
    fluency_score: float = 0.0
    integrity_score: float = 0.0
    phone_score: float = 0.0
    tone_score: float = 0.0
    emotion_score: float = 0.0
    total_score: float = 0.0
    is_rejected: bool = False

    @classmethod
    def from_raw(cls, raw: Dict[str, Any]) -> "ReadSentenceAssessment":
        score_keys = (
            "accuracy_score",
            "fluency_score",
            "integrity_score",
            "phone_score",
            "tone_score",
            "emotion_score",
            "total_score",
        )
        has_assessment = raw.get("has_assessment")
        if has_assessment is None:
            has_assessment = any(raw.get(key) is not None for key in score_keys)
        else:
            has_assessment = to_bool(has_assessment)
        return cls(
            has_assessment=has_assessment,
            accuracy_score=clamp_score(raw.get("accuracy_score"), default=75.0),
            fluency_score=clamp_score(raw.get("fluency_score"), default=75.0),
            integrity_score=clamp_score(raw.get("integrity_score"), default=75.0),
            phone_score=clamp_score(raw.get("phone_score"), default=75.0),
            tone_score=clamp_score(raw.get("tone_score"), default=75.0),
            emotion_score=clamp_score(raw.get("emotion_score"), default=75.0),
            total_score=clamp_score(raw.get("total_score"), default=75.0),
            is_rejected=to_bool(raw.get("is_rejected")),
        )


class NormalizedSignals(BaseModel):
    emotional_risk: float = 0.0
    correction_readiness: float = 0.5
    confidence_need: float = 0.5
    simplification_need: float = 0.5
    pronunciation_priority: float = 0.0
    content_priority: float = 0.0
    reject_risk: float = 0.0
    overall_performance: float = 0.0


class StrategyDecision(BaseModel):
    should_correct: bool = False
    correction_target: Literal["none", "pronunciation", "content", "mixed"] = "none"
    correction_timing: Literal["immediate", "after_response", "skip"] = "skip"
    correction_style: Literal[
        "explicit",
        "recast",
        "hint",
        "model_and_retry",
        "encourage_and_retry",
    ] = "recast"
    affect_style: Literal[
        "comfort",
        "encourage",
        "neutral",
        "challenge_gently",
    ] = "neutral"
    language_level: Literal["original", "simplified", "very_simple"] = "original"
    primary_focus: Literal["none", "pronunciation", "content", "confidence"] = "none"
    secondary_focus: Literal["none", "pronunciation", "content", "confidence"] = "none"
    start_with_encouragement: bool = True
    invite_retry: bool = False
    example_needed: bool = False
    primary_message_goal: List[
        Literal["encourage", "correct", "guide", "retry", "continue_topic"]
    ] = Field(default_factory=list)
    rationale: Dict[str, Any] = Field(default_factory=dict)
