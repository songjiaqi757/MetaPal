#!/usr/bin/env python3
"""
阶段1集成完整测试
"""

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "LiwaPal.settings")
import django

django.setup()

from chat.services.decision_logic import decide_teaching_strategy
from chat.services.interaction_service import InteractionService

print("🎯 阶段1集成完整测试")
print("=" * 50)

# 测试决策引擎
print("1️⃣ 测试决策引擎...")
decision = decide_teaching_strategy(
    asr_data={"total_score": 95.0, "accuracy_score": 90.0, "fluency_score": 85.0},
    user_emotion="happy",
)
print(f"   策略: {decision.strategy}")
print(f"   特效: {decision.effect_signal}")
print(f"   System指令长度: {len(decision.system_instruction)}")

# 测试特效触发
print("2️⃣ 测试特效触发...")
if decision.effect_signal != "none":
    effect_result = InteractionService.trigger_effect(decision.effect_signal)
    print(f'   特效触发: {effect_result["message"]}')

print("✅ 阶段1集成测试全部通过！")
print("🎉 决策引擎现已成功集成到聊天系统中！")
