#!/usr/bin/env python3
"""
决策引擎中枢图表生成器
生成智能教学系统的可视化流程图
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np
import textwrap

# 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


class DecisionLogicVisualizer:
    """决策引擎可视化器"""

    def __init__(self):
        self.fig, self.ax = plt.subplots(1, 1, figsize=(16, 12))
        self.ax.set_xlim(0, 16)
        self.ax.set_ylim(0, 12)
        self.ax.axis("off")

        # 定义颜色方案
        self.colors = {
            "input": "#e1f5fe",  # 浅蓝色
            "service": "#e8f5e8",  # 浅绿色
            "core": "#fff3e0",  # 浅橙色
            "output": "#f3e5f5",  # 浅紫色
            "border_input": "#01579b",
            "border_service": "#1b5e20",
            "border_core": "#e65100",
            "border_output": "#4a148c",
            "text": "#2c3e50",
        }

    def draw_rounded_box(
        self, x, y, width, height, text, color, border_color, fontsize=10
    ):
        """绘制圆角矩形框"""
        # 背景框
        box = FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.05",
            facecolor=color,
            edgecolor=border_color,
            linewidth=2,
        )
        self.ax.add_patch(box)

        # 文字
        wrapped_text = textwrap.fill(text, width=20)
        self.ax.text(
            x + width / 2,
            y + height / 2,
            wrapped_text,
            ha="center",
            va="center",
            fontsize=fontsize,
            color=self.colors["text"],
            fontweight="bold",
        )

    def draw_connection(self, start_pos, end_pos, label="", color="gray", style="->"):
        """绘制连接线"""
        con = ConnectionPatch(
            start_pos,
            end_pos,
            "data",
            "data",
            arrowstyle=style,
            shrinkA=5,
            shrinkB=5,
            mutation_scale=15,
            fc=color,
            color=color,
            linewidth=2,
            alpha=0.7,
        )
        self.ax.add_patch(con)

        # 添加标签
        if label:
            mid_x = (start_pos[0] + end_pos[0]) / 2
            mid_y = (start_pos[1] + end_pos[1]) / 2
            self.ax.text(
                mid_x,
                mid_y,
                label,
                ha="center",
                va="center",
                fontsize=8,
                bbox=dict(
                    boxstyle="round,pad=0.3",
                    facecolor="white",
                    edgecolor="gray",
                    alpha=0.8,
                ),
            )

    def draw_title(self):
        """绘制标题"""
        self.ax.text(
            8,
            11.5,
            "智能教学系统 - 决策引擎中枢图表",
            ha="center",
            va="center",
            fontsize=16,
            fontweight="bold",
            color=self.colors["text"],
        )

    def draw_input_layer(self):
        """绘制输入层"""
        # 标题
        self.ax.text(2, 10.5, "上游输入源", ha="center", fontsize=12, fontweight="bold")

        # 输入节点
        inputs = [
            (1.5, 9.5, 3, 0.8, "语音输入\n用户说话", "input", "border_input"),
            (1.5, 8.5, 3, 0.8, "视频输入\n面部表情", "input", "border_input"),
            (1.5, 7.5, 3, 0.8, "文本内容\n回答内容", "input", "border_input"),
        ]

        for x, y, w, h, text, color_key, border_key in inputs:
            self.draw_rounded_box(
                x, y, w, h, text, self.colors[color_key], self.colors[border_key]
            )

    def draw_service_layer(self):
        """绘制服务层"""
        # 标题
        self.ax.text(
            6, 10.5, "数据处理服务", ha="center", fontsize=12, fontweight="bold"
        )

        # 服务节点
        services = [
            (5, 9, 2.5, 1, "ise_service\n语音评测", "service", "border_service"),
            (5, 7.5, 2.5, 1, "emotion_service\n情感识别", "service", "border_service"),
            (5, 6, 2.5, 1, "content_eval\n内容评估", "service", "border_service"),
        ]

        for x, y, w, h, text, color_key, border_key in services:
            self.draw_rounded_box(
                x, y, w, h, text, self.colors[color_key], self.colors[border_key]
            )

    def draw_core_layer(self):
        """绘制决策中枢"""
        # 标题
        self.ax.text(10, 10.5, "决策中枢", ha="center", fontsize=12, fontweight="bold")

        # 核心节点
        self.draw_rounded_box(
            8.5,
            7.5,
            3,
            2,
            "decision_logic\n智能决策引擎\ndecide_teaching_strategy()",
            self.colors["core"],
            self.colors["border_core"],
            fontsize=11,
        )

    def draw_output_layer(self):
        """绘制输出层"""
        # 标题
        self.ax.text(
            14, 10.5, "下游输出目标", ha="center", fontsize=12, fontweight="bold"
        )

        # 输出节点
        outputs = [
            (12.5, 9, 3, 0.8, "llm_service\nLLM个性化回复", "output", "border_output"),
            (
                12.5,
                8,
                3,
                0.8,
                "interaction_service\n前端特效触发",
                "output",
                "border_output",
            ),
            (12.5, 7, 3, 0.8, "前端UI\n界面氛围控制", "output", "border_output"),
            (12.5, 6, 3, 0.8, "数字人系统\nLive2D动作", "output", "border_output"),
            (12.5, 5, 3, 0.8, "纠错系统\n纠错策略控制", "output", "border_output"),
        ]

        for x, y, w, h, text, color_key, border_key in outputs:
            self.draw_rounded_box(
                x, y, w, h, text, self.colors[color_key], self.colors[border_key]
            )

    def draw_connections(self):
        """绘制连接线"""
        # 输入到服务
        self.draw_connection((4.5, 9.1), (5, 9.5), "语音数据")
        self.draw_connection((4.5, 8.1), (5, 8), "视频数据")
        self.draw_connection((4.5, 7.1), (5, 6.5), "文本数据")

        # 服务到决策中枢
        self.draw_connection((7.5, 9.5), (8.5, 8.5), "发音评分")
        self.draw_connection((7.5, 8), (8.5, 8), "情感标签")
        self.draw_connection((7.5, 6.5), (8.5, 7.5), "内容评估")

        # 决策中枢到输出
        self.draw_connection((11.5, 8.5), (12.5, 9.4), "system_instruction")
        self.draw_connection((11.5, 8), (12.5, 8.4), "effect_signal")
        self.draw_connection((11.5, 7.5), (12.5, 7.4), "ui_effect")
        self.draw_connection((11.5, 7), (12.5, 6.4), "avatar_action")
        self.draw_connection((11.5, 6.5), (12.5, 5.4), "correction_level")

    def draw_legend(self):
        """绘制图例"""
        # 图例位置
        legend_x = 1
        legend_y = 2

        # 图例标题
        self.ax.text(
            legend_x, legend_y + 1.5, "图例说明", fontsize=12, fontweight="bold"
        )

        # 图例项
        legends = [
            (
                legend_x,
                legend_y + 1,
                "输入源",
                self.colors["input"],
                self.colors["border_input"],
            ),
            (
                legend_x,
                legend_y + 0.7,
                "处理服务",
                self.colors["service"],
                self.colors["border_service"],
            ),
            (
                legend_x,
                legend_y + 0.4,
                "决策中枢",
                self.colors["core"],
                self.colors["border_core"],
            ),
            (
                legend_x,
                legend_y + 0.1,
                "输出目标",
                self.colors["output"],
                self.colors["border_output"],
            ),
        ]

        for x, y, text, color, border in legends:
            # 小色块
            box = FancyBboxPatch(
                (x - 0.3, y - 0.1),
                0.2,
                0.2,
                boxstyle="round,pad=0.02",
                facecolor=color,
                edgecolor=border,
                linewidth=1,
            )
            self.ax.add_patch(box)
            # 文字
            self.ax.text(x + 0.1, y, text, fontsize=9, va="center")

    def draw_strategy_table(self):
        """绘制策略对照表"""
        table_x = 8
        table_y = 2

        # 表格标题
        self.ax.text(
            table_x, table_y + 1.8, "决策策略对照表", fontsize=12, fontweight="bold"
        )

        # 表头
        headers = ["策略", "触发条件", "数字人动作", "UI效果", "特效", "纠错"]
        col_widths = [1.2, 2.5, 1.5, 1.5, 1, 1]

        x_pos = table_x - sum(col_widths) / 2
        for i, header in enumerate(headers):
            self.ax.text(
                x_pos + col_widths[i] / 2,
                table_y + 1.5,
                header,
                ha="center",
                fontsize=9,
                fontweight="bold",
            )
            x_pos += col_widths[i]

        # 策略数据
        strategies = [
            ["Comfort", "负面情绪", "concern", "治愈蓝光", "none", "None"],
            ["Encourage", "悲伤/低分", "warm_smile", "暖光", "clap", "None"],
            ["Guide", "困惑/不完整", "lean_forward", "提示卡", "check", "Soft"],
            ["Redirect", "跑题", "lean_forward", "提示卡", "none", "None"],
            ["Refine", "发音好语法错", "nod", "聚焦", "check", "Standard"],
            ["Challenge", "完美表现", "applause", "庆祝", "clap", "Hard"],
            ["Correct", "正常学习", "nod", "聚焦", "check", "Standard"],
        ]

        for row_idx, strategy in enumerate(strategies):
            y_pos = table_y + 1.2 - (row_idx + 1) * 0.25
            x_pos = table_x - sum(col_widths) / 2

            for col_idx, cell in enumerate(strategy):
                self.ax.text(
                    x_pos + col_widths[col_idx] / 2,
                    y_pos,
                    cell,
                    ha="center",
                    fontsize=8,
                    va="center",
                )
                x_pos += col_widths[col_idx]

    def generate_diagram(self):
        """生成完整图表"""
        self.draw_title()
        self.draw_input_layer()
        self.draw_service_layer()
        self.draw_core_layer()
        self.draw_output_layer()
        self.draw_connections()
        self.draw_legend()
        self.draw_strategy_table()

        # 保存图像
        plt.tight_layout()
        plt.savefig(
            "/Users/shaohui/Desktop/学习科研/LiwaPal/decision_logic_diagram.png",
            dpi=300,
            bbox_inches="tight",
        )
        print("✅ 决策引擎中枢图表已生成: decision_logic_diagram.png")

        # 显示图像
        plt.show()


def main():
    """主函数"""
    visualizer = DecisionLogicVisualizer()
    visualizer.generate_diagram()


if __name__ == "__main__":
    main()
