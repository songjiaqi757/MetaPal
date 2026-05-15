宣言：华东师范大学丽娃学伴（复旦AI科技赋能华师大智慧教育），丽娃学伴面向国际教育场景未来app上市重点外国人使用，产品我们作为导师王龑团队合作成果会成为实验室代言长期贡献。

致敬团队开发者：请务必工作前先pull一下最新的main以免发生push冲突，为避免带来合并的问题所以务必在main之下创建自己的分支来PR，即分支 + PR 工作流程，我们携手一路同行。




## MetaPal项目协作指南

### 对于团队成员（有开发者权限）
1. 直接克隆主仓库：`git clone https://gitee.com/shaohui520/MetaPal.git`
2. 创建功能分支：`git checkout -b xxx`
3. 推送到主仓库：`git push origin xxx`
4. 在主仓库创建PR

### 对于外部贡献者（无开发者权限）
1. Fork仓库
2. 克隆你的Fork
3. 创建功能分支
4. 推送到你的Fork
5. 从Fork向主仓库创建PR


MetaPal/
├── 📁 venv/                          # Python虚拟环境
├── 📄 manage.py                      # Django项目管理脚本
├── 📄 db.sqlite3                     # SQLite数据库
├── 📄 requirements.txt               # Python依赖包列表
├── 📁 MetaPal/                        # 项目主配置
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
│   ├── 📄 urls.py                    # 应用URL路由
│   └── 📁 services/                  # 服务层
│       ├── 📄 __init__.py
│       ├── 📄 voice_service.py       # 语音服务--------------任务：视频通话加入情感感知和情感表达因素（复旦表情识别）
│       └── 📄 digital_human.py       # 数字人服务
│       ├── 📄 subtitles_service      # 中英文字幕服务
│       └── 📄 trtc_bridge.py         # TTS驱动Live2D逻辑中枢
│       └── 📄 llm_service.py         # 大模型重构prompt：输入情感因素还有ASR的评级且输出服务TTS，中英文字幕，还有交互逻辑三大服务
|
├── 📁 templates/                     # 模板文件 
│   └── 📁 chat/                      
│       ├── 📄 home.html              # 主聊天页面
│       └── 📄 chat_css.html          # 聊天所需的css
│       └── 📄 chat_js.html          # 聊天所需的脚本
|
├── 📁 static/                        # 静态资源
│   ├── 📁 css/                       # 样式文件
│   ├── 📁 js/                        # JavaScript文件
│   └── 📁 images/                    # 图片资源
└── 📁 media/                         # 媒体文件
    └── 📁 audio/                     # 生成的语音文件



******项目初始化（首次部署）

bash
# 1. 克隆项目
git clone https://gitee.com/shaohui520/MetaPal.git
cd MetaPal

# 2. 创建并激活虚拟环境（二选一）
# 方法A：conda
conda create -n MetaPal python=3.9
conda activate MetaPal

# 方法B：venv
python -m venv venv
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
python manage.py runserver




*****日常开发者工作流程

每次开始工作前：
# 1. 拉取最新代码（重要！）
git checkout main
git pull origin main

# 2. 创建功能分支
git checkout -b feature/your-feature-name

# 3. 开始开发...