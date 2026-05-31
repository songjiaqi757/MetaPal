from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from strategy_decider.strategy_handler import StrategyDecisionHandler
else:
    from .strategy_handler import StrategyDecisionHandler


def run_case(name, emotion, assessment):
    print("=" * 60)
    print(name)

    shared_states = {
        "emotion_assessment": {"emotion": emotion},
        "read_sentence_assessment": assessment,
    }

    handler = StrategyDecisionHandler()
    handler.on_user_turn_end(session_ctx=None, shared_states=shared_states)

    print(shared_states.get("strategy_decision_dict"))
    print(shared_states.get("strategy_prompt_hint"))
    print(shared_states.get("normalized_signals_dict"))


if __name__ == "__main__":
    run_case(
        "高兴 + 表现好",
        "joy",
        {
            "accuracy_score": 92,
            "fluency_score": 90,
            "integrity_score": 90,
            "phone_score": 90,
            "tone_score": 88,
            "emotion_score": 90,
            "total_score": 91,
            "is_rejected": False,
        },
    )

    run_case(
        "恐惧 + 发音较低",
        "fear",
        {
            "accuracy_score": 80,
            "fluency_score": 75,
            "integrity_score": 80,
            "phone_score": 45,
            "tone_score": 50,
            "emotion_score": 60,
            "total_score": 62,
            "is_rejected": False,
        },
    )

    run_case(
        "悲伤 + 拒识",
        "sadness",
        {
            "accuracy_score": 0,
            "fluency_score": 0,
            "integrity_score": 0,
            "phone_score": 0,
            "tone_score": 0,
            "emotion_score": 0,
            "total_score": 0,
            "is_rejected": True,
        },
    )
