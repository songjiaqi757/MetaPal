# MetaPal

**A New Paradigm for Human-Computer Interaction — From Command Response to Emotional Empathy**

> 华东师范大学数智学伴 · 数据学院AI科技赋能华师大智慧教育  
> 面向国际教育场景，未来App上市，重点服务外国人使用

---

## 一、项目定位（一句话）

**MetaPal 是一个面向留学生的跨文化共情口语教育系统，以“情感为操作系统内核”重新定义人机交互。**

对应论文已被 **EDM 2026 Demo Track** 录用，作者为 **Hui Shao（一作）**、**Yan Wang（通讯）** 及团队。

本产品作为 **导师王龑团队合作成果**，将成为实验室长期代言与持续性贡献。

---

## 二、核心思想（范式）

| 传统系统 | MetaPal |
|----------|---------|
| 命令响应（command-response） | 情感共情（emotional empathy） |
| 情感是插件、可选后处理模块 | 情感是操作系统内核，贯穿四层架构 |
| 目标：让用户完成指令 | 目标：让用户感觉被理解 |

> 这不是“加一个情感模块”，而是**重新定义人机交互的底层逻辑**。

---

## 三、系统架构（四层情感引擎）

| 层级 | 职责 | 当前负责人 |
|------|------|------------|
| **感知层**（Perception） | 实时采集视频/音频/文本，WebSocket稳定传输 | 陈婧 |
| **理解层**（Understanding） | 多模态情感识别 → 输出 valence/arousal/dominance | 吴子卓 |
| **决策层**（Decision） | FSM + 跨文化策略（鼓励/简化/挑战） | 宋佳琦 |
| **表达层**（Expression） | 情感TTS + 数字人表情/口型驱动 | 王诗雨 |

> **总体集成与原型维护**：邵辉（Hui Shao）

---

## 四、继承关系（非常重要）

MetaPal **不是从零开始**，而是基于 **邵辉长期维护的无情感版基础原型**：

- ✅ 基础原型 = 传统命令响应 + 完整语音→卡通数字人驱动链路
- ✅ 当前四层情感模块 = 在已有全链路底座上 **改造、继承、优化**
- ✅ 强制性前提：**每人必须先在自己的电脑上跑通“语音 → 数字人”基础流水线**，才允许插入各自的情感贡献

> 没有继承底座 → 没有任何情感模块。

---

## 五、当前状态

| 维度 | 状态 |
|------|------|
| 论文 | ✅ EDM 2026 Demo Track 录用（范式转移） |
| 基础原型 | ✅ 已有（无情感，全链路通畅） |
| 情感感知层 | 🚧 开发中 |
| 情感理解层 | 🚧 开发中 |
| 情感决策层 | 🚧 开发中 |
| 情感表达层 | 🚧 开发中 |
| 首尔会议现场 Demo | 🎯 目标：完整跑通“语音 + 实时情感反馈” |

---

## 六、团队协作宣言

> **致敬团队开发者**：  
> 请务必工作前先 `pull` 一下最新的 main，以免发生 push 冲突。  
> 为避免合并问题，请在 main 之下创建自己的模块优化分支进行 PR。  
> 即 **分支 + PR 工作流程**。  
>   
> 我们携手一路同行。

### 权限说明

#### 对于团队成员（有开发者权限）
```bash
git clone https://gitee.com/shaohui520/MetaPal.git
git checkout -b xxx
git push origin xxx
# 在主仓库创建 PR
```

#### 对于外部贡献者（无开发者权限）
```bash
# Fork 仓库 → 克隆你的 Fork → 创建分支 → 推送到你的 Fork → 从 Fork 向主仓库创建 PR
```

---

## 七、项目结构

```
MetaPal/
├── 📁 venv/                          # Python虚拟环境
├── 📄 manage.py                      # Django项目管理脚本
├── 📄 db.sqlite3                     # SQLite数据库
├── 📄 requirements.txt               # Python依赖包列表
├── 📁 MetaPal/                       # 项目主配置
│   ├── 📄 __init__.py
│   ├── 📄 settings.py                # 项目配置文件
│   ├── 📄 urls.py                    # 主URL路由配置
│   ├── 📄 asgi.py
│   └── 📄 wsgi.py
├── 📁 chat/                          # 核心聊天应用
│   ├── 📄 __init__.py
│   ├── 📄 admin.py                   # 管理后台配置
│   ├── 📄 apps.py                    # 应用配置
│   ├── 📄 models.py                  # 数据模型(用户、对话、消息)
│   ├── 📄 tests.py
│   ├── 📄 views.py                   # 视图函数
│   └── 📄 urls.py                    # 应用URL路由
├── 📁 templates/                     # 模板文件
│   └── 📁 chat/
│       ├── 📄 home.html              # 主聊天页面
│       ├── 📄 chat_css.html          # 聊天所需的css
│       └── 📄 chat_js.html           # 聊天所需的脚本
├── 📁 static/                        # 静态资源
│   ├── 📁 css/
│   ├── 📁 js/
│   └── 📁 images/
└── 📁 media/                         # 媒体文件
    └── 📁 audio/                     # 生成的语音文件






## 核心服务架构（情感共情引擎）

MetaPal的情感共情引擎架构如下：

├── 📁 chat/services/                 # 核心服务层
│   ├── 📄 __init__.py                # 服务模块初始化
│   ├── 📄 voice_service.py           # 🎵 语音服务层：情感自适应语音TTS文本转语音            表达-----王诗雨
│   │   ├── 支持Edge TTS和gTTS双引擎
│   │   ├── 提供音频缓存机制
│   │   └── 处理音频时长计算
│   ├── 📄 ise_service.py             # 🎤 语音评测服务：讯飞ISE集成、XML解析                理解-----吴子卓
│   │   ├── 生成认证token
│   │   ├── 解析语音评测结果
│   │   └── 提供发音评分数据
│   ├── 📄 emotion_service.py         # 😊 情感识别服务：表情识别、情绪分析                   感知-----陈婧
│   │   ├── 基于OpenCV的面部检测
│   │   ├── 简单情绪分类算法
│   │   └── 情绪历史平滑处理
│   ├── 📁 ../../strategy_decider/   # 🧠 决策逻辑层：教学策略生成、情感反馈                  决策-----宋佳琦
│   │   ├── 归一化 ISE 与情绪信号
│   │   ├── 生成纠错目标、纠错级别和前端特效信号
│   │   └── 生成给 LLM 使用的教学策略提示
│   ├── 📄 interaction_service.py     # 🎭 交互服务：决策前端特效控制、UI反馈                 决策-----宋佳琦
│   │   ├── 支持鲜花、鼓掌、对号等特效
│   │   ├── 提供前端交互配置
│   │   └── 信号验证与处理
│   ├── 📄 llm_service.py            # 🤖 LLM服务层：大模型适配、对话生成                    理解-----吴子卓
│   │   ├── Deepseek和智谱AI双适配
│   │   ├── 统一的聊天完成接口
│   │   └── 模型自动切换与回退
│   ├── 📄 digital_human.py          # 🎭 数字人服务：共情表达表情控制、视频流生成             表达-----王诗雨
│   │   ├── 表情状态管理
│   │   ├── 说话动画控制
│   │   └── 视频流生成与处理
│   └── 📄 trtc_bridge.py            # 🔗 TRTC桥接：视频通话、房间管理                       感知-----陈婧
│       ├── TRTC用户签名生成
│       ├── 视频房间创建
│       └── 数字人流集成



```




---

## 八、项目初始化（首次部署）

```bash
# 1. 克隆项目
git clone https://gitee.com/shaohui520/MetaPal.git
cd MetaPal

# 2. 创建并激活虚拟环境（二选一）
# 方法A：conda
conda create -n MetaPal python=3.11
conda activate MetaPal

# 方法B：venv
python3.11 -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 数据库迁移
python manage.py migrate

# 5. 创建超级用户（可选）
python manage.py createsuperuser

# 6. 运行开发服务器
python manage.py runserver  ---情感模块优化 团队成员使用


# 7.华师大校园网部署    ---校园师生使用 邵辉负责
python manage.py runserver_plus 0.0.0.0:8000 --cert-file cert.pem --key-file key.pem
# 如果不想生成 `server.log` 文件，请不要将输出重定向到该文件。示例：
# 使用 /dev/null 丢弃输出，或根据需要重定向到其他位置：
# nohup python manage.py runserver_plus 0.0.0.0:8000 --cert-file cert.pem --key-file key.pem > /dev/null 2>&1 &
```

### AutoDL 服务器部署（当前环境）

AutoDL 实例会自动注入 `AutoDLService6006URL` 环境变量（形如 `https://u1254606-xxxx.nmb1.seetacloud.com:8443`），`settings.py` 会自动解析并写入 `ALLOWED_HOSTS` 与 `CSRF_TRUSTED_ORIGINS`，实例重建后无需改代码。

```bash
cd /root/MetaPal

# 可选：从模板创建部署环境变量（密钥、媒体盘路径等）
cp .env.example .env && vim .env

# 首次部署：顺便安装依赖
INSTALL_DEPS=1 bash scripts/start_autodl.sh

# 日常启动 / 重启（默认监听 0.0.0.0:6006）
bash scripts/start_autodl.sh

# 停止
bash scripts/stop_autodl.sh
```

启动成功后，打开 AutoDL 控制台 →「自定义服务」（端口 **6006**）即可访问。

| 项目 | 说明 |
|------|------|
| 端口 | AutoDL 自定义服务只转发 **6006**，服务必须监听 `0.0.0.0:6006` |
| HTTPS | 公网由 AutoDL 反向代理提供 HTTPS，**不再需要** `cert.pem` / `key.pem` / `runserver_plus` |
| 录音权限 | 浏览器 `getUserMedia` 只在 HTTPS 或 localhost 下可用，必须用 AutoDL 的自定义服务域名访问 |
| 静态/媒体文件 | 默认 `DEBUG=1`，由 runserver 直接托管；长期运行建议 `DJANGO_DEBUG=0` + nginx/whitenoise |
| 媒体目录 | 系统盘只有 30G，可把 TTS 音频放到数据盘：`export METAPAL_MEDIA_ROOT=/root/autodl-tmp/MetaPal/media` |
| API Key | 建议用环境变量注入：`DJANGO_SECRET_KEY`、`DEEPSEEK_API_KEY`、`ZHIPU_API_KEY`、`XUNFEI_ISE_*` |
| 主机/CSRF | 可用 `DJANGO_ALLOWED_HOSTS`、`DJANGO_CSRF_TRUSTED_ORIGINS` 完全覆盖（逗号分隔） |

常用覆盖示例：

```bash
# 关闭 DEBUG（需要额外的静态文件托管方案）
DJANGO_DEBUG=0 bash scripts/start_autodl.sh

# 媒体文件放到数据盘
METAPAL_MEDIA_ROOT=/root/autodl-tmp/MetaPal/media bash scripts/start_autodl.sh

# 自定义密钥
DJANGO_SECRET_KEY='your-secret' DEEPSEEK_API_KEY='sk-xxx' bash scripts/start_autodl.sh
```

### iframe 嵌入（学伴入口）

Django 默认返回 `X-Frame-Options: DENY`，浏览器会拒绝任何 iframe 加载，包括同源和跨域。
本项目已改用 `Content-Security-Policy: frame-ancestors`，允许的来源通过环境变量配置：

```bash
# 默认 *：允许任意父页面嵌入（演示/内网方便，存在点击劫持风险）
DJANGO_FRAME_ANCESTORS=*

# 生产环境推荐：只允许课堂/学校门户的来源（逗号分隔）
DJANGO_FRAME_ANCESTORS=https://lms.example.edu.cn,https://portal.example.edu.cn

# 只允许同源嵌入 / 完全禁止嵌入
DJANGO_FRAME_ANCESTORS=self
DJANGO_FRAME_ANCESTORS=none
```

父页面的 iframe 还需要显式允许摄像头和麦克风，否则学伴页面内无法录音/拍照：

```html
<iframe
  src="https://u1254606-xxxx.nmb1.seetacloud.com:8443/chat/"
  allow="camera; microphone; autoplay; fullscreen"
  allowfullscreen
></iframe>
```

> 跨站嵌入时，浏览器可能按第三方 Cookie 策略拦截 Django 的 session/CSRF Cookie，表现为页面能打开但登录态或消息接口失效。若遇到此情况，需要在 HTTPS 下同时设置
> `SESSION_COOKIE_SAMESITE=None`、`CSRF_COOKIE_SAMESITE=None`（并保持 `SESSION_COOKIE_SECURE` / `CSRF_COOKIE_SECURE` 为 `True`），或把父页面与学伴部署到同一站点下。

> ⚠️ AutoDL 的自定义服务地址是公网地址，任何人都可访问；当前首页会自动登录默认账号，公开展示前请确认访问控制。

---

## 九、日常开发者工作流程

每次开始工作前：

```bash
# 1. 拉取最新代码（重要！）
git pull origin main

# 2. 创建功能分支
git checkout -b your-feature-branch

# 3. 开始开发...

# 4. 推送并创建PR
git push origin your-feature-branch  #✅ 方案一：SSH 方式（一劳永逸，推荐）  ✅ 方案二：私人令牌（HTTPS，不推荐）
# 然后在 Gitee 上创建 Pull Request
```

> ⚠️ **务必不可直接在 main 分支上开发，所有修改必须通过 PR 合并。**

---

## 十、致谢

- **导师王龑**：长期学术思想传承 + 国家级项目授权 + 实验室代言
- **华东师范大学**：实验室环境 + 留学生实验场景
- **数据学院**：情感计算与多模态技术赋能
- **团队全体开发者**：陈婧、吴子卓、宋佳琦、王诗雨、杨金辉
- **参与原型测试的留学生**

---

## 十一、特别说明（给外部读者）

> MetaPal 不是一篇“刷点”论文，而是一次 **已经在真实教育场景中启动的工程—学术双轨实践**。  
> 如果你对人机交互的情感转向、跨文化共情、Demo Track 的范式价值感兴趣，欢迎现场交流（EDM 2026 / Seoul）或关注后续开源。

---

**我们携手一路同行。**

## 商业计划书摘要

- **愿景与使命**：成为国际中文教育领域最值得信赖的 AI 智能学伴，推动“情感为内核”的人机共情范式。
- **切入路径**：以高校国际中文教育（来华留学生）为首要试点，先做 B 端定制部署与课程共建，再向东盟区域试点与个人订阅扩展。
- **核心能力**：多模态情绪感知、HSK 分级口语评测、动态教学策略与 Live2D 数字人呈现的端到端演示链路。
- **商业模式**：高校年度服务费 + 课程/项目制开发费（一次性）+ App 订阅（基础免费、付费会员/专项包）。
- **阶段里程碑**：短期完成 EDM Demo 与 3–5 所高校试点；中期复制至 10+ 所高校并上线 App Beta；长期实现规模化个人订阅与专有语料库沉淀。
- **融资需求（本轮）**：种子轮 ¥200–500 万，用于产品研发、试点落地、团队扩充与市场推广，目标 12–18 个月内达成可商业化交付。

- **核心团队与分工**：邵辉（项目创始人，整体统筹）；陈婧（感知层：面部表情与情绪识别）；吴子卓（理解层：口语评测与语言诊断/LLM 适配）；宋佳琦（决策层：交互策略与前端特效）；王诗雨（表达层：Live2D 数字人与 TTS 对接）；杨金辉（表达层：数字人呈现与前端优化）；指导老师：钱卫宁教授、王龑研究员。

(更多商业计划书细节请参见项目文档或联系项目负责人。)
