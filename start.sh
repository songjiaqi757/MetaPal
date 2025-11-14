#!/bin/bash

# HiEcho 项目启动脚本

echo "🚀 启动 HiEcho 项目..."

# 进入项目目录
cd ~/Desktop/HiEcho

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在，正在创建..."
    python3 -m venv venv
    source venv/bin/activate
    echo "📦 安装项目依赖..."
    pip install django gtts pygame mysqlclient
else
    echo "✅ 虚拟环境已存在，正在激活..."
    source venv/bin/activate
fi

# 检查数据库
if [ ! -f "db.sqlite3" ]; then
    echo "🗃️ 初始化数据库..."
    python manage.py makemigrations
    python manage.py migrate
    echo "👤 创建超级用户..."
    python manage.py createsuperuser
fi

echo "✅ 环境准备完成！"
echo "🌐 启动开发服务器..."
python manage.py runserver 0.0.0.0:8000
