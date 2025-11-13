#!/bin/bash
set -e

REQ_FILE="/workspace/hi-echo/requirements.txt"

# 自动检测当前激活的 conda 虚拟环境
ENV_NAME=$(conda info --envs | awk '/\*/ {print $1}')
if [ -z "$ENV_NAME" ]; then
    echo "❌ 没有激活虚拟环境，请先运行：conda activate <环境名>"
    exit 1
fi
echo "✅ 当前环境：$ENV_NAME"

# 设置国内镜像源（阿里云，你也可以替换成清华）
PIP_CN="--index-url https://mirrors.aliyun.com/pypi/simple"

echo "📦 使用国内镜像安装所有依赖..."
while read pkg; do
    pkg_clean=$(echo "$pkg" | tr -d '\r')
    # 跳过空行
    if [ -z "$pkg_clean" ]; then
        continue
    fi
    echo ">>> 安装: $pkg_clean"
    pip install $PIP_CN "$pkg_clean" || true
done < "$REQ_FILE"

echo "✅ 所有依赖安装完成！"
