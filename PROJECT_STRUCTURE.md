# 项目结构

```
├──  数字学伴MVP.mov
├── Hiecho.png
├── PROJECT_STRUCTURE.md
├── chat
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_alter_conversation_options_and_more.py
│   │   └── __init__.py
│   ├── models.py
│   ├── services
│   │   ├── __init__.py
│   │   ├── digital_human.py
│   │   ├── trtc_bridge.py
│   │   └── voice_service.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── cookies.txt
├── db.sqlite3
├── generate-tree.js
├── hiecho
│   ├── __init__.py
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
│       ├── tts_0e1b730ef7296b1fd45a0b54a196dd29.mp3
│       ├── tts_1504141ba0257d2ed5cf9247bf16d513.mp3
│       ├── tts_1b0a3244f2294f52d2ead49720ad427a.mp3
│       ├── tts_30e82bda9cba9f2ccaba001d201cf619.mp3
│       ├── tts_46ff49c469d922f54f7c7e65034d8031.mp3
│       ├── tts_525b173e60bb8518e44eb75b4604998b.mp3
│       ├── tts_53eb0be4caf8261a2cc45265dbcece37.mp3
│       ├── tts_566ee6ae1c7b797e4e26d2e60df3ff13.mp3
│       ├── tts_76f734a682d5d1d249874afda9143425.mp3
│       ├── tts_81dfe951f914d04c15ca819d88312f97.mp3
│       ├── tts_84316cab61267c7c81414aa9555fcb40.mp3
│       ├── tts_944b74d684f3961d57d9b30f14395485.mp3
│       ├── tts_977afe4f3dcf14a2d866433a1c1e0993.mp3
│       ├── tts_a02021a98f6789cf417e673ba11588db.mp3
│       ├── tts_a4e58d171a379eccca576c0d464d6c42.mp3
│       ├── tts_b15c4ff493dbde6f7a6c4cc91c3799b2.mp3
│       ├── tts_b5a178c66cf168890d65505ee1c248dc.mp3
│       ├── tts_beeb64338059f7cd6a9c4d578dc76301.mp3
│       ├── tts_d107c3c7d9665e8884a3e785bf0ce238.mp3
│       ├── tts_d2a8f752b53e2c9738a3f3750dad4876.mp3
│       ├── tts_e38d82d3c5d0a2a515b9ebe9dc85d33f.mp3
│       ├── tts_ed125d0a1c1807a69804968a1f812734.mp3
│       ├── tts_f471f0bd8b50f3d5673ce845c46b20fd.mp3
│       ├── tts_fe8851195bba0bbf2c30efdcac3b99ba.mp3
│       ├── tts_fudan_229355c2f8a61d8b6c36be4937338276.mp3
│       ├── tts_fudan_45d46fb9822c40d04778931c222208c8.mp3
│       ├── tts_fudan_6a8fb9dba8624fcebcafd508b9dc1584.mp3
│       └── tts_fudan_b15c4ff493dbde6f7a6c4cc91c3799b2.mp3
├── readme.txt
├── start.sh
├── static
│   ├── css
│   ├── digital_human
│   │   ├── assets
│   │   │   ├── Hiyori
│   │   │   ├── March 7th
│   │   │   ├── haru
│   │   │   ├── kei_vowels_pro
│   │   │   └── shizuku
│   │   └── js
│   │       ├── cubism4.min.js
│   │       ├── jquery-3.1.1.min.js
│   │       ├── live2d.min.js
│   │       ├── live2dcubismcore.min.js
│   │       └── pixi.min.js
│   ├── images
│   └── js
│       └── digital-human-video.js
├── staticfiles
│   ├── admin
│   │   ├── css
│   │   │   ├── autocomplete.css
│   │   │   ├── base.css
│   │   │   ├── changelists.css
│   │   │   ├── dark_mode.css
│   │   │   ├── dashboard.css
│   │   │   ├── forms.css
│   │   │   ├── login.css
│   │   │   ├── nav_sidebar.css
│   │   │   ├── responsive.css
│   │   │   ├── responsive_rtl.css
│   │   │   ├── rtl.css
│   │   │   ├── unusable_password_field.css
│   │   │   ├── vendor
│   │   │   └── widgets.css
│   │   ├── img
│   │   │   ├── LICENSE
│   │   │   ├── README.txt
│   │   │   ├── calendar-icons.svg
│   │   │   ├── gis
│   │   │   ├── icon-addlink.svg
│   │   │   ├── icon-alert.svg
│   │   │   ├── icon-calendar.svg
│   │   │   ├── icon-changelink.svg
│   │   │   ├── icon-clock.svg
│   │   │   ├── icon-deletelink.svg
│   │   │   ├── icon-hidelink.svg
│   │   │   ├── icon-no.svg
│   │   │   ├── icon-unknown-alt.svg
│   │   │   ├── icon-unknown.svg
│   │   │   ├── icon-viewlink.svg
│   │   │   ├── icon-yes.svg
│   │   │   ├── inline-delete.svg
│   │   │   ├── search.svg
│   │   │   ├── selector-icons.svg
│   │   │   ├── sorting-icons.svg
│   │   │   ├── tooltag-add.svg
│   │   │   └── tooltag-arrowright.svg
│   │   └── js
│   │       ├── SelectBox.js
│   │       ├── SelectFilter2.js
│   │       ├── actions.js
│   │       ├── admin
│   │       ├── autocomplete.js
│   │       ├── calendar.js
│   │       ├── cancel.js
│   │       ├── change_form.js
│   │       ├── core.js
│   │       ├── filters.js
│   │       ├── inlines.js
│   │       ├── jquery.init.js
│   │       ├── nav_sidebar.js
│   │       ├── popup_response.js
│   │       ├── prepopulate.js
│   │       ├── prepopulate_init.js
│   │       ├── theme.js
│   │       ├── unusable_password_field.js
│   │       ├── urlify.js
│   │       └── vendor
│   ├── digital_human
│   │   ├── assets
│   │   │   ├── Hiyori
│   │   │   ├── March 7th
│   │   │   ├── haru
│   │   │   ├── kei_vowels_pro
│   │   │   └── shizuku
│   │   └── js
│   │       ├── cubism4.min.js
│   │       ├── jquery-3.1.1.min.js
│   │       ├── live2d.min.js
│   │       ├── live2dcubismcore.min.js
│   │       └── pixi.min.js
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
└── venv
    ├── CHANGES.rst
    ├── README.rst
    ├── bin
    │   ├── Activate.ps1
    │   ├── accelerate
    │   ├── accelerate-config
    │   ├── accelerate-estimate-memory
    │   ├── accelerate-launch
    │   ├── accelerate-merge-weights
    │   ├── activate
    │   ├── activate.csh
    │   ├── activate.fish
    │   ├── black
    │   ├── blackd
    │   ├── csv2rdf
    │   ├── csvw2datasette
    │   ├── csvw2json
    │   ├── csvw2markdown
    │   ├── csvw2sqlite
    │   ├── csvwdescribe
    │   ├── csvwvalidate
    │   ├── distro
    │   ├── django-admin
    │   ├── edge-playback
    │   ├── edge-tts
    │   ├── f2py
    │   ├── fastapi
    │   ├── flake8
    │   ├── funasr
    │   ├── funasr-export
    │   ├── funasr-jsonl2scp
    │   ├── funasr-scp2jsonl
    │   ├── funasr-sensevoice2jsonl
    │   ├── funasr-train
    │   ├── gtts-cli
    │   ├── hf
    │   ├── httpx
    │   ├── huggingface-cli
    │   ├── isympy
    │   ├── jp.py
    │   ├── jsonl2scp
    │   ├── jsonschema
    │   ├── modelscope
    │   ├── nltk
    │   ├── normalizer
    │   ├── num2words
    │   ├── numba
    │   ├── numpy-config
    │   ├── openai
    │   ├── phonemize
    │   ├── pip
    │   ├── pip 2
    │   ├── pip3
    │   ├── pip3.13
    │   ├── py.test
    │   ├── pybabel
    │   ├── pycodestyle
    │   ├── pyflakes
    │   ├── pygmentize
    │   ├── pygrun
    │   ├── pypinyin
    │   ├── pytest
    │   ├── python
    │   ├── python3
    │   ├── python3.13
    │   ├── rdf2dot
    │   ├── rdfgraphisomorphism
    │   ├── rdfpipe
    │   ├── rdfs2dot
    │   ├── scp2jsonl
    │   ├── segments
    │   ├── sensevoice2jsonl
    │   ├── sqlformat
    │   ├── tabulate
    │   ├── tiny-agents
    │   ├── torchfrtrace
    │   ├── torchrun
    │   ├── tqdm
    │   ├── transformers
    │   ├── transformers-cli
    │   └── uvicorn
    ├── include
    │   ├── python3.13
    │   └── site
    │       └── python3.13
    ├── lib
    │   └── python3.13
    │       └── site-packages
    ├── pyvenv.cfg
    └── share
        └── man
            └── man1

```