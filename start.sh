#!/bin/bash
# HiEcho 项目启动脚本

echo "🚀 启动 HiEcho 项目..."

# 1️⃣ 检查 conda 是否可用
if ! command -v conda &> /dev/null; then
    echo "❌ 未检测到 conda，请先安装 Anaconda 或 Miniconda"
    exit 1
fi

# ⭐ 关键：加载 shell hook，否则 activate 无法用
source "$(conda info --base)/etc/profile.d/conda.sh"

# # 2️⃣ 检查当前环境名
# current_env=$(basename "$CONDA_PREFIX" 2>/dev/null)

# if [ "$current_env" != "hiecho" ]; then
#     echo "⚠️ 当前未处于 hiecho 虚拟环境，正在切换..."
#     conda activate hiecho || { echo "❌ 无法切换到 hiecho 环境"; exit 1; }
# else
#     echo "✅ 已在 hiecho 环境中"
# fi

# 3️⃣ 检查数据库是否存在
if [ ! -f "db.sqlite3" ]; then
    echo "🗃️ 初始化数据库..."
    python manage.py makemigrations
    python manage.py migrate
    echo "👤 创建超级用户..."
    python manage.py createsuperuser
fi

echo "✅ 环境准备完成!"
echo "🌐 启动开发服务器..."
python manage.py runserver 0.0.0.0:8000
