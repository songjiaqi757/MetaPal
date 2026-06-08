# MetaPal 启动说明

## 1. 单独测试 emotion_assets

模块位置：

```text
E:\codes\MetaPal\MetaPal\emotion_assets
```

核心配置：

```text
E:\codes\MetaPal\MetaPal\emotion_assets\src\expression\expression_mapping.json
```

启动测试服务：

```powershell
cd E:\codes\MetaPal\MetaPal\emotion_assets
python -m http.server 8765 --bind 127.0.0.1
```

浏览器打开：

```text
http://127.0.0.1:8765/test/index.html
```

用途：

```text
测试 strategy_map / state_map 映射是否正确
测试视频素材是否能加载
测试 audio_duration 循环与截断
测试表情切换是否丝滑
```

停止服务：

```text
Ctrl + C
```

## 2. 启动完整 MetaPal 项目

进入主项目：

```powershell
cd E:\codes\MetaPal\MetaPal
```

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

如果只缺基础运行依赖，可先安装：

```powershell
python -m pip install Django==5.2.7 django-cors-headers==4.9.0 django-extensions==4.1 edge-tts==7.2.3 mutagen==1.47.0 gTTS==2.5.4
```

检查项目：

```powershell
python manage.py check
```

启动服务：

```powershell
python manage.py runserver 127.0.0.1:8000
```

浏览器打开：

```text
http://127.0.0.1:8000/chat/
```

测试预制数字人：

```text
进入聊天页
点击视频通话或语音通话
选择“预制数字人”
说话或发送消息
观察 strategy + audio_duration 是否驱动对应表情视频
```

## 3. 配置素材映射

视频素材目录：

```text
E:\codes\MetaPal\MetaPal\emotion_assets\data\emotions
```

映射配置文件：

```text
E:\codes\MetaPal\MetaPal\emotion_assets\src\expression\expression_mapping.json
```

只需要维护：

```text
strategy_map  说话策略 -> 视频素材
state_map     非说话状态 -> 视频素材
playback      播放参数、回落状态、切换参数
```

注意：

```text
mapping 里的视频文件名必须和 data/emotions 中的文件名完全一致
不要把视频文件名硬编码到主项目代码中
```
