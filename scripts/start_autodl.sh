#!/usr/bin/env bash
# ============================================================
# MetaPal 在 AutoDL 上的一键启动脚本
#
# 用法：
#   bash scripts/start_autodl.sh                  # 启动（默认 6006 端口）
#   INSTALL_DEPS=1 bash scripts/start_autodl.sh   # 首次部署时顺便安装依赖
#   PORT=6006 bash scripts/start_autodl.sh        # 指定端口
#   METAPAL_HOST=127.0.0.1 bash scripts/start_autodl.sh  # 仅本机监听（Caddy 反向代理）
#   DJANGO_DEBUG=0 bash scripts/start_autodl.sh   # 关闭 DEBUG
#
# 说明：
#   - AutoDL 的「自定义服务」只转发 6006 端口，因此默认监听 0.0.0.0:6006。
#   - 公网访问由 AutoDL 反向代理提供 HTTPS，不需要 cert.pem / key.pem。
#   - settings.py 会自动读取 AutoDLService6006URL，写入 ALLOWED_HOSTS 和
#     CSRF_TRUSTED_ORIGINS，实例重建后无需手改配置。
# ============================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# 可选：从项目根目录的 .env 读取部署变量（参考 .env.example）
if [[ -f "$ROOT_DIR/.env" ]]; then
    set -a
    # shellcheck disable=SC1091
    source "$ROOT_DIR/.env"
    set +a
fi

PORT="${PORT:-${AUTODL_PORT:-6006}}"
# Caddy/Nginx 与 Django 同机时设为 127.0.0.1，避免绕过代理直接访问；
# AutoDL 需要保持 0.0.0.0，才能被平台转发。
BIND_HOST="${METAPAL_HOST:-0.0.0.0}"

# 解释器优先级：PYTHON_BIN 环境变量 > MetaPal conda 环境 > 当前 PATH 中的 python
if [[ -z "${PYTHON_BIN:-}" ]]; then
    if [[ -x "/root/miniconda3/envs/MetaPal/bin/python" ]] && \
       /root/miniconda3/envs/MetaPal/bin/python -c "import django" >/dev/null 2>&1; then
        PYTHON_BIN="/root/miniconda3/envs/MetaPal/bin/python"
    else
        PYTHON_BIN="python"
    fi
fi

LOG_DIR="$ROOT_DIR/logs"
LOG_FILE="$LOG_DIR/autodl-${PORT}.log"
PID_FILE="$LOG_DIR/autodl-${PORT}.pid"

mkdir -p "$LOG_DIR" "$ROOT_DIR/media/audio" "$ROOT_DIR/media/emotion_state"

echo "==> 项目目录：$ROOT_DIR"
PY_VERSION="$("$PYTHON_BIN" -V 2>&1)"
echo "==> Python：$PYTHON_BIN ($PY_VERSION)"

if [[ "${INSTALL_DEPS:-0}" == "1" ]]; then
    echo "==> 安装 Python 依赖（requirements.txt）"
    "$PYTHON_BIN" -m pip install -r requirements.txt
fi

if [[ ! -f emotion-recognition/mediapipe/face_landmarker.task ]]; then
    echo "==> 下载 MediaPipe 人脸关键点模型"
    bash scripts/setup_emotion_module.sh
fi

echo "==> 数据库迁移"
"$PYTHON_BIN" manage.py migrate --noinput

# DEBUG=1 时 runserver 会直接托管静态/媒体文件，无需 collectstatic；
# DEBUG=0 时需要先收集静态文件，并由 nginx/whitenoise 托管。
if [[ "${DJANGO_DEBUG:-1}" == "0" ]]; then
    echo "==> 收集静态文件"
    "$PYTHON_BIN" manage.py collectstatic --noinput
fi

# 结束由本脚本启动的旧进程
if [[ -f "$PID_FILE" ]]; then
    OLD_PID="$(cat "$PID_FILE")"
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "==> 停止旧进程：PID $OLD_PID"
        kill "$OLD_PID" 2>/dev/null || true
        sleep 1
    fi
    rm -f "$PID_FILE"
fi

echo "==> 启动 Django：${BIND_HOST}:${PORT}"
nohup "$PYTHON_BIN" manage.py runserver "${BIND_HOST}:${PORT}" --noreload \
    > "$LOG_FILE" 2>&1 &
NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

sleep 2
if ! kill -0 "$NEW_PID" 2>/dev/null; then
    echo "❌ 启动失败，最近日志："
    tail -n 50 "$LOG_FILE" || true
    exit 1
fi

echo "✅ MetaPal 已启动（PID $NEW_PID）"
echo "   日志文件：$LOG_FILE"
if [[ -n "${AutoDLService6006URL:-}" ]]; then
    echo "   AutoDL 访问地址：${AutoDLService6006URL}"
elif [[ -n "${AutoDLServiceURL:-}" ]]; then
    echo "   AutoDL 访问地址：${AutoDLServiceURL}"
else
    echo "   本机访问地址：http://127.0.0.1:${PORT}/chat/"
fi
echo "   提示：浏览器录音需要 HTTPS，请使用 AutoDL 的自定义服务地址访问。"
