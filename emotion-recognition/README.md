# Emotion Recognition Module

本目录是 MetaPal 实时视频通话中的视觉情绪/学习状态输入模块。它负责从用户摄像头画面中提取面部状态，并把最新结果写入统一输出位置，供决策层、LLM 层、表达层等模块读取。

## What It Provides

当前模块提供三类能力：

```text
1. 实时视频帧情绪识别
2. 统一 JSON 状态输出
3. 面向教学反馈的学习状态字段约定
```

前端视频通话会定时抓取用户摄像头画面并发送给后端；后端完成识别后，会更新统一状态。

## Runtime Flow

```text
browser camera frame
  -> POST /chat/api/emotion/analyze/
  -> chat/services/emotion_service.py
  -> MediaPipe blendshape rules
  -> chat/services/emotion_state.py
  -> media/emotion_state/latest.json
```

相关文件：

```text
chat/services/emotion_service.py       # 实时情绪识别服务
chat/services/emotion_state.py         # 统一情绪状态读写
chat/views.py                          # analyze/latest API
chat/urls.py                           # API 路由
templates/chat/chat_js.html            # 视频通话抓帧上传
```

## Required Model File

MediaPipe 的 `.task` 模型文件不会提交到 Git。其他开发者首次运行前，需要手动下载：

```powershell
cd E:\MetaPal
New-Item -ItemType Directory -Force -Path emotion-recognition\mediapipe | Out-Null
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task" -OutFile "emotion-recognition\mediapipe\face_landmarker.task"
```

下载完成后文件应位于：

```text
E:\MetaPal\emotion-recognition\mediapipe\face_landmarker.task
```

该文件约 3.8MB，仅用于本地运行，不要提交到 Git。

## Output Location

统一输出路径保持不变：

```text
E:\MetaPal\media\emotion_state\latest.json
```

该文件是运行时输出，已加入 `.gitignore`，不要提交到 Git。

其他模块建议优先通过后端接口或服务函数读取，而不是直接依赖前端页面显示。

## How To Read

### Option 1: HTTP API

```http
GET /chat/api/emotion/latest/
```

返回结构：

```json
{
  "success": true,
  "emotion_state": {
    "timestamp": "2026-06-05T07:05:41.285970+00:00",
    "user_id": 1,
    "conversation_id": 710,
    "source": "video_frame",
    "emotion": "neutral",
    "confidence": 0.61,
    "engagement": 0.45,
    "has_face": true,
    "valence": 0.0,
    "arousal": 0.2,
    "dominance": 0.5,
    "raw": {}
  },
  "snapshot_path": "E:\\MetaPal\\media\\emotion_state\\latest.json"
}
```

### Option 2: Python Service

```python
from chat.services.emotion_state import get_latest_emotion_state

state = get_latest_emotion_state(user_id=request.user.id, conversation_id=conversation_id)
```

## Current Fields

当前稳定字段：

```text
emotion          基础情绪标签，例如 neutral / happy / sad / confused
confidence       基础情绪置信度
engagement       参与度估计
has_face         是否检测到有效人脸
valence          情绪效价，正值偏积极，负值偏消极
arousal          唤醒度
dominance        主动/掌控感估计
raw              原始识别结果和调试信息
```

`emotion` 是底层视觉情绪信号，不建议直接作为最终教学策略。教学反馈模块应优先使用第二版本学习状态字段。

## Version 2 Fields

第二版本目标是把通用情绪识别转成教学平台更可用的学习状态识别。

计划新增字段：

```json
{
  "learning_state": "confused",
  "learning_confidence": 0.66,
  "rationale": "眉部紧张、嘴角无明显上扬，判断为可能困惑。"
}
```

建议其他模块优先读取：

```text
learning_state
learning_confidence
rationale
```

学习状态约定：

```text
calm          平稳/正常
pleased       愉悦/开心
confused      困惑
aha           顿悟/突然理解
discouraged   低落/受挫
distracted    走神/离开画面，目前仅在未检测到有效人脸时输出
```

情绪模块只负责输出学习状态和判断依据，不负责决定具体教学反馈。鼓励、提示、放慢讲解等策略应由决策模块根据 `learning_state`、`learning_confidence`、上下文和学习内容综合生成。

注意：如果当前代码还没有写出 `learning_state`，说明第二版本字段仍处于接入中。其他模块可以先读取 `emotion/confidence/raw.features`，等第二版本接入后切换到学习状态字段。

## Triggering Recognition

视频通话期间，前端会自动抓帧并调用：

```http
POST /chat/api/emotion/analyze/
```

通常其他模块不需要主动调用该接口，只需要读取最新状态。

如果需要手动确认后端是否有输出，可以在登录状态下访问：

```text
http://127.0.0.1:8000/chat/api/emotion/latest/
```

或者查看本地文件：

```text
E:\MetaPal\media\emotion_state\latest.json
```

## Local Sampling

采样数据用于调阈值，不是模块对外依赖。

采样脚本：

```text
emotion-recognition/collect_expression_samples.py
```

运行：

```powershell
cd E:\MetaPal
conda activate LiwaPal
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python emotion-recognition\collect_expression_samples.py --labels v2 --seconds 6 --interval 0.5
```

采样输出：

```text
E:\MetaPal\emotion-recognition\samples\expression_samples.jsonl
```

该目录不要提交到 Git。

第二版本建议采样标签：

```text
calm
pleased
confused
aha
discouraged
distracted
```

如果需要回到第一版本八类通用情绪采样，可以使用：

```powershell
python emotion-recognition\collect_expression_samples.py --labels v1 --seconds 6 --interval 0.5
```

## Files Not To Commit

以下内容是本地运行/模型/采样数据，不要提交：

```text
emotion-recognition/model/
emotion-recognition/mediapipe/*.task
emotion-recognition/samples/
media/emotion_state/
db.sqlite3
```
