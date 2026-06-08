# Emotion Recognition 情感识别模块

本目录用于识别实时视频通话中用户的面部情感状态，是 MetaPal “感知层 -> 理解层 -> 决策层”链路中的视觉情感输入模块。

注意：情绪识别结果默认不展示在前端界面。前端只负责静默抓帧，后端负责识别并把结果写入统一状态出口，供其他模块读取。

## 当前链路

```text
浏览器摄像头画面
  -> 前端每 2 秒抓取一帧 JPEG
  -> POST /chat/api/emotion/analyze/
  -> 后端优先调用 MediaPipe Face Landmarker
  -> 输出 face blendshape scores
  -> 轻量规则分类器生成 emotion + rationale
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
├── mediapipe/              # Face Landmarker .task 文件，不提交到 Git
└── model/                  # ViT 备用模型文件，不提交到 Git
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

当前优先使用 MediaPipe Face Landmarker：

```text
E:\MetaPal\emotion-recognition\mediapipe\face_landmarker.task
```

这个目录里的 `.task` 文件不是 happy/sad 情绪分类器，而是 Google MediaPipe 的人脸关键点与表情动作特征提取器。它会从当前帧中检测人脸，并输出嘴角、眉毛、眼睛、下颌等 blendshape scores，例如：

```json
{
  "mouthSmileLeft": 0.31,
  "mouthSmileRight": 0.24,
  "browDownLeft": 0.12,
  "browDownRight": 0.18,
  "eyeSquintLeft": 0.22,
  "eyeSquintRight": 0.19
}
```

真正把这些分数翻译成 `happy`、`confused`、`sad` 等标签的是：

```text
chat/services/emotion_service.py
```

下载命令：

```powershell
cd E:\MetaPal
New-Item -ItemType Directory -Force -Path emotion-recognition\mediapipe | Out-Null
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task" -OutFile "emotion-recognition\mediapipe\face_landmarker.task"
```

这个 `.task` 文件约 3.8MB，不提交到 Gitee。

如果 MediaPipe 初始化失败，后端会回退到原来的 ViT 模型。ViT 备用模型目录必须放在：

```text
E:\MetaPal\emotion-recognition\model
```

至少包含：

```text
config.json
model.safetensors
preprocessor_config.json
```

`model.safetensors` 体积较大，不要提交到 Gitee。团队成员首次运行时，如果需要 ViT fallback，需要单独获得 `model/` 目录并放到上述位置。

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
    "backend": "mediapipe_blendshape_rules",
    "rationale": "嘴角上扬明显，眉头没有明显下压，判断为积极/愉快状态。",
    "features": {
      "mouthSmile": 0.865,
      "browDown": 0.217,
      "eyeSquint": 0.487,
      "jawOpen": 0.357
    },
    "valence": 0.8,
    "arousal": 0.6,
    "dominance": 0.6
  }
}
```

字段含义：

- `emotion`：情绪类别，例如 `happy`、`neutral`、`confused`、`sad`、`angry`、`surprise`。
- `confidence`：模型置信度。
- `engagement`：参与度估计，供教学策略使用。
- `has_face`：是否检测到有效人脸。
- `valence`：情绪效价，正值偏积极，负值偏消极。
- `arousal`：唤醒度，数值越高表示情绪越强烈。
- `dominance`：掌控感，数值越高表示状态越主动。
- `raw.backend`：当前情感后端，优先为 `mediapipe_blendshape_rules`，失败时为 `vit_expression_classifier`。
- `raw.rationale`：可解释的情感判断理由，供 Emotional Rationale Verifier 使用。
- `raw.features`：从 blendshape scores 汇总出来的关键面部特征。
- `raw.top_blendshapes`：当前帧分数最高的若干 blendshape，适合调试。

## MediaPipe 规则分类器

MediaPipe 不直接输出 `happy/sad`，而是输出嘴角、眉毛、眼睛、下颌等 blendshape 分数。当前后端用一个轻量规则分类器生成情绪。

后端会先把左右两侧的原始分数汇总成更稳定的 `features`：

```text
mouthSmile = average(mouthSmileLeft, mouthSmileRight)
browDown = average(browDownLeft, browDownRight)
eyeSquint = average(eyeSquintLeft, eyeSquintRight)
mouthFrown = average(mouthFrownLeft, mouthFrownRight)
mouthPucker = mouthPucker
browOuterUp = average(browOuterUpLeft, browOuterUpRight)
eyeLookUp = average(eyeLookUpLeft, eyeLookUpRight)
eyeLookDown = average(eyeLookDownLeft, eyeLookDownRight)
```

当前规则大致如下：

```text
清晰微笑:
mouthSmile > 0.28 + browDown < 0.45
  -> happy

轻微/单侧微笑:
mouthSmile > 0.18 + max(mouthSmileLeft, mouthSmileRight) > 0.28
+ browDown < 0.5 + mouthFrown < 0.15 + mouthPress < 0.2
  -> happy

笑眼模式:
mouthSmile > 0.16 + eyeSquint > 0.18 + browDown < 0.42
  -> happy

低嘴角分数的轻微笑:
mouthSmile > 0.02 + eyeSquint > 0.22
+ browDown < 0.12 + mouthFrown < 0.03
+ mouthPress < 0.08 + jawOpen < 0.08
  -> happy

闭嘴/横向微笑:
mouthSmile > 0.005 + mouthStretch > 0.18
+ eyeSquint > 0.22 + browDown < 0.12
+ mouthFrown < 0.03 + mouthPress < 0.08
+ jawOpen < 0.1
  -> happy

下颌张开 + 嘴部下拉 + mouthPucker 低
  -> fear

下颌张开 + mouthPucker 高 + mouthLowerDown 低
  -> surprise

下颌或嘴部张开 + eyeSquint 高 + 嘴部低落/收拢信号
  -> disgust

下颌未张开 + smile 很低 + browInnerUp/eyeSquint 高
  -> confused

下颌未张开 + mouthPucker/eyeSquint/eyeLookUp 组合明显
  -> angry

下颌未张开 + smile 很低 + browInnerUp/frown 或适中 mouthPucker
  -> sad
```

这种方式不追求一次性“猜准所有情绪”，而是优先输出可解释、可调参、适合实时的学习状态信号。后续如果有课堂数据，可以把这些 `features` 作为输入训练 Logistic Regression、RandomForest 或小 MLP。

基于当前 `expression_samples.jsonl` 的一轮回放，规则在 374 条样本上约为 65% 命中率。当前较稳定的是 `happy`、`neutral`、`fear`、`surprise`，仍然明显混淆的是 `sad`、`confused`、`angry`、`disgust`。如果继续追求准确率，建议从手写阈值切换为基于采样数据训练的小分类器。

注意：在实际摄像头里，有些人的微笑不会让 `mouthSmile` 分数很高，尤其是含蓄微笑、闭嘴笑、礼貌笑、摄像头角度偏低或人脸较小时。MediaPipe 有时会把这种笑更多地表达为 `mouthStretch`，而不是 `mouthSmile`。因此当前规则额外支持“低嘴角分数的轻微笑”和“闭嘴/横向微笑”：只要眼部有笑意或嘴部横向拉伸、没有皱眉、没有嘴角下撇或嘴唇紧压，就可以输出低置信度 `happy`，避免把笑脸误判为 `neutral` 或 `sad`。

为避免平滑窗口造成解释和标签不一致，后端还会输出：

```json
{
  "emotion": "happy",
  "current_emotion": "happy",
  "smoothed_emotion": "happy"
}
```

如果当前帧和窗口平滑后的结果不同，`rationale` 会明确说明“当前帧倾向什么，平滑后输出什么”。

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

## 采集八类表情样本

如果当前规则对你的摄像头或表情风格不够准确，可以先采集真实样本，再根据数据调阈值。脚本位置：

```text
emotion-recognition/collect_expression_samples.py
```

支持八类真实标签：

```text
neutral
happy
sad
angry
surprise
fear
disgust
confused
```

运行：

```powershell
cd E:\MetaPal
conda activate LiwaPal
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python emotion-recognition\collect_expression_samples.py --seconds 6 --interval 0.5
```

运行后按提示输入真实表情标签，比如：

```text
happy
```

然后对着镜头保持该表情 6 秒。脚本会每 0.5 秒记录一次后端识别结果。录完一类后继续输入下一类标签，输入 `q` 退出。

如果要同时保存采样图片，使用：

```powershell
python emotion-recognition\collect_expression_samples.py --seconds 6 --interval 0.5 --save-frames
```

输出文件：

```text
E:\MetaPal\emotion-recognition\samples\expression_samples.jsonl
```

每一行是一条 JSON 记录，包含：

```json
{
  "timestamp": "2026-06-01T12:00:00+00:00",
  "true_label": "happy",
  "predicted_emotion": "neutral",
  "current_emotion": "happy",
  "smoothed_emotion": "neutral",
  "confidence": 0.6,
  "has_face": true,
  "backend": "mediapipe_blendshape_rules",
  "rationale": "...",
  "features": {
    "mouthSmile": 0.047,
    "browDown": 0.0,
    "browInnerUp": 0.452,
    "eyeSquint": 0.284
  },
  "top_blendshapes": []
}
```

这些样本是后续调规则最重要的依据。建议每类至少采 10 到 20 条，尤其多采：

- 你的自然微笑
- 中性听讲
- 皱眉困惑
- 疲惫但不难过

采完后可以对比 `true_label` 和 `predicted_emotion`，找出哪类最容易误判，再调 `chat/services/emotion_service.py` 里的 `_classify_blendshapes()`。

## 常见问题

### 1. 找不到 MediaPipe 模型

报错类似：

```text
MediaPipe face_landmarker.task not found
```

请先下载：

```powershell
cd E:\MetaPal
New-Item -ItemType Directory -Force -Path emotion-recognition\mediapipe | Out-Null
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task" -OutFile "emotion-recognition\mediapipe\face_landmarker.task"
```

如果 MediaPipe 模型不存在，但 ViT 备用模型存在，后端会尝试回退到：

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
emotion-recognition/mediapipe/*.task
emotion-recognition/samples/
media/emotion_state/
```

提交代码时只提交服务代码、接口和 README，不要提交模型权重、`.task` 文件、采样数据或运行时情绪状态快照。


注意：绝对路径有兼容问题，邵辉补充了脚本作为权宜之计，可首次运行执行 ./scripts/setup_emotion_module.sh 下载情感识别模型。不过后面请陈婧优化相对路径或者直接上传模型无需下载。