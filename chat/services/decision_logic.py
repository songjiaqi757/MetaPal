# chat/services/decision_logic.py


class InteractionDecision:
    """
    决策结果对象：封装了所有需要传递给下游（前端/LLM）的控制指令
    """

    def __init__(
        self,
        strategy,
        ui_effect,
        avatar_action,
        system_instruction,
        correction_level,
        effect_signal="none",
    ):
        self.strategy = strategy  # 策略名称 (用于日志统计/前端调试显示)
        self.ui_effect = ui_effect  # 前端 CSS 类名 (控制背景光效/氛围)
        self.avatar_action = avatar_action  # 数字人动作触发指令 (控制 Live2D)
        self.system_instruction = (
            system_instruction  # 注入给 LLM 的 System Prompt 核心指令
        )
        self.correction_level = correction_level  # 纠错严格程度: "None"(不纠), "Soft"(隐性), "Standard"(标准), "Hard"(严格)
        self.effect_signal = (
            effect_signal  # 特效信号: "flower", "clap", "check", "none"
        )


def decide_teaching_strategy(
    asr_data: dict, user_emotion: str, content_eval: dict = None
) -> InteractionDecision:
    """
    融合情感、发音、内容 三维数据，动态生成教学策略。

    参数:
        asr_data (dict): ASR XML 解析后的发音评分数据 (total_score, integrity_score 等)
        user_emotion (str): 面部表情标签 (['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral'])
        content_eval (dict): [可选] 内容评估结果 (是否跑题、是否有语法错误等)，目前可传 None，默认无错。
    """

    # =======================================================
    # 1. 数据解析与归一化 (Data Parsing)
    # =======================================================

    # ASR 硬指标提取
    total_score = asr_data.get("total_score", 0.0)  # 总分 (0-100)
    integrity = asr_data.get("integrity_score", 0.0)  # 完整度 (句子是否说完)
    accuracy = asr_data.get("accuracy_score", 0.0)  # 准确度 (发音是否标准)
    fluency = asr_data.get("fluency_score", 0.0)  # 流利度 (是否有停顿/卡壳)

    # 情感数据归一化
    emotion = user_emotion.lower() if user_emotion else "neutral"

    # 内容评估数据 (给予默认值，防止空指针)
    if content_eval is None:
        content_eval = {"has_grammar_error": False, "is_off_topic": False}

    has_grammar_error = content_eval.get("has_grammar_error", False)
    is_off_topic = content_eval.get("is_off_topic", False)

    # =======================================================
    # 2. 情感分组 (Psychological Grouping)
    # =======================================================

    # 高唤醒负面情绪 (High Arousal Negative) -> 此时大脑杏仁核激活，前额叶抑制，无法进行认知学习。
    # 策略：必须立即阻断教学，进行安抚。
    CRITICAL_NEGATIVE = ["angry", "fear", "disgust"]

    # 低唤醒负面情绪 (Low Arousal Negative) -> 缺乏多巴胺，动力不足。
    # 策略：需要鼓励和正向反馈。
    LOW_ENERGY_NEGATIVE = ["sad"]

    # 认知困惑 (Cognitive Dissonance) -> 学习发生的时刻，但需要支架。
    # 注意：在学习场景中，Surprise 往往代表"没想到这么难"或"被卡住"。
    CONFUSION = ["surprise", "confused"]

    # 积极/平稳情绪 -> 适合高强度学习或挑战的心流状态。
    POSITIVE_NEUTRAL = ["happy", "neutral"]

    # =======================================================
    # 3. 决策逻辑分支
    # =======================================================

    # -------------------------------------------------------
    # 场景 A
    # 触发: 用户非常生气、害怕或厌恶
    # -------------------------------------------------------
    if emotion in CRITICAL_NEGATIVE:
        return InteractionDecision(
            strategy="Comfort",  # 策略：安抚
            ui_effect="mode-healing",  # UI：治愈系柔光 (蓝/淡紫)
            avatar_action="concern",  # 动作：担忧/安抚手势
            correction_level="None",  # 纠错：绝对禁止
            effect_signal="none",  # 安抚模式不触发特效
            system_instruction=(
                f"User is expressing strong negative emotion ({emotion}). "
                "STOP TEACHING immediately. Do NOT correct any grammar or pronunciation errors. "
                "Show empathy and concern. Ask if they want to take a break or talk about what's wrong."
            ),
        )

    # -------------------------------------------------------
    # 场景 B: 挫败与低落
    # 触发: 用户悲伤，或者发音不及格(<50分)且没在笑
    # -------------------------------------------------------
    if emotion in LOW_ENERGY_NEGATIVE or (
        total_score < 50 and emotion not in POSITIVE_NEUTRAL
    ):
        return InteractionDecision(
            strategy="Encourage",  # 策略：鼓励
            ui_effect="mode-warm-glow",  # UI：暖光 (橙/黄)
            avatar_action="warm_smile",  # 动作：温暖微笑
            correction_level="None",  # 纠错：暂时忽略，保护自尊
            effect_signal="clap",  # 鼓励模式触发鼓掌特效
            system_instruction=(
                "User seems sad or frustrated with low performance. "
                "Ignore mistakes for now. Validate their effort (e.g., 'Good try'). "
                "Keep the conversation simple and supportive to build confidence."
            ),
        )

    # -------------------------------------------------------
    # 场景 C
    # 触发: 句子没说完(完整度低) 或 表情惊讶(困惑)
    # -------------------------------------------------------
    if integrity < 60 or emotion in CONFUSION:
        return InteractionDecision(
            strategy="Guide",  # 策略：引导/简化
            ui_effect="mode-helper-hint",  # UI：提示卡片风格
            avatar_action="lean_forward",  # 动作：身体前倾 (倾听)
            correction_level="Soft",  # 纠错：隐性纠错
            effect_signal="check",  # 引导模式触发对号特效
            system_instruction=(
                "User is confused or couldn't finish the sentence. "
                "Do not strictly correct. Instead, offer a 'Helpful Hint' or guess what they wanted to say. "
                "Simplify your vocabulary significantly (HSK 1 level)."
            ),
        )

    # -------------------------------------------------------
    # 场景 D
    # 触发: 内容检测显示跑题
    # -------------------------------------------------------
    if is_off_topic:
        return InteractionDecision(
            strategy="Redirect",  # 策略：拉回话题
            ui_effect="mode-helper-hint",  # UI：提示模式
            avatar_action="lean_forward",  # 动作：关注
            correction_level="None",  # 纠错：不纠错，重在逻辑引导
            effect_signal="none",  # 重定向模式不触发特效
            system_instruction=(
                "User is going off-topic. Gently bring the conversation back to the lesson theme. "
                "Acknowledge what they said, but bridge it back to the current topic."
            ),
        )

    # -------------------------------------------------------
    # 场景 E
    # 触发: 发音很好(>80分)，心情也好，但内容有语法错误
    # 说明: 用户可能觉得自己说对了，这时候需要委婉指出，不能只夸发音。
    # -------------------------------------------------------
    if has_grammar_error and total_score > 80:
        return InteractionDecision(
            strategy="Refine",  # 策略：精修
            ui_effect="mode-focus",  # UI：聚焦模式
            avatar_action="nod",  # 动作：点头
            correction_level="Standard",  # 纠错：标准 (指出语法问题)
            effect_signal="check",  # 精修模式触发对号特效
            system_instruction=(
                "User has good pronunciation but made a GRAMMAR mistake. "
                "Do not strictly scold. Instead, use the 'Recast' technique: "
                "Repeat their sentence back to them naturally with the correct grammar. "
                "Example: User says 'I goed', you say 'Oh, you WENT there? Nice!'"
            ),
        )

    # -------------------------------------------------------
    # 场景 F
    # 触发: 发音完美(>88分) + 情绪积极 + 无语法错误
    # -------------------------------------------------------
    if total_score > 88 and emotion in POSITIVE_NEUTRAL and not has_grammar_error:
        return InteractionDecision(
            strategy="Challenge",  # 策略：挑战
            ui_effect="mode-celebrate",  # UI：烟花/庆祝特效
            avatar_action="applause",  # 动作：鼓掌/竖大拇指
            correction_level="Hard",  # 纠错：高标准
            effect_signal="clap",  # 挑战模式触发鼓掌特效
            system_instruction=(
                "Perfect performance (Content & Pronunciation)! Praise briefly. "
                "Then, elevate the conversation: introduce a more advanced synonym or ask a deeper logic question. "
                "Treat them like a native speaker partner."
            ),
        )

    # -------------------------------------------------------
    # 场景 G
    # 触发: 正常学习状态，有一些小错误
    # -------------------------------------------------------

    # 智能判断重点：如果准确度低，纠正发音；如果流利度低，纠正连读/节奏
    focus_area = "pronunciation" if accuracy < fluency else "fluency"
    focus_type = "GRAMMAR" if has_grammar_error else focus_area.upper()

    return InteractionDecision(
        strategy="Correct",  # 策略：纠错
        ui_effect="mode-focus",  # UI：聚焦/严肃模式
        avatar_action="nod",  # 动作：专业点头
        correction_level="Standard",  # 纠错：标准
        effect_signal="check",  # 纠错模式触发对号特效
        system_instruction=(
            f"User is ready to learn. Focus on correcting the {focus_type} error. "
            "Use the 'Sandwich Method': 1. Positive reinforcement. 2. Clear correction. 3. Ask to repeat. "
            "Example: 'Great start, but distinguish X from Y. Try again?'"
        ),
    )
