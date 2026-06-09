import json
import threading
from copy import deepcopy
from pathlib import Path

from django.conf import settings
from django.utils import timezone


_state_lock = threading.Lock()
_latest_global = None
_latest_by_user = {}
_latest_by_conversation = {}


def _state_dir():
    path = Path(settings.MEDIA_ROOT) / "emotion_state"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _write_snapshot(state):
    snapshot_path = _state_dir() / "latest.json"
    snapshot_path.write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def update_emotion_state(
    *,
    user_id,
    conversation_id=None,
    emotion_result=None,
    source="video_frame",
):
    """
    Store the latest standardized emotion output for other modules.

    Other services should read this through get_latest_emotion_state() instead of
    reaching into the video API response or frontend code.
    """
    result = emotion_result or {}
    state = {
        "timestamp": timezone.now().isoformat(),
        "user_id": user_id,
        "conversation_id": conversation_id,
        "source": source,
        "emotion": result.get("emotion", "neutral"),
        "confidence": result.get("confidence", 0.0),
        "learning_state": result.get("learning_state", "calm"),
        "learning_confidence": result.get("learning_confidence", 0.0),
        "rationale": result.get(
            "learning_rationale",
            result.get("rationale", ""),
        ),
        "engagement": result.get("engagement", 0.0),
        "has_face": result.get("has_face", False),
        "valence": result.get("valence", 0.0),
        "arousal": result.get("arousal", 0.0),
        "dominance": result.get("dominance", 0.5),
        "raw": deepcopy(result),
    }

    with _state_lock:
        global _latest_global
        _latest_global = state
        if user_id is not None:
            _latest_by_user[user_id] = state
        if conversation_id is not None:
            _latest_by_conversation[conversation_id] = state
        _write_snapshot(state)

    return deepcopy(state)


def get_latest_emotion_state(user_id=None, conversation_id=None):
    """
    Return the latest emotion state.

    Preference order:
    1. conversation_id-specific state
    2. user_id-specific state
    3. latest global state
    """
    with _state_lock:
        if conversation_id is not None and conversation_id in _latest_by_conversation:
            return deepcopy(_latest_by_conversation[conversation_id])
        if user_id is not None and user_id in _latest_by_user:
            return deepcopy(_latest_by_user[user_id])
        return deepcopy(_latest_global)


def get_emotion_state_snapshot_path():
    return str(_state_dir() / "latest.json")
