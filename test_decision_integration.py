#!/usr/bin/env python3
"""
测试决策引擎集成
"""

import os
import sys
import django

# 添加项目路径
sys.path.append("/Users/shaohui/Desktop/学习科研/LiwaPal")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "LiwaPal.settings")

# 初始化Django
django.setup()

from chat.services.decision_logic import decide_teaching_strategy
from chat.services.interaction_service import InteractionService


def test_decision_engine():
    """测试决策引擎集成"""
    print("🧠 测试决策引擎集成")
    print("=" * 50)

    # 测试不同场景
    test_cases = [
        {
            "name": "正常学习状态",
            "asr_data": {
                "total_score": 75.0,
                "accuracy_score": 80.0,
                "fluency_score": 70.0,
            },
            "user_emotion": "neutral",
        },
        {
            "name": "完美表现",
            "asr_data": {
                "total_score": 95.0,
                "accuracy_score": 90.0,
                "fluency_score": 85.0,
            },
            "user_emotion": "happy",
        },
        {
            "name": "挫败状态",
            "asr_data": {
                "total_score": 45.0,
                "accuracy_score": 50.0,
                "fluency_score": 40.0,
            },
            "user_emotion": "sad",
        },
        {
            "name": "困惑状态",
            "asr_data": {
                "total_score": 60.0,
                "accuracy_score": 65.0,
                "fluency_score": 55.0,
                "integrity_score": 50.0,
            },
            "user_emotion": "surprise",
        },
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 测试案例 {i}: {test_case['name']}")
        print("-" * 30)

        # 获取决策
        decision = decide_teaching_strategy(
            asr_data=test_case["asr_data"],
            user_emotion=test_case["user_emotion"],
            content_eval=None,
        )

        print(f"🎯 策略: {decision.strategy}")
        print(f"🎨 UI效果: {decision.ui_effect}")
        print(f"🎭 数字人动作: {decision.avatar_action}")
        print(f"✨ 特效信号: {decision.effect_signal}")
        print(f"📏 纠错级别: {decision.correction_level}")

        # 测试特效触发
        if decision.effect_signal != "none":
            try:
                effect_result = InteractionService.trigger_effect(
                    decision.effect_signal
                )
                print(f"🎉 特效触发成功: {effect_result['message']}")
            except Exception as e:
                print(f"❌ 特效触发失败: {e}")
        else:
            print("🚫 无特效触发")

        # 显示部分system_instruction
        system_preview = (
            decision.system_instruction[:100] + "..."
            if len(decision.system_instruction) > 100
            else decision.system_instruction
        )
        print(f"🤖 System指令预览: {system_preview}")

    print("\n✅ 决策引擎集成测试完成！")


if __name__ == "__main__":
    test_decision_engine()
