# MetaPal

**A New Paradigm for Human-Computer Interaction — From Command Response to Emotional Empathy**

> 华东师范大学数智学伴 · 复旦AI科技赋能华师大智慧教育  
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
nohup python manage.py runserver_plus 0.0.0.0:8000 --cert-file cert.pem --key-file key.pem > server.log 2>&1 &
```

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
- **复旦AI科技**：情感计算与多模态技术赋能
- **团队全体开发者**：陈婧、吴子卓、宋佳琦、王诗雨、杨金辉
- **参与原型测试的留学生**

---

## 十一、特别说明（给外部读者）

> MetaPal 不是一篇“刷点”论文，而是一次 **已经在真实教育场景中启动的工程—学术双轨实践**。  
> 如果你对人机交互的情感转向、跨文化共情、Demo Track 的范式价值感兴趣，欢迎现场交流（EDM 2026 / Seoul）或关注后续开源。

---

**我们携手一路同行。**
