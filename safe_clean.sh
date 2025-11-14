#!/usr/bin/env bash
set -e

echo "==== 🧹 一键安全清理开始 ===="

# 查询初始磁盘使用情况
echo "【磁盘使用 前】"
df -h /

# 1. 清理 conda 缓存
if command -v conda >/dev/null 2>&1; then
    echo "清理 Conda 缓存..."
    conda clean -a -y || true
fi

# 2. 清理 pip 缓存
if command -v pip >/dev/null 2>&1; then
    echo "清理 pip 缓存..."
    pip cache purge || true
fi

# 3. 删除常见缓存目录
echo "删除用户缓存目录..."
rm -rf ~/.cache/* ~/.conda/backup ~/.conda/pkgs/urls 2>/dev/null || true

# 4. 删除 /tmp 临时文件
echo "删除 /tmp 临时文件..."
rm -rf /tmp/* 2>/dev/null || true

# 5. 删除 apt 缓存（如果是基于 Debian/Ubuntu）
if command -v apt-get >/dev/null 2>&1; then
    echo "清理 apt 缓存..."
    apt-get clean
    rm -rf /var/cache/apt/archives/* /var/lib/apt/lists/* 2>/dev/null || true
fi

# 6. 删除 Python 编译缓存与 jupyter 检查点
echo "删除 __pycache__ 和 Jupyter 检查点..."
find /workspace -type d -name "__pycache__" -prune -exec rm -rf {} + 2>/dev/null || true
find /workspace -type d -name ".ipynb_checkpoints" -prune -exec rm -rf {} + 2>/dev/null || true

# 7. 清理日志（大于 50M 的）
echo "清理 /var/log 大日志..."
find /var/log -type f -name "*.log" -size +50M -delete 2>/dev/null || true

# 8. 如果有 Node.js 缓存目录
rm -rf ~/.npm/_cacache ~/.yarn-cache 2>/dev/null || true

echo "==== ✅ 清理完成 ===="
echo "【磁盘使用 后】"
df -h /
