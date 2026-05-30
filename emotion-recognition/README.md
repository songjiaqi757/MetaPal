# Emotion Recognition 情感识别模块

本目录用于识别实时视频通话中用户的面部情感状态，是 MetaPal “感知层 -> 理解层 -> 决策层”链路中的视觉情感输入模块。

注意：情绪识别结果默认不展示在前端界面。前端只负责静默抓帧，后端负责识别并把结果写入统一状态出口，供其他模块读取。

## 当前链路

```text
浏览器摄像头画面
  -> 前端每 2 秒抓取一帧 JPEG
  -> POST /chat/api/emotion/analyze/
  -> 后端调用 ViT 表情识别模型
  -> 生成标准化 emotion_state
  -> 写入 chat/services/emotion_state.py 管理的统一状态
  -> 决策层、LLM 层、表达层等模块按需读取
```

## 目录说明

```text
emotion-recognition/
├── emotion_service.py      # 独立测试用情感识别服务
├── test_image.py           # 单张图片测试脚本
├── test_video.py           # 视频文件测试脚本
├── image.png               # 测试图片
└── model/                  # 本地 ViT 模型文件，不提交到 Git
```

Django 项目实际调用的服务在：

```text
chat/services/emotion_service.py
```

统一情绪状态出口在：

```text
chat/services/emotion_state.py
```

该状态服务会同时维护内存中的最新结果，并把最近一次结果写入：

```text
media/emotion_state/latest.json
```

`media/emotion_state/` 已加入 `.gitignore`，不会被提交。

## 模型文件

模型目录必须放在：

```text
E:\MetaPal\emotion-recognition\model
```

至少包含：

```text
config.json
model.safetensors
preprocessor_config.json
```

`model.safetensors` 体积较大，不要提交到 Gitee。团队成员首次运行时，需要单独获得 `model/` 目录并放到上述位置。

## 标准输出格式

每次识别完成后，后端会生成一份标准化情绪状态，例如：

```json
{
  "timestamp": "2026-05-30T12:00:00+08:00",
  "user_id": 1,
  "conversation_id": 12,
  "source": "video_frame",
  "emotion": "happy",
  "confidence": 0.39,
  "engagement": 0.45,
  "has_face": true,
  "valence": 0.8,
  "arousal": 0.6,
  "dominance": 0.6,
  "raw": {
    "emotion": "happy",
    "confidence": 0.39,
    "engagement": 0.45,
    "has_face": true,
    "face_box": {
      "x": 84,
      "y": 36,
      "width": 287,
      "height": 287
    },
    "valence": 0.8,
    "arousal": 0.6,
    "dominance": 0.6
  }
}
```

字段含义：

- `emotion`：情绪类别，例如 `happy`、`neutral`、`sad`、`angry`、`surprise`。
- `confidence`：模型置信度。
- `engagement`：参与度估计，供教学策略使用。
- `has_face`：是否检测到有效人脸。
- `valence`：情绪效价，正值偏积极，负值偏消极。
- `arousal`：唤醒度，数值越高表示情绪越强烈。
- `dominance`：掌控感，数值越高表示状态越主动。
- `raw`：模型原始输出，保留人脸框等调试信息。

## 其他模块如何读取

Python 模块内读取：

```python
from chat.services.emotion_state import get_latest_emotion_state

state = get_latest_emotion_state(
    user_id=request.user.id,
    conversation_id=current_conversation.id,
)
```

如果不传 `conversation_id`，会优先返回该用户最近一次情绪状态；如果连 `user_id` 也不传，则返回全局最近一次状态。

HTTP 接口读取：

```text
GET /chat/api/emotion/latest/
GET /chat/api/emotion/latest/?conversation_id=12
```

返回示例：

```json
{
  "success": true,
  "emotion_state": {
    "emotion": "neutral",
    "confidence": 0.72,
    "engagement": 0.45
  },
  "snapshot_path": "E:\\MetaPal\\media\\emotion_state\\latest.json"
}
```

文件快照读取：

```text
E:\MetaPal\media\emotion_state\latest.json
```

这个文件适合调试或给非 Python 模块读取。正式模块间协作优先使用 `get_latest_emotion_state()`。

## 实时视频调用位置

前端静默抓帧逻辑在：

```text
templates/chat/chat_js.html
```

核心函数：

```text
startEmotionCapture()
captureAndSendFrame()
```

默认每 2 秒抓取一次用户视频帧：

```javascript
this.startEmotionCapture(2);
```

如果希望更实时，可以改为 1 秒；如果电脑性能不足，可以改为 3 到 5 秒。

后端接口在：

```text
chat/views.py
```

接口路径：

```text
POST /chat/api/emotion/analyze/
```

URL 注册在：

```text
chat/urls.py
```

## 启动并测试

PowerShell：

```powershell
cd E:\MetaPal
conda activate LiwaPal
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python manage.py runserver
```

浏览器打开：

```text
http://127.0.0.1:8000/chat/
```

点击“视频通话”，允许摄像头权限。情绪结果不会显示在页面上，但会写入统一状态出口。

可以通过接口查看最新结果：

```text
http://127.0.0.1:8000/chat/api/emotion/latest/
```

也可以查看文件快照：

```text
E:\MetaPal\media\emotion_state\latest.json
```

## 单张图片测试

可以用当前目录下的 `image.png` 测试模型效果：

```powershell
cd E:\MetaPal
conda activate LiwaPal
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE','MetaPal.settings'); import django; django.setup(); from chat.services.emotion_service import get_emotion_service; import cv2; service=get_emotion_service(); frame=cv2.imread('emotion-recognition/image.png'); print(service.analyze_emotion(frame))"
```

如果输出包含 `emotion`、`confidence`、`has_face`，说明模型加载和推理正常。

## 常见问题

### 1. 找不到模型

报错类似：

```text
Emotion model not found
```

请确认模型文件位于：

```text
E:\MetaPal\emotion-recognition\model
```

### 2. OpenMP DLL 冲突

Windows 上同时加载 `torch` 和 `opencv` 时，可能出现：

```text
OMP: Error #15: Initializing libiomp5md.dll
```

本地运行前设置：

```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
```

这个变量不是前端显示开关。它只用于避免 Windows 本地调试时的 OpenMP 冲突。不要为了隐藏前端标签把它设为 `FALSE`。

### 3. 最新状态一直是 null

说明后端还没有收到并成功处理视频帧。检查：

- 是否已经点击“视频通话”。
- 浏览器是否允许摄像头权限。
- 页面是否使用 `http://127.0.0.1:8000/chat/` 或 HTTPS。
- 后端控制台是否有模型加载或推理报错。

### 4. `has_face` 为 false

说明当前帧没有检测到有效人脸。常见原因：

- 人脸太远、太暗或角度太偏。
- 摄像头被其他软件占用。
- 当前帧只拍到背景或遮挡严重。

### 5. 识别结果跳动

后端已经做了平滑窗口处理，但表情模型仍会受光照、角度、遮挡影响。教学决策不要只看单帧结果，建议结合最近 5 到 10 秒趋势。

## Git 注意事项

以下目录已经忽略，不要提交：

```text
emotion-recognition/model/
media/emotion_state/
```

提交代码时只提交服务代码、接口和 README，不要提交模型权重或运行时情绪状态快照。
