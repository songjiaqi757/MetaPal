#!/usr/bin/env bash
# ============================================================
# 停止由 scripts/start_autodl.sh 启动的 MetaPal 服务
#
# 用法：
#   bash scripts/stop_autodl.sh
#   PORT=6006 bash scripts/stop_autodl.sh
# ============================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

PORT="${PORT:-${AUTODL_PORT:-6006}}"
PID_FILE="$ROOT_DIR/logs/autodl-${PORT}.pid"
STOPPED=0

if [[ -f "$PID_FILE" ]]; then
    PID="$(cat "$PID_FILE")"
    if kill -0 "$PID" 2>/dev/null; then
        kill "$PID" 2>/dev/null || true
        echo "✅ 已停止进程 PID $PID"
        STOPPED=1
    else
        echo "ℹ️ PID $PID 已不存在"
    fi
    rm -f "$PID_FILE"
else
    echo "ℹ️ 未找到 PID 文件：$PID_FILE"
fi

# 兜底：清理同端口的 runserver 进程
if pkill -f "manage.py runserver 0.0.0.0:${PORT}" 2>/dev/null; then
    echo "✅ 已清理残留的 runserver 进程（端口 ${PORT}）"
    STOPPED=1
fi

if [[ "$STOPPED" == "0" ]]; then
    echo "ℹ️ 没有发现运行中的 MetaPal 服务（端口 ${PORT}）"
fi
