#!/usr/bin/env bash
set -e

# ========= 配置部分（你可改成自己的默认值） =========
DEFAULT_NAME="冰的赏味期限"
DEFAULT_EMAIL="71285903006@stu.ecnu.edu.cn"
DEFAULT_BRANCH="main"   # 如果你的远程主分支是 master，这里改成 master
CACHE_TIMEOUT=7200       # 凭证缓存时间，单位秒，默认2小时
# =================================================

echo "=== Gitee 一键推送 (HTTPS + Token) ==="

# 检查是否在 Git 仓库内
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "❌ 当前目录不是 Git 仓库，请进入你的项目目录再运行。"
    exit 1
fi

# 设置提交作者信息
echo "请输入 Git 提交作者名称 [默认: $DEFAULT_NAME]:"
read -r AUTHOR_NAME
AUTHOR_NAME=${AUTHOR_NAME:-$DEFAULT_NAME}

echo "请输入 Git 提交作者邮箱 [默认: $DEFAULT_EMAIL]:"
read -r AUTHOR_EMAIL
AUTHOR_EMAIL=${AUTHOR_EMAIL:-$DEFAULT_EMAIL}

git config --global user.name "$AUTHOR_NAME"
git config --global user.email "$AUTHOR_EMAIL"

# 设置临时凭证缓存
git config --global credential.helper "cache --timeout=$CACHE_TIMEOUT"

# 获取 Gitee 用户名 & Token
echo "请输入你的 Gitee 用户名（例如 shaohui520）:"
read -r GITEE_USER

echo "请输入你的 Gitee 私人令牌（输入不可见，需已生成并勾选 repo 权限）:"
read -rs GITEE_TOKEN
echo ""

# 记录凭证（提前缓存，不用等 push 再输入）
REMOTE_URL=$(git remote get-url origin)
cat <<EOF | git credential approve
url=${REMOTE_URL}
username=${GITEE_USER}
password=${GITEE_TOKEN}
EOF

# 添加所有改动并提交
echo "请输入本次提交说明:"
read -r COMMIT_MSG
[ -z "$COMMIT_MSG" ] && COMMIT_MSG="更新代码"

git add .
git commit -m "$COMMIT_MSG" || echo "ℹ️ 没有改动可提交"

# 推送
echo "正在推送到远程仓库: $REMOTE_URL"
git push origin "$DEFAULT_BRANCH"

echo "✅ 推送完成！凭证缓存 ${CACHE_TIMEOUT} 秒，汇报结束后自动失效。"
