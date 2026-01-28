# 交互服务 (Interaction Service)

## 概述

交互服务是一个中转接口，用于接收LLM输出的4种信号，并驱动前端显示相应的交互特效。

## 支持的信号类型

- `flower` (鲜花 💐) - 显示鲜花特效
- `clap` (鼓掌 👏) - 显示鼓掌特效
- `check` (对号 ✅) - 显示对号特效
- `none` (不交互) - 不触发任何特效

## API 接口

### POST /chat/api/trigger_effect/

触发前端交互特效的API接口。

#### 请求参数

```json
{
    "signal": "flower",  // 必需：信号类型
    "count": 10          // 可选：特效数量，默认10
}
```

#### 响应格式

**成功响应（触发特效）：**
```json
{
    "success": true,
    "data": {
        "trigger_effect": true,
        "effect_type": "flower",
        "effect_config": {
            "emoji": "💐",
            "text": "送花",
            "className": "flower-effect",
            "color": "#e91e63"
        },
        "count": 10,
        "message": "触发 送花 特效，共 10 个"
    }
}
```

**成功响应（不触发特效）：**
```json
{
    "success": true,
    "data": {
        "trigger_effect": false,
        "effect_type": "none",
        "message": "不触发任何特效"
    }
}
```

**错误响应：**
```json
{
    "success": false,
    "error": "错误信息"
}
```

## 前端集成

### JavaScript 调用

```javascript
// 调用API触发特效
const result = await window.encouragementManager.triggerEffectFromAPI('flower', 5);
console.log(result);
```

### 自动触发

前端会监听 `digitalHumanSpeaking` 事件，在数字人说话时自动触发特效。

## 测试

在聊天页面底部有特效测试区域，可以手动测试各种信号的效果。

## 文件结构

- `chat/services/interaction_service.py` - 核心服务逻辑
- `chat/views.py` - API视图函数
- `chat/urls.py` - URL路由配置
- `templates/chat/home.html` - 前端测试界面
- `templates/chat/chat_js.html` - 前端特效管理器