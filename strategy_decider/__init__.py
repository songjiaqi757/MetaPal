from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

try:
    import yaml
except ModuleNotFoundError:
    yaml = None

from .strategy_handler import StrategyDecisionHandler


DEFAULT_CONFIG: Dict[str, Any] = {
    "thresholds": {
        "high_emotional_risk": 0.75,
        "low_correction_readiness": 0.35,
        "strong_priority": 0.55,
        "pronunciation_priority_high": 0.40,
        "content_priority_high": 0.35,
        "mixed_gap": 0.08,
        "overall_low": 0.60,
        "overall_good": 0.85,
    }
}


@dataclass
class InteractionDecision:
    strategy: str
    ui_effect: str
    avatar_action: str
    system_instruction: str
    correction_level: str
    effect_signal: str = "none"



def _load_default_config() -> Dict[str, Any]:
    config_path = Path(__file__).with_name("default_rules.yaml")

    if yaml is None:
        return DEFAULT_CONFIG.copy()

    try:
        with config_path.open("r", encoding="utf-8") as fh:
            return yaml.safe_load(fh) or DEFAULT_CONFIG.copy()
    except FileNotFoundError:
        return DEFAULT_CONFIG.copy()


_HANDLER = StrategyDecisionHandler(config=_load_default_config())



def _build_assessment(asr_data: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    asr_data = asr_data or {}
    score_keys = (
        "accuracy_score",
        "fluency_score",
        "integrity_score",
        "phone_score",
        "tone_score",
        "emotion_score",
        "total_score",
    )
    has_assessment = any(asr_data.get(key) is not None for key in score_keys)
    fallback_score = 75.0
    total_score = asr_data.get("total_score", fallback_score)
    accuracy = asr_data.get("accuracy_score", total_score)
    fluency = asr_data.get("fluency_score", total_score)
    integrity = asr_data.get("integrity_score", total_score)

    return {
        "has_assessment": has_assessment,
        "accuracy_score": accuracy,
        "fluency_score": fluency,
        "integrity_score": integrity,
        "phone_score": asr_data.get("phone_score", accuracy),
        "tone_score": asr_data.get("tone_score", fluency),
        "emotion_score": asr_data.get("emotion_score", integrity),
        "total_score": total_score,
        "is_rejected": asr_data.get("is_rejected", False) if has_assessment else False,
    }



def _map_strategy(shared_states: Dict[str, Any], content_eval: Optional[Dict[str, Any]]) -> InteractionDecision:
    content_eval = content_eval or {}
    strategy_decision = shared_states.get("strategy_decision_dict", {})
    prompt_hint = shared_states.get("strategy_prompt_hint", "")

    affect_style = strategy_decision.get("affect_style", "neutral")
    should_correct = strategy_decision.get("should_correct", False)
    correction_target = strategy_decision.get("correction_target", "none")
    correction_style = strategy_decision.get("correction_style", "recast")
    invite_retry = strategy_decision.get("invite_retry", False)
    primary_focus = strategy_decision.get("primary_focus", "none")

    strategy = "Correct"
    ui_effect = "mode-focus"
    avatar_action = "nod"
    effect_signal = "check" if should_correct else "none"

    if content_eval.get("is_off_topic"):
        strategy = "Redirect"
        ui_effect = "mode-helper-hint"
        avatar_action = "lean_forward"
        effect_signal = "none"
        prompt_hint = f"{prompt_hint} 用户当前有些偏题，请自然把对话带回教学主题。".strip()
    elif affect_style == "comfort":
        strategy = "Comfort"
        ui_effect = "mode-healing"
        avatar_action = "concern"
    elif affect_style == "encourage":
        strategy = "Encourage"
        ui_effect = "mode-warm-glow"
        avatar_action = "warm_smile"
        effect_signal = "clap" if invite_retry or not should_correct else "check"
    elif affect_style == "challenge_gently":
        strategy = "Challenge"
        ui_effect = "mode-celebrate"
        avatar_action = "applause"
        effect_signal = "clap"
    elif not should_correct:
        if invite_retry or primary_focus == "confidence":
            strategy = "Encourage"
            ui_effect = "mode-warm-glow"
            avatar_action = "warm_smile"
            effect_signal = "clap" if invite_retry else "none"
        else:
            strategy = "Guide"
            ui_effect = "mode-helper-hint"
            avatar_action = "lean_forward"
    elif correction_target == "content":
        strategy = "Refine"
    elif correction_target == "mixed":
        strategy = "Guide"
        ui_effect = "mode-helper-hint"
        avatar_action = "lean_forward"

    correction_level_map = {
        "encourage_and_retry": "None",
        "hint": "Soft",
        "model_and_retry": "Soft",
        "recast": "Standard",
        "explicit": "Hard" if affect_style == "challenge_gently" else "Standard",
    }
    correction_level = "None" if not should_correct else correction_level_map.get(correction_style, "Standard")

    if content_eval.get("has_grammar_error") and strategy == "Correct":
        strategy = "Refine"

    return InteractionDecision(
        strategy=strategy,
        ui_effect=ui_effect,
        avatar_action=avatar_action,
        system_instruction=prompt_hint,
        correction_level=correction_level,
        effect_signal=effect_signal,
    )



def decide_teaching_strategy(
    asr_data: Optional[Dict[str, Any]], user_emotion: str, content_eval: Optional[Dict[str, Any]] = None
) -> InteractionDecision:
    shared_states = {
        "emotion_assessment": {"emotion": user_emotion or "neutral"},
        "read_sentence_assessment": _build_assessment(asr_data),
    }
    _HANDLER.on_user_turn_end(session_ctx=None, shared_states=shared_states)
    return _map_strategy(shared_states, content_eval)
