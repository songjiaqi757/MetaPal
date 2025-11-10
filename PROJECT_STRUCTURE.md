# 项目结构

```
├── Hiecho.png
├── chat
│   ├── __init__.py
│   ├── __pycache__
│   │   ├── __init__.cpython-313.pyc
│   │   ├── admin.cpython-313.pyc
│   │   ├── apps.cpython-313.pyc
│   │   ├── models.cpython-313.pyc
│   │   ├── urls.cpython-313.pyc
│   │   └── views.cpython-313.pyc
│   ├── admin.py
│   ├── apps.py
│   ├── migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_alter_conversation_options_and_more.py
│   │   ├── __init__.py
│   │   └── __pycache__
│   │       ├── 0001_initial.cpython-313.pyc
│   │       ├── 0002_alter_conversation_options_and_more.cpython-313.pyc
│   │       └── __init__.cpython-313.pyc
│   ├── models.py
│   ├── services
│   │   ├── __init__.py
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-313.pyc
│   │   │   ├── digital_human.cpython-313.pyc
│   │   │   ├── trtc_bridge.cpython-313.pyc
│   │   │   └── voice_service.cpython-313.pyc
│   │   ├── digital_human.py
│   │   ├── trtc_bridge.py
│   │   └── voice_service.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── db.sqlite3
├── directory_structure.txt
├── generate-tree.js
├── hiecho
│   ├── __init__.py
│   ├── __pycache__
│   │   ├── __init__.cpython-313.pyc
│   │   ├── settings.cpython-313.pyc
│   │   ├── urls.cpython-313.pyc
│   │   └── wsgi.cpython-313.pyc
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── live2dSpeek-main
│   ├── README.md
│   ├── assets
│   │   ├── Hiyori
│   │   │   ├── Hiyori.2048
│   │   │   ├── Hiyori.cdi3.json
│   │   │   ├── Hiyori.moc3
│   │   │   ├── Hiyori.model3.json
│   │   │   ├── Hiyori.physics3.json
│   │   │   ├── Hiyori.pose3.json
│   │   │   ├── Hiyori.userdata3.json
│   │   │   └── motions
│   │   ├── March 7th
│   │   │   ├── March 7th.4096
│   │   │   ├── March 7th.cdi3.json
│   │   │   ├── March 7th.moc3
│   │   │   ├── March 7th.model3.json
│   │   │   ├── March 7th.physics3.json
│   │   │   ├── exp
│   │   │   └── motions
│   │   ├── haru
│   │   │   ├── expressions
│   │   │   ├── haru_greeter_t03.2048
│   │   │   ├── haru_greeter_t03.moc3
│   │   │   ├── haru_greeter_t03.model3.json
│   │   │   ├── haru_greeter_t03.physics3.json
│   │   │   ├── haru_greeter_t03.pose3.json
│   │   │   └── motion
│   │   ├── kei_vowels_pro
│   │   │   ├── kei_vowels_pro.2048
│   │   │   ├── kei_vowels_pro.cdi3.json
│   │   │   ├── kei_vowels_pro.moc3
│   │   │   ├── kei_vowels_pro.model3.json
│   │   │   ├── kei_vowels_pro.motionsync3.json
│   │   │   ├── kei_vowels_pro.physics3.json
│   │   │   ├── motions
│   │   │   └── sounds
│   │   └── shizuku
│   │       ├── expressions
│   │       ├── motions
│   │       ├── shizuku.1024
│   │       ├── shizuku.moc
│   │       ├── shizuku.model.json
│   │       ├── shizuku.physics.json
│   │       ├── shizuku.pose.json
│   │       └── sounds
│   ├── demo.mp3
│   ├── img.png
│   ├── index.html
│   └── js
│       ├── cubism4.min.js
│       ├── jquery-3.1.1.min.js
│       ├── live2d.min.js
│       ├── live2dcubismcore.min.js
│       └── pixi.min.js
├── manage.py
├── media
│   └── audio
│       ├── 073d5cf9-a17e-4a99-bd99-ea101ae9b910.mp3
│       ├── 08655772-d045-4ce7-bd88-65a458c3661c.mp3
│       ├── 0ee22975-e6c6-46fe-aa48-6b7e32ec1ceb.mp3
│       ├── 1126f9af-11dc-4ac5-9425-c8ff13738d9f.mp3
│       ├── 130b9606-de3b-4e9c-94e2-83114ccb82c9.mp3
│       ├── 27a588ab-be3d-406b-a40c-d98adb5871d8.mp3
│       ├── 2b964b69-4fd0-49dd-a232-1c02de05f6f7.mp3
│       ├── 34bb5286-7ecd-4c01-87f9-4a1f00941fdf.mp3
│       ├── 394aa9fe-3537-4821-bab2-04ea6adb9d89.mp3
│       ├── 3d25ffa8-67d4-4b67-bcb7-336efb8c981c.mp3
│       ├── 3e45c424-1418-4662-9814-5a3bb15e8ee1.mp3
│       ├── 46303d7a-fbb2-4e68-b8ac-1a3c02058184.mp3
│       ├── 49222024-87e8-42e0-86e2-a2d3fafdf5ad.mp3
│       ├── 4a5dfb9c-d718-4040-a24e-0c0306280118.mp3
│       ├── 4d8e8455-50ff-425d-b74c-e8422463bdd3.mp3
│       ├── 4d9368f5-0e8c-42a1-a80a-89ac92df1ea3.mp3
│       ├── 4f294d87-fa01-4235-ae03-66625808761c.mp3
│       ├── 5a0849eb-5b87-4514-8574-a8b48cbd935c.mp3
│       ├── 5b7cebc2-05fe-4f85-8443-dbe240043326.mp3
│       ├── 80702597-d1c5-4831-8171-dede681de4b7.mp3
│       ├── 8ddfa235-4965-4073-a7e6-8a3ae13ea176.mp3
│       ├── a57603dd-44b3-408a-8659-4fcd78b988d3.mp3
│       ├── b06a15d7-603d-4097-8d71-8d0364580dfb.mp3
│       ├── c17d1fed-9e56-4e9e-8273-c856826f34bf.mp3
│       ├── c1e8d693-7399-4e83-b246-25335bab79b2.mp3
│       ├── d6756386-3922-4a4a-8de2-894f1f2fc0ec.mp3
│       ├── e260ac25-c7cb-4f69-bc71-2568cbf672f5.mp3
│       └── e70213e2-4968-4488-b090-f1badb058bb1.mp3
├── project_structure.txt
├── readme.txt
├── start.sh
├── static
│   ├── css
│   ├── images
│   └── js
│       └── digital-human-video.js
├── templates
│   ├── base.html
│   ├── chat
│   │   ├── chat_session.html
│   │   ├── home.html
│   │   └── register.html
│   └── registration
│       ├── login.html
│       ├── logout.html
│       └── register.html
├── venv
│   ├── bin
│   │   ├── Activate.ps1
│   │   ├── activate
│   │   ├── activate.csh
│   │   ├── activate.fish
│   │   ├── django-admin
│   │   ├── edge-playback
│   │   ├── edge-tts
│   │   ├── gtts-cli
│   │   ├── normalizer
│   │   ├── pip
│   │   ├── pip 2
│   │   ├── pip3
│   │   ├── pip3.13
│   │   ├── python
│   │   ├── python3
│   │   ├── python3.13
│   │   ├── sqlformat
│   │   └── tabulate
│   ├── include
│   │   ├── python3.13
│   │   └── site
│   │       └── python3.13
│   ├── lib
│   │   └── python3.13
│   │       └── site-packages
│   └── pyvenv.cfg
└── 数字学伴MVP.mov

```