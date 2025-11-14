#!/bin/bash

# HiEcho 项目启动脚本

echo "🚀 启动 HiEcho 项目..."


# 检查数据库
if [ ! -f "db.sqlite3" ]; then
    echo "🗃️ 初始化数据库..."
    python manage.py makemigrations
    python manage.py migrate
    echo "👤 创建超级用户..."
    python manage.py createsuperuser
fi

echo "✅ 环境准备完成！1111"
echo "🌐 启动开发服务器..."
python manage.py runserver 0.0.0.0:8000
