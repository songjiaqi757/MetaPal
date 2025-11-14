#!/bin/bash
REQ_FILE="/Users/shaohui/Desktop/HiEcho/requirements.txt"

if [ ! -f "$REQ_FILE" ]; then
    echo "❌ 找不到 $REQ_FILE"
    exit 1
fi

echo "🚀 使用阿里云 PyPI 镜像安装依赖: $REQ_FILE"
echo "---------------------------------------"

# 存放失败包的临时文件
FAILED_PKGS=()

# 按行读取 requirements.txt
while IFS= read -r pkg || [ -n "$pkg" ]; do
    # 跳过空行或注释行
    if [[ -z "$pkg" || "$pkg" =~ ^# ]]; then
        continue
    fi

    echo "📦 正在安装: $pkg"
    pip install "$pkg" -i https://mirrors.aliyun.com/pypi/simple/ --no-cache-dir
    if [ $? -ne 0 ]; then
        echo "❌ 安装失败: $pkg"
        FAILED_PKGS+=("$pkg")
    else
        echo "✅ 安装成功: $pkg"
    fi
    echo "---------------------------------------"
done < "$REQ_FILE"

# 结果报告
if [ ${#FAILED_PKGS[@]} -gt 0 ]; then
    echo "⚠ 以下依赖安装失败，请手动处理:"
    for pkg in "${FAILED_PKGS[@]}"; do
        echo "   - $pkg"
    done
    exit 1
else
    echo "🎉 全部依赖安装成功！"
fi
