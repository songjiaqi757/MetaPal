from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

try:
    import jieba
except ModuleNotFoundError:
    jieba = None

from django.conf import settings

from chat.services.llm_service import create_chat_completion


INTENT_LABELS = {
    "answer_task": "回答任务",
    "read_sentence": "朗读练习",
    "ask_question": "主动提问",
    "request_help": "请求帮助",
    "retry_practice": "再次练习",
    "casual_chat": "自由表达",
    "off_topic": "偏离主题",
    "silence_or_noise": "语音不稳定",
    "unknown": "尚未确定",
}

INTERACTION_STYLE_LABELS = {
    "comfort_first": "先安抚再引导",
    "model_and_retry": "先示范再邀请重试",
    "answer_then_refine": "先回答再轻修正",
    "light_prompt": "轻提示推进",
    "redirect_topic": "自然拉回主题",
    "encourage_retry": "鼓励后重试",
    "free_talk": "自然对话",
}

AFFECT_STYLE_BY_EMOTION = {
    "joy": "challenge_gently",
    "trust": "encourage",
    "fear": "comfort",
    "surprise": "neutral",
    "sadness": "comfort",
    "disgust": "neutral",
    "anger": "comfort",
    "anticipation": "encourage",
    "neutral": "neutral",
    "unknown": "neutral",
}

STOPWORDS = {
    "我",
    "你",
    "他",
    "她",
    "它",
    "我们",
    "你们",
    "他们",
    "一下",
    "一个",
    "这个",
    "那个",
    "这里",
    "那里",
    "然后",
    "就是",
    "的话",
    "一下子",
    "有点",
    "还是",
    "已经",
    "可以",
    "是不是",
    "什么",
    "怎么",
    "为什么",
    "请问",
}


def _clean_json_block(text: str) -> Optional[Dict[str, Any]]:
    if not text:
        return None
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _extract_keywords(text: str, limit: int = 4) -> List[str]:
    text = (text or "").strip()
    if not text:
        return []

    if jieba is not None:
        tokens = []
        for token in jieba.cut(text):
            token = token.strip()
            if not token or token in STOPWORDS:
                continue
            if re.fullmatch(r"[\W_]+", token):
                continue
            if len(token) == 1 and token not in {"读", "说", "问", "帮"}:
                continue
            tokens.append(token)
        deduped = []
        for token in tokens:
            if token not in deduped:
                deduped.append(token)
            if len(deduped) >= limit:
                break
        if deduped:
            return deduped

    fallback = re.findall(r"[\u4e00-\u9fffA-Za-z0-9]{2,}", text)
    deduped = []
    for token in fallback:
        if token not in STOPWORDS and token not in deduped:
            deduped.append(token)
        if len(deduped) >= limit:
            break
    return deduped


def _rule_hypotheses(
    *,
    text: str,
    emotion: str,
    ise_assessment: Optional[Dict[str, Any]],
    content_eval: Optional[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    text = (text or "").strip()
    lower_text = text.lower()
    content_eval = content_eval or {}
    has_ise = bool(ise_assessment and any(ise_assessment.get(k) is not None for k in ("total_score", "phone_score", "tone_score")))
    is_rejected = bool(ise_assessment and ise_assessment.get("is_rejected"))
    hypotheses: List[Dict[str, Any]] = []

    def add(intent: str, confidence: float, interaction_style: str, reason: str) -> None:
        hypotheses.append(
            {
                "intent": intent,
                "intent_label": INTENT_LABELS.get(intent, intent),
                "confidence": round(confidence, 2),
                "interaction_style": interaction_style,
                "interaction_style_label": INTERACTION_STYLE_LABELS.get(interaction_style, interaction_style),
                "reason": reason,
            }
        )

    if not text or is_rejected:
        add("silence_or_noise", 0.9, "encourage_retry", "当前轮语音为空或被拒识，优先视为语音不稳定。")
    if content_eval.get("is_off_topic"):
        add("off_topic", 0.85, "redirect_topic", "内容评估提示当前话题偏离教学任务。")
    if any(phrase in text for phrase in ("再来", "再说", "重试", "再读", "读一遍", "我再", "再练")):
        add("retry_practice", 0.88, "model_and_retry", "用户显式表达再次尝试或继续练习。")
    if any(phrase in text for phrase in ("什么意思", "为什么", "怎么说", "怎么读", "怎么念", "是什么")):
        add("ask_question", 0.86, "answer_then_refine", "文本中包含明显的提问或求解释表达。")
    if any(phrase in text for phrase in ("帮我", "不会", "不懂", "听不懂", "教我", "可以帮")) or emotion in {"fear", "sadness"}:
        add("request_help", 0.78 if text else 0.72, "comfort_first", "文本求助或情绪显示需要更多支持。")
    if has_ise and len(text) <= 20:
        add("read_sentence", 0.76, "model_and_retry", "当前轮存在朗读评测分数，且文本长度像口语练习。")
    if any(phrase in lower_text for phrase in ("你好", "hello", "hi", "早上好", "晚上好")):
        add("casual_chat", 0.63, "free_talk", "内容更像寒暄或开场。")
    if not hypotheses:
        add("answer_task", 0.58, "light_prompt", "默认视为围绕学习任务的回答或表达。")

    return sorted(hypotheses, key=lambda item: item["confidence"], reverse=True)[:3]


def _build_fallback_script(
    *,
    text: str,
    emotion: str,
    selected: Dict[str, Any],
    ise_assessment: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    total_score = None
    if ise_assessment:
        total_score = ise_assessment.get("total_score")
    low_score = isinstance(total_score, (int, float)) and total_score < 60
    affect_style = AFFECT_STYLE_BY_EMOTION.get(emotion, "neutral")
    interaction_style = selected.get("interaction_style") or "light_prompt"
    intent = selected.get("intent") or "unknown"

    opening = "先接住用户当前状态，再顺势推进下一步。"
    coaching = "围绕当前任务给一个最小而明确的引导。"
    next_step = "给出一个可立即执行的下一步。"
    primary_goal = "keep_conversation_flow"
    start_with_encouragement = affect_style in {"comfort", "encourage"}
    invite_retry = interaction_style in {"model_and_retry", "encourage_retry"}
    example_needed = interaction_style in {"model_and_retry", "answer_then_refine"}

    if intent == "silence_or_noise":
        opening = "说明这次可能没有清楚收到语音，不把问题归因到用户能力。"
        coaching = "请用户在更安静环境或更靠近麦克风再试一次。"
        next_step = "邀请重新说一遍。"
        primary_goal = "recover_input"
        invite_retry = True
        example_needed = False
    elif intent == "request_help":
        opening = "先安抚并确认可以一起解决。"
        coaching = "用更简单的话解释当前问题，必要时先示范。"
        next_step = "给用户一个更轻量的回答或跟读机会。"
        primary_goal = "reduce_pressure"
        start_with_encouragement = True
        example_needed = True
    elif intent == "ask_question":
        opening = "先正面回应用户的问题。"
        coaching = "回答后只补一个和当前任务最相关的提示。"
        next_step = "邀请用户基于答案再说一遍或继续。"
        primary_goal = "answer_then_guide"
    elif intent in {"retry_practice", "read_sentence"}:
        opening = "肯定用户愿意继续练习。"
        coaching = "如果发音压力较高，先示范；否则指出一个最主要的问题。"
        next_step = "请用户立刻重试一句。"
        primary_goal = "practice_loop"
        invite_retry = True
        example_needed = True
    elif intent == "off_topic":
        opening = "先自然接住，再轻轻拉回当前学习任务。"
        coaching = "不要展开新话题，只给一句过渡。"
        next_step = "抛出一个很容易接住的任务相关问题。"
        primary_goal = "redirect_task"
    elif intent == "casual_chat":
        opening = "自然回应寒暄。"
        coaching = "保持轻松，不急着纠错。"
        next_step = "顺势过渡回当前练习。"
        primary_goal = "warm_start"
    elif low_score:
        opening = "先肯定努力，再缩小反馈范围。"
        coaching = "只纠正一个最主要的问题，避免连续纠错。"
        next_step = "给一句简短示范或一个很短的追问。"
        primary_goal = "focused_correction"

    return {
        "affect_style": affect_style,
        "primary_message_goal": primary_goal,
        "start_with_encouragement": start_with_encouragement,
        "invite_retry": invite_retry,
        "example_needed": example_needed,
        "opening": opening,
        "coaching": coaching,
        "next_step": next_step,
        "reference_text": text,
    }


def _llm_hypotheses(
    *,
    text: str,
    emotion_state: Optional[Dict[str, Any]],
    ise_assessment: Optional[Dict[str, Any]],
    content_eval: Optional[Dict[str, Any]],
    rule_hypotheses: List[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    if not text:
        return None
    if not (
        getattr(settings, "DEEPSEEK_API_KEY", None)
        or getattr(settings, "ZHIPU_API_KEY", None)
    ):
        return None

    prompt = {
        "text": text,
        "emotion_state": emotion_state or {},
        "ise_assessment": ise_assessment or {},
        "content_eval": content_eval or {},
        "rule_hypotheses": rule_hypotheses,
    }
    messages = [
        {
            "role": "system",
            "content": (
                "You infer spoken-learning intent for a Chinese tutoring interface. "
                "Return JSON only. Prioritize your own judgment from text, emotion, and pronunciation signals. "
                "Generate 2-3 plausible hypotheses, choose one final intent, "
                "recommend one interaction_style, and produce a callable response_script. "
                "Valid intents: answer_task, read_sentence, ask_question, request_help, "
                "retry_practice, casual_chat, off_topic, silence_or_noise, unknown. "
                "Valid interaction_style: comfort_first, model_and_retry, answer_then_refine, "
                "light_prompt, redirect_topic, encourage_retry, free_talk. "
                "The provided rule_hypotheses are fallback candidates only; you may disagree with them. "
                "Output schema: "
                "{"
                "\"user_state_summary\": string, "
                "\"selected_intent\": string, "
                "\"interaction_style\": string, "
                "\"keywords\": [string], "
                "\"response_script\": {"
                "\"affect_style\": string, "
                "\"primary_message_goal\": string, "
                "\"start_with_encouragement\": boolean, "
                "\"invite_retry\": boolean, "
                "\"example_needed\": boolean, "
                "\"opening\": string, "
                "\"coaching\": string, "
                "\"next_step\": string"
                "}, "
                "\"hypotheses\": ["
                "{"
                "\"intent\": string, "
                "\"confidence\": number, "
                "\"interaction_style\": string, "
                "\"reason\": string, "
                "\"scenario\": string, "
                "\"evidence\": [string]"
                "}"
                "]"
                "}."
            ),
        },
        {
            "role": "user",
            "content": json.dumps(prompt, ensure_ascii=False),
        },
    ]
    response = create_chat_completion(
        model="glm-4",
        messages=messages,
        temperature=0.2,
        top_p=0.8,
        max_tokens=300,
    )
    raw = response.choices[0].message.content
    return _clean_json_block(raw)


def infer_user_intent(
    *,
    text: str,
    emotion_state: Optional[Dict[str, Any]] = None,
    ise_assessment: Optional[Dict[str, Any]] = None,
    content_eval: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    text = (text or "").strip()
    emotion = (emotion_state or {}).get("emotion") or "neutral"
    keywords = _extract_keywords(text)
    fallback_hypotheses = _rule_hypotheses(
        text=text,
        emotion=emotion,
        ise_assessment=ise_assessment,
        content_eval=content_eval,
    )
    fallback_selected = fallback_hypotheses[0] if fallback_hypotheses else {
        "intent": "unknown",
        "intent_label": INTENT_LABELS["unknown"],
        "confidence": 0.0,
        "interaction_style": "light_prompt",
        "interaction_style_label": INTERACTION_STYLE_LABELS["light_prompt"],
        "reason": "没有可用线索，使用兜底意图。",
    }

    selected = dict(fallback_selected)
    hypotheses = list(fallback_hypotheses)
    source = "rules_fallback"
    llm_result = None
    response_script = _build_fallback_script(
        text=text,
        emotion=emotion,
        selected=selected,
        ise_assessment=ise_assessment,
    )
    user_state_summary = ""

    try:
        llm_result = _llm_hypotheses(
            text=text,
            emotion_state=emotion_state,
            ise_assessment=ise_assessment,
            content_eval=content_eval,
            rule_hypotheses=fallback_hypotheses,
        )
    except Exception:
        llm_result = None

    if llm_result:
        llm_hypotheses = llm_result.get("hypotheses") or []
        if llm_hypotheses:
            hypotheses = []
            for item in llm_hypotheses[:3]:
                intent = item.get("intent") or "unknown"
                interaction_style = item.get("interaction_style") or "light_prompt"
                hypotheses.append(
                    {
                        "intent": intent,
                        "intent_label": INTENT_LABELS.get(intent, intent),
                        "confidence": round(float(item.get("confidence", 0.0)), 2),
                        "interaction_style": interaction_style,
                        "interaction_style_label": INTERACTION_STYLE_LABELS.get(interaction_style, interaction_style),
                        "reason": item.get("reason") or "",
                        "scenario": item.get("scenario") or "",
                        "evidence": item.get("evidence") or [],
                    }
                )
            if hypotheses:
                selected = hypotheses[0]
                source = "llm"
        else:
            source = "llm_with_rule_selection"

        chosen_intent = llm_result.get("selected_intent")
        if chosen_intent:
            selected["intent"] = chosen_intent
            selected["intent_label"] = INTENT_LABELS.get(chosen_intent, chosen_intent)
        chosen_style = llm_result.get("interaction_style")
        if chosen_style:
            selected["interaction_style"] = chosen_style
            selected["interaction_style_label"] = INTERACTION_STYLE_LABELS.get(chosen_style, chosen_style)
        llm_keywords = llm_result.get("keywords")
        if isinstance(llm_keywords, list) and llm_keywords:
            keywords = [str(item).strip() for item in llm_keywords if str(item).strip()][:5]
        llm_script = llm_result.get("response_script")
        if isinstance(llm_script, dict) and llm_script:
            response_script = {
                "affect_style": str(llm_script.get("affect_style") or response_script["affect_style"]),
                "primary_message_goal": str(llm_script.get("primary_message_goal") or response_script["primary_message_goal"]),
                "start_with_encouragement": bool(llm_script.get("start_with_encouragement", response_script["start_with_encouragement"])),
                "invite_retry": bool(llm_script.get("invite_retry", response_script["invite_retry"])),
                "example_needed": bool(llm_script.get("example_needed", response_script["example_needed"])),
                "opening": str(llm_script.get("opening") or response_script["opening"]),
                "coaching": str(llm_script.get("coaching") or response_script["coaching"]),
                "next_step": str(llm_script.get("next_step") or response_script["next_step"]),
                "reference_text": text,
            }
        user_state_summary = str(llm_result.get("user_state_summary") or "").strip()

    if not user_state_summary:
        user_state_summary = (
            f"用户当前更像在进行“{selected['intent_label']}”，"
            f"适合采用“{selected['interaction_style_label']}”的回应方式。"
        )

    return {
        "intent": selected["intent"],
        "intent_label": selected["intent_label"],
        "keywords": keywords,
        "interaction_style": selected["interaction_style"],
        "interaction_style_label": selected["interaction_style_label"],
        "confidence": selected["confidence"],
        "reason": selected["reason"],
        "hypotheses": hypotheses,
        "user_state_summary": user_state_summary,
        "response_script": response_script,
        "source": source,
        "text": text,
    }
