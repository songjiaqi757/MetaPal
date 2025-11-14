#!/bin/bash
# ==========================
# CloudStudio Django 项目 - 终极一键公网启动脚本
# ==========================

ENV_NAME="hi-echo-313"
PROJECT_PATH="/workspace/hi-echo"
RUN_PORT=8000

echo "🔹 激活 Conda 环境: $ENV_NAME"
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate $ENV_NAME || { echo "❌ 找不到 Conda 环境: $ENV_NAME"; exit 1; }

echo "🔹 切换到项目目录: $PROJECT_PATH"
cd "$PROJECT_PATH" || { echo "❌ 项目路径不存在"; exit 1; }

echo "🔹 确保端口 $RUN_PORT 为公网映射..."
if command -v cs >/dev/null 2>&1; then
    cs port expose $RUN_PORT
    echo "✅ 端口 $RUN_PORT 已开放公网访问"
else
    echo "⚠️ 未检测到 cs CLI，请手动在 CloudStudio 界面将端口 $RUN_PORT 设置为公网访问"
fi

echo "🔹 启动 Django 服务 (0.0.0.0:$RUN_PORT)"
python manage.py runserver 0.0.0.0:$RUN_PORT
