#!/usr/bin/env bash
set -e

# ========= 你的永久配置 =========
DEFAULT_NAME="冰的赏味期限"
DEFAULT_EMAIL="71285903006@stu.ecnu.edu.cn"
DEFAULT_BRANCH="main"   # 如果主分支是 master，这里改成 "master"

# 你的 Gitee 账号名
GITEE_USER="shaohui520"
# 你的永久私人令牌（repo 权限）
GITEE_TOKEN="c0cdbf663261b15f94d07f53a7666517"
# =================================

echo "=== Gitee 永久令牌一键推送 (HTTPS - 永久模式) ==="

# 检查是否在 Git 仓库内
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "❌ 当前目录不是 Git 仓库，请进入你的项目目录再运行。"
    exit 1
fi

# 设置提交作者信息
git config --global user.name "$DEFAULT_NAME"
git config --global user.email "$DEFAULT_EMAIL"

# 设置永久凭证保存模式
git config --global credential.helper store

# 获取远程地址
REMOTE_URL=$(git remote get-url origin)

# 将永久凭证写入 ~/.git-credentials
# 格式： https://账号:令牌@gitee.com/用户名/仓库.git
CREDENTIAL_LINE="https://${GITEE_USER}:${GITEE_TOKEN}@gitee.com/$(echo "$REMOTE_URL" | sed -E 's#^https://gitee.com/##')"

# 防止重复写入
grep -qF "$CREDENTIAL_LINE" ~/.git-credentials 2>/dev/null || {
    echo "$CREDENTIAL_LINE" >> ~/.git-credentials
}

# 添加所有改动并提交
echo "请输入本次提交说明:"
read -r COMMIT_MSG
[ -z "$COMMIT_MSG" ] && COMMIT_MSG="更新代码"

git add .
git commit -m "$COMMIT_MSG" || echo "ℹ️ 没有改动可提交"

# 推送到远程
echo "正在推送到远程仓库: $REMOTE_URL"
git push origin "$DEFAULT_BRANCH"

echo "✅ 推送完成！凭证已永久保存到 ~/.git-credentials，不会自动失效。"
echo "⚠️ 注意：~/.git-credentials 是明文文件，有云环境访问权限的人都能看到令牌。"
