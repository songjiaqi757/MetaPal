# 数字人集成指南

## 概述

本指南说明如何将OpenAvatarChat的数字人功能集成到LiwaPal项目中。

## 架构说明

### 当前实现
- **LiwaPal项目**：使用Django + HTML/CSS/JavaScript
- **OpenAvatarChat项目**：使用FastAPI + Vue.js + WebRTC
- **集成方式**：通过iframe嵌入OpenAvatarChat服务

### 数字人类型
OpenAvatarChat支持两种数字人：
1. **LAM**：3D高斯溅射渲染，端侧渲染，效果逼真
2. **LiteAvatar/MuseTalk**：2D视频渲染，服务端渲染，资源占用较低

## 快速开始

### 1. 启动OpenAvatarChat服务

```bash
cd /Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat

# 使用一键脚本启动（推荐）
./run_mac.sh

# 或手动启动
source .venv/bin/activate
uv run src/demo.py --config config/chat_with_lam.yaml
```

### 2. 访问数字人页面

在浏览器中访问：
```
http://your-domain/chat/digital_human/
```

### 3. 开始对话

1. 等待数字人加载完成
2. 点击"开始对话"按钮
3. 允许浏览器访问麦克风和摄像头
4. 开始与数字人对话

## 配置说明

### 修改OpenAvatarChat服务地址

编辑`digital_human.html`中的`OPENAVATARCHAT_URL`变量：

```javascript
const OPENAVATARCHAT_URL = 'http://localhost:8282/gradio';
```

### 切换数字人类型

OpenAvatarChat支持多种配置，可以通过修改启动参数切换：

```bash
# LAM 3D数字人（推荐）
uv run src/demo.py --config config/chat_with_lam.yaml

# LiteAvatar 2D数字人
uv run src/demo.py --config config/chat_with_openai_compatible_bailian_cosyvoice.yaml

# MuseTalk 2D数字人
uv run src/demo.py --config config/chat_with_openai_compatible_bailian_cosyvoice_musetalk.yaml
```

## 集成到现有页面

### 方式一：直接链接

在现有页面添加链接：

```html
<a href="/chat/digital_human/" class="digital-human-btn">
    🎓 启动数字人对话
</a>
```

### 方式二：模态框嵌入

在现有页面添加模态框：

```html
<!-- 触发按钮 -->
<button onclick="openDigitalHumanModal()">🎓 数字人对话</button>

<!-- 模态框 -->
<div id="digitalHumanModal" class="modal">
    <div class="modal-content">
        <span class="close" onclick="closeDigitalHumanModal()">&times;</span>
        <iframe src="/chat/digital_human/" class="digital-human-iframe"></iframe>
    </div>
</div>

<style>
.modal {
    display: none;
    position: fixed;
    z-index: 1000;
    left: 0;
    top: 0;
    width: 100%;
    height: 100%;
    background-color: rgba(0,0,0,0.8);
}

.modal-content {
    position: relative;
    margin: 5% auto;
    width: 90%;
    max-width: 1200px;
    height: 80vh;
    background-color: #fff;
    border-radius: 10px;
    overflow: hidden;
}

.close {
    position: absolute;
    right: 20px;
    top: 10px;
    font-size: 28px;
    font-weight: bold;
    color: #aaa;
    cursor: pointer;
    z-index: 1001;
}

.close:hover {
    color: #000;
}

.digital-human-iframe {
    width: 100%;
    height: 100%;
    border: none;
}
</style>

<script>
function openDigitalHumanModal() {
    document.getElementById('digitalHumanModal').style.display = 'block';
}

function closeDigitalHumanModal() {
    document.getElementById('digitalHumanModal').style.display = 'none';
}

// 点击模态框外部关闭
window.onclick = function(event) {
    const modal = document.getElementById('digitalHumanModal');
    if (event.target == modal) {
        modal.style.display = 'none';
    }
}
</script>
```

## 性能优化

### 1. 调整并发数量

在`config/chat_with_lam.yaml`中修改`concurrent_limit`：

```yaml
default:
  chat_engine:
    concurrent_limit: 3  # 根据服务器性能调整
```

### 2. 优化视频质量

在OpenAvatarChat配置中调整视频参数：

```yaml
LamClient:
  asset_path: "lam_samples/barbara.zip"
  connection_ttl: 900
```

### 3. 使用CDN加速

如果OpenAvatarChat服务部署在不同域名，确保配置正确的CORS策略。

## 故障排查

### 问题1：数字人服务未启动

**症状**：页面显示"服务未运行"

**解决方案**：
```bash
# 检查服务是否运行
lsof -i :8282

# 如果未运行，启动服务
cd /Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat
./run_mac.sh
```

### 问题2：无法访问麦克风/摄像头

**症状**：浏览器提示权限被拒绝

**解决方案**：
1. 确保使用`https://`或`http://localhost`访问
2. 检查浏览器权限设置
3. 刷新页面重新请求权限

### 问题3：视频卡顿

**症状**：数字人视频不流畅

**解决方案**：
1. 检查网络连接
2. 降低视频分辨率
3. 减少并发数量
4. 关闭其他占用带宽的应用

### 问题4：音频延迟

**症状**：数字人响应慢

**解决方案**：
1. 检查API响应时间
2. 优化网络连接
3. 使用更快的TTS服务

## 安全建议

1. **HTTPS部署**：生产环境必须使用HTTPS
2. **API密钥保护**：不要在前端暴露API密钥
3. **访问控制**：实施适当的用户认证
4. **速率限制**：防止服务被滥用

## 后续扩展

### 1. 自定义数字人形象

参考OpenAvatarChat文档：
- LAM：https://github.com/aigc3d/LAM
- LiteAvatar：https://modelscope.cn/models/HumanAIGC-Engineering/LiteAvatarGallery

### 2. 多语言支持

配置不同的TTS模型支持多语言。

### 3. 对话历史集成

将OpenAvatarChat的对话记录与LiwaPal的对话系统集成。

## 技术支持

- OpenAvatarChat文档：`/Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat/README.md`
- OpenAvatarChat FAQ：`/Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat/docs/FAQ.md`
- Mac运行指南：`/Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat/MAC_SETUP_GUIDE.md`

## 许可证

请确保遵守OpenAvatarChat和LiwaPal项目的许可证要求。
