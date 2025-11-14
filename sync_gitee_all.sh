#!/usr/bin/env bash
set -e

# ========= 永久配置 =========
DEFAULT_NAME="冰的赏味期限"
DEFAULT_EMAIL="71285903006@stu.ecnu.edu.cn"
DEFAULT_BRANCH="main"   # 如果主分支是 master，则改为 "master"

# 你的 Gitee 账号名
GITEE_USER="shaohui520"
# 你的永久私人令牌（repo 权限）
GITEE_TOKEN="c0cdbf663261b15f94d07f53a7666517"
# ============================

echo "=== 🚀 Gitee 永久令牌 双向同步 (拉取→合并→推送，自动跳过垃圾文件冲突) ==="

# 1. 确认 Git 仓库
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    echo "❌ 当前目录不是 Git 仓库，请进入你的项目目录再运行！"
    exit 1
fi

# 2. 设置作者信息和永久凭证
git config --global user.name "$DEFAULT_NAME"
git config --global user.email "$DEFAULT_EMAIL"
git config --global credential.helper store

REMOTE_URL=$(git remote get-url origin)
CREDENTIAL_LINE="https://${GITEE_USER}:${GITEE_TOKEN}@gitee.com/$(echo "$REMOTE_URL" | sed -E 's#^https://gitee.com/##')"
grep -qF "$CREDENTIAL_LINE" ~/.git-credentials 2>/dev/null || echo "$CREDENTIAL_LINE" >> ~/.git-credentials

# 3. 自动加 .gitignore 忽略垃圾文件
IGNORE_FILE=".gitignore"
touch "$IGNORE_FILE"
grep -qF "__pycache__/" "$IGNORE_FILE" || echo "__pycache__/" >> "$IGNORE_FILE"
grep -qF "*.pyc" "$IGNORE_FILE"      || echo "*.pyc" >> "$IGNORE_FILE"
grep -qF ".DS_Store" "$IGNORE_FILE"  || echo ".DS_Store" >> "$IGNORE_FILE"
git add "$IGNORE_FILE"
git commit -m "chore: auto-ignore pyc/__pycache__/DS_Store" || true

# 4. 保存未提交改动
if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "📝 保存本地改动到 WIP 提交..."
    git add -A
    git commit -m "WIP: local changes before sync"
fi

# 5. 创建备份分支
BACKUP_BRANCH="${DEFAULT_BRANCH}-backup-$(date +%Y%m%d-%H%M)"
git branch "$BACKUP_BRANCH"
echo "📦 已创建备份分支：$BACKUP_BRANCH"

# 6. 拉取远端最新代码并处理冲突
echo "⬇️ 从 Gitee 拉取最新版本 (自动跳过垃圾文件冲突)..."
set +e
git -c rebase.autoStash=true pull --rebase origin "$DEFAULT_BRANCH"
RET=$?
if [ $RET -ne 0 ]; then
    echo "⚠️ 发生冲突，自动处理垃圾文件..."
    git checkout --theirs $(git diff --name-only --diff-filter=U | grep -E '\.pyc$|__pycache__/|\.DS_Store$') 2>/dev/null || true
    git add $(git diff --name-only --diff-filter=U | grep -E '\.pyc$|__pycache__/|\.DS_Store$') 2>/dev/null || true
    git rebase --continue || true
fi
set -e

echo "✅ 拉取完成，本地已是最新版本。"

# 7. 推送到远端
echo "⬆️ 推送本地改动到 Gitee..."
git push origin "$DEFAULT_BRANCH"
echo "✅ 推送完成，双向同步成功！"

echo "💡 如果需要回退到同步前状态，可执行：git switch $BACKUP_BRANCH"
