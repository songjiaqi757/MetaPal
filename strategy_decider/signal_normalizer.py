from .strategy_schema import EmotionAssessment, NormalizedSignals, ReadSentenceAssessment


EMOTION_MAP = {
    "joy": {
        "emotional_risk": 0.15,
        "correction_readiness": 0.80,
        "confidence_need": 0.20,
        "simplification_need": 0.20,
    },
    "trust": {
        "emotional_risk": 0.10,
        "correction_readiness": 0.90,
        "confidence_need": 0.15,
        "simplification_need": 0.15,
    },
    "fear": {
        "emotional_risk": 0.85,
        "correction_readiness": 0.25,
        "confidence_need": 0.85,
        "simplification_need": 0.80,
    },
    "surprise": {
        "emotional_risk": 0.45,
        "correction_readiness": 0.50,
        "confidence_need": 0.45,
        "simplification_need": 0.60,
    },
    "sadness": {
        "emotional_risk": 0.75,
        "correction_readiness": 0.30,
        "confidence_need": 0.90,
        "simplification_need": 0.70,
    },
    "disgust": {
        "emotional_risk": 0.65,
        "correction_readiness": 0.30,
        "confidence_need": 0.45,
        "simplification_need": 0.50,
    },
    "anger": {
        "emotional_risk": 0.90,
        "correction_readiness": 0.15,
        "confidence_need": 0.70,
        "simplification_need": 0.45,
    },
    "anticipation": {
        "emotional_risk": 0.20,
        "correction_readiness": 0.78,
        "confidence_need": 0.20,
        "simplification_need": 0.20,
    },
    "neutral": {
        "emotional_risk": 0.30,
        "correction_readiness": 0.55,
        "confidence_need": 0.40,
        "simplification_need": 0.35,
    },
}


def clamp(x: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, x))


class SignalNormalizer:
    def normalize(
        self,
        emotion: EmotionAssessment,
        assessment: ReadSentenceAssessment,
    ) -> NormalizedSignals:
        emo = EMOTION_MAP.get(emotion.emotion, EMOTION_MAP["neutral"])

        if assessment.has_assessment:
            pronunciation_quality = (
                assessment.phone_score * 0.45
                + assessment.tone_score * 0.35
                + assessment.emotion_score * 0.20
            ) / 100.0
            pronunciation_priority = 1.0 - pronunciation_quality

            content_quality = (
                assessment.accuracy_score * 0.40
                + assessment.integrity_score * 0.30
                + assessment.fluency_score * 0.30
            ) / 100.0
            content_priority = 1.0 - content_quality

            overall_performance = clamp(assessment.total_score / 100.0)
            reject_risk = 1.0 if assessment.is_rejected else 0.0
        else:
            pronunciation_priority = 0.0
            content_priority = 0.0
            overall_performance = 0.75
            reject_risk = 0.0

        emotional_risk = emo["emotional_risk"]
        correction_readiness = emo["correction_readiness"]
        confidence_need = emo["confidence_need"]
        simplification_need = emo["simplification_need"]

        if assessment.has_assessment and overall_performance < 0.45:
            confidence_need += 0.25
            simplification_need += 0.20
            correction_readiness -= 0.15
        elif assessment.has_assessment and overall_performance < 0.60:
            confidence_need += 0.15
            simplification_need += 0.10
            correction_readiness -= 0.08
        elif assessment.has_assessment and overall_performance >= 0.85 and emotional_risk < 0.50:
            correction_readiness += 0.08
            confidence_need -= 0.05
            simplification_need -= 0.05

        if reject_risk >= 1.0:
            confidence_need += 0.20
            simplification_need += 0.15
            correction_readiness -= 0.20

        return NormalizedSignals(
            emotional_risk=clamp(emotional_risk),
            correction_readiness=clamp(correction_readiness),
            confidence_need=clamp(confidence_need),
            simplification_need=clamp(simplification_need),
            pronunciation_priority=clamp(pronunciation_priority),
            content_priority=clamp(content_priority),
            reject_risk=clamp(reject_risk),
            overall_performance=clamp(overall_performance),
        )
