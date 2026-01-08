宣言：华东师范大学丽娃学伴（复旦AI科技赋能华师大智慧教育），丽娃学伴面向国际教育场景未来app上市重点外国人使用，产品我们作为导师王龑团队合作成果会成为实验室代言长期贡献。

致敬团队开发者：请务必工作前先pull一下最新的main以免发生push冲突，为避免带来合并的问题所以务必在main之下创建自己的分支来PR，即Fork + PR 工作流程，我们携手一路同行。

Hiecho/
├── 📁 venv/                          # Python虚拟环境
├── 📄 manage.py                      # Django项目管理脚本
├── 📄 db.sqlite3                     # SQLite数据库
├── 📄 requirements.txt               # Python依赖包列表
├── 📁 hiecho/                        # 项目主配置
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
│       ├── 📄 voice_service.py       # 语音服务--------------1.prompt优化（老师学生情境） 2.加入情感感知和情感表达因素（复旦表情识别情绪）
│       └── 📄 digital_human.py       # 数字人服务-------------3.Live2D展示比例重构：数字人形象铺满通话界面大半手机屏幕进行交互
├── 📁 templates/                     # 模板文件
│   ├── 📁 registration/              # 认证模板
│   │   ├── 📄 login.html             # 登录页面(动态背景)-------4.删除登录
│   │   └── 📄 register.html          # 注册页面(动态背景)-------5.删除注册
│   └── 📁 chat/                      # 聊天模板
│       ├── 📄 home.html              # 主聊天页面
│       └── 📄 chat_session.html      # 具体会话页面
├── 📁 static/                        # 静态资源
│   ├── 📁 css/                       # 样式文件
│   ├── 📁 js/                        # JavaScript文件
│   └── 📁 images/                    # 图片资源
└── 📁 media/                         # 媒体文件
    └── 📁 audio/                     # 生成的语音文件






# 1. 克隆或创建项目目录
mkdir Hiecho
cd Hiecho

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install requirements

# 4. 创建Django项目
django-admin startproject hiecho .

# 5. 创建聊天应用
python manage.py startapp chat

# 6. 创建项目目录结构
mkdir -p templates/chat templates/registration static/css static/js static/images media/audio chat/services

# 7. 创建必要的初始化文件
touch chat/services/__init__.py
touch templates/base.html
touch templates/registration/login.html
touch templates/registration/register.html
touch templates/chat/chat_session.html

# 8. 复制项目文件到相应目录
# - 将提供的代码文件复制到对应位置

# 9. 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 10. 创建超级用户(可选)
python manage.py createsuperuser

# 11. 运行开发服务器
python manage.py runserver 0.0.0.0:8000
python manage.py runserver 0.0.0.0:8000 --settings=hiecho.settings_dev  ipconfig getifaddr en0
# 12. 访问应用
# 打开浏览器访问: https://lnqnfd-olqbri-8000.app.cloudstudio.work