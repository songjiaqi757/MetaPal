# 项目结构

```
├──  数字学伴MVP.mov
├── 2025-11-12 13-27-37_副本.mov
├── Hiecho.png
├── PROJECT_STRUCTURE.md
├── chat
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_alter_conversation_options_and_more.py
│   │   ├── 0003_message_audio_duration.py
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
│       ├── tts_093caf5f3970f98fc31ab4b5514a9900.mp3
│       ├── tts_0c96c8d60288b0f7005ed937c2dd95c7.mp3
│       ├── tts_0d3c2599a3aff53968ed29130271d2fe.mp3
│       ├── tts_0dc9b500e191d8f24d0819cb52f2ab5a.mp3
│       ├── tts_0e1b730ef7296b1fd45a0b54a196dd29.mp3
│       ├── tts_0f137410e204a9842ef072e78a5b6356.mp3
│       ├── tts_100a4dd0bc0fec777fc35d97f8fb7467.mp3
│       ├── tts_132369b85028c2a36f1ebb465cdf552a.mp3
│       ├── tts_1504141ba0257d2ed5cf9247bf16d513.mp3
│       ├── tts_1753f1155c2dc9278a2a6effd5debbf4.mp3
│       ├── tts_17e234ffc55000d33bd66f5578f56e8a.mp3
│       ├── tts_1b0a3244f2294f52d2ead49720ad427a.mp3
│       ├── tts_1dff9c3859e51089e2274afe0b3bb9eb.mp3
│       ├── tts_201eb810af1f3dee522d77e875bb3222.mp3
│       ├── tts_203c32a95804ab4abc71c0e636e2a5a9.mp3
│       ├── tts_22adb7fb920a7acce9ecf42de3d787ba.mp3
│       ├── tts_26837c7708827cd0326d895cbb0b2789.mp3
│       ├── tts_2a9f5f807c6fe808edbe061dfbe37f7b.mp3
│       ├── tts_2d1a8c916a7679418b75e00817af83a0.mp3
│       ├── tts_30e82bda9cba9f2ccaba001d201cf619.mp3
│       ├── tts_3494efcf3688da15f977ee7116db6a31.mp3
│       ├── tts_359313416c1ad688c9bbfffb49b0df44.mp3
│       ├── tts_35ee866900e5861e2bceed4c0f1d6748.mp3
│       ├── tts_3df7d6d88d0e18f284ed1616c79a32b0.mp3
│       ├── tts_3f8a08d025d3e0cd7ad43fa2d6ab1e7f.mp3
│       ├── tts_41e0cb428576d1ebdd148e0989bd24d7.mp3
│       ├── tts_46ff49c469d922f54f7c7e65034d8031.mp3
│       ├── tts_47ef199a98f139c8dfd43313a344654c.mp3
│       ├── tts_4a9ec6918efc6ec0bc764219981e1b05.mp3
│       ├── tts_4bfb8630e098f064b30d7a813687abda.mp3
│       ├── tts_4e0fad023e2903a77a8a0c2b60be7bcb.mp3
│       ├── tts_4ed895c6698d909718ff52d54a65069a.mp3
│       ├── tts_4feba92efaaeb05e243ae8db1e572efe.mp3
│       ├── tts_525b173e60bb8518e44eb75b4604998b.mp3
│       ├── tts_53eb0be4caf8261a2cc45265dbcece37.mp3
│       ├── tts_566ee6ae1c7b797e4e26d2e60df3ff13.mp3
│       ├── tts_569feba5e8194d1f5356a74965499a72.mp3
│       ├── tts_5d02401dbe5479a75e2b3544ce7b5379.mp3
│       ├── tts_5fb2eea165a71671a1a854f7a94e139e.mp3
│       ├── tts_68fd125b02eb4a1ed929e922e706ea5c.mp3
│       ├── tts_6d26190f33ebcf6f3dfbe15c080c1bee.mp3
│       ├── tts_732e7dd938c844393133319ed582896f.mp3
│       ├── tts_74bce240eb2f04a441acfaa46dd840d9.mp3
│       ├── tts_76f734a682d5d1d249874afda9143425.mp3
│       ├── tts_7b1c8535cf6b985b7d3c5f1ee99e4aed.mp3
│       ├── tts_7b2c311ba33a50a93052eaaba522c709.mp3
│       ├── tts_7b9f5bf7f51627b48cdd9474cda972aa.mp3
│       ├── tts_7f4084be0a72e3ad12c28457ba9feff4.mp3
│       ├── tts_81dfe951f914d04c15ca819d88312f97.mp3
│       ├── tts_8289cae9a888a7184e880ab73c715cd5.mp3
│       ├── tts_83e6b30f0e8d106e0d4f26ba7d001014.mp3
│       ├── tts_84316cab61267c7c81414aa9555fcb40.mp3
│       ├── tts_869393e8f6b6cb2e2acaf960c7227908.mp3
│       ├── tts_8fa2ec71225af73a2f8fe8cf5af771a8.mp3
│       ├── tts_90e2996f86895a62b51d8181e3834816.mp3
│       ├── tts_918085c395017b6276d9bfe7fc2d362e.mp3
│       ├── tts_9188380ad2d6d7c81d50b8e08f64e43a.mp3
│       ├── tts_91f1bb2d12853c747a39697039ffe909.mp3
│       ├── tts_944b74d684f3961d57d9b30f14395485.mp3
│       ├── tts_94aa467f813b5ae66db8d2f07344768a.mp3
│       ├── tts_9625d6efbd1d816b6cae3af2ff52cdc3.mp3
│       ├── tts_964b9cab55fa50560137eea3a05980ab.mp3
│       ├── tts_977afe4f3dcf14a2d866433a1c1e0993.mp3
│       ├── tts_a02021a98f6789cf417e673ba11588db.mp3
│       ├── tts_a06709442f3ab1bb40d44622b75fbfe2.mp3
│       ├── tts_a4e58d171a379eccca576c0d464d6c42.mp3
│       ├── tts_a7ab5f58fb2602fb8f1351c7ab908b4c.mp3
│       ├── tts_a8053f84f10149918cd490b899528ad0.mp3
│       ├── tts_a8de01712a867ae9901016ede1715584.mp3
│       ├── tts_a92da58ee56978958732bb40157cfde0.mp3
│       ├── tts_b15c4ff493dbde6f7a6c4cc91c3799b2.mp3
│       ├── tts_b315c2505c5b5dce9120a39010145868.mp3
│       ├── tts_b5a178c66cf168890d65505ee1c248dc.mp3
│       ├── tts_b91225115b21e716510a3287f861ed99.mp3
│       ├── tts_baec47faaedf136111e9dc746f267a26.mp3
│       ├── tts_bc84503e3431d1c591cc1f205d609a0c.mp3
│       ├── tts_beeb64338059f7cd6a9c4d578dc76301.mp3
│       ├── tts_c5ac2c6bed126f0f0036f7023c651c51.mp3
│       ├── tts_c95de64fed950c94617d704adb9eb4fe.mp3
│       ├── tts_ca4bc72daee08ea754a86ad7ec0a902e.mp3
│       ├── tts_cab54ae072e3e35d3a8b4f34df3b8f06.mp3
│       ├── tts_cd032e69fd0a33cfc10954f16c7f1604.mp3
│       ├── tts_d0ffe9eb38b9499e2f93adf2ee9c2afc.mp3
│       ├── tts_d107c3c7d9665e8884a3e785bf0ce238.mp3
│       ├── tts_d2a8f752b53e2c9738a3f3750dad4876.mp3
│       ├── tts_d8aab724adc906595375672f5494d877.mp3
│       ├── tts_dbc8a141dec24b8360fe883771fed00a.mp3
│       ├── tts_e360dce04c3a751912fdd70ed3ab2124.mp3
│       ├── tts_e38d82d3c5d0a2a515b9ebe9dc85d33f.mp3
│       ├── tts_e5bec9df314fff9426d1884e3aa790ae.mp3
│       ├── tts_e600497a96fdf02b385c5dc2afc66db5.mp3
│       ├── tts_e876b88e0ff59814f8484e7f96165c99.mp3
│       ├── tts_e885cf1e34f69465a1de8f456c6e3e77.mp3
│       ├── tts_eb9d230acb42852df6834df72e402e28.mp3
│       ├── tts_ecd84530f64b5eb1810d0ada08f1e3b6.mp3
│       ├── tts_ed125d0a1c1807a69804968a1f812734.mp3
│       ├── tts_ee0633e6aa80950bf5183c4a36009a28.mp3
│       ├── tts_ef94a4fd20ba6fb4ae4d3efeb473990e.mp3
│       ├── tts_f1fe523c836b4f1e439d42c624dbb0e5.mp3
│       ├── tts_f2c201adcba1d118b4d3d35da5a15373.mp3
│       ├── tts_f471f0bd8b50f3d5673ce845c46b20fd.mp3
│       ├── tts_f5d9653ce0a32be15ee7f08e981634f0.mp3
│       ├── tts_f7dac8b31338136132e72e2963d1901c.mp3
│       ├── tts_fadbb29bd4d68594cd2e436106ec24a7.mp3
│       ├── tts_fccf4586ca6b1c155b2028445138c203.mp3
│       ├── tts_fd188bb3fa9072ea4153393ed5d9fe29.mp3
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
├── venv
│   ├── CHANGES.rst
│   ├── README.rst
│   ├── bin
│   │   ├── Activate.ps1
│   │   ├── accelerate
│   │   ├── accelerate-config
│   │   ├── accelerate-estimate-memory
│   │   ├── accelerate-launch
│   │   ├── accelerate-merge-weights
│   │   ├── activate
│   │   ├── activate.csh
│   │   ├── activate.fish
│   │   ├── black
│   │   ├── blackd
│   │   ├── csv2rdf
│   │   ├── csvw2datasette
│   │   ├── csvw2json
│   │   ├── csvw2markdown
│   │   ├── csvw2sqlite
│   │   ├── csvwdescribe
│   │   ├── csvwvalidate
│   │   ├── distro
│   │   ├── django-admin
│   │   ├── edge-playback
│   │   ├── edge-tts
│   │   ├── f2py
│   │   ├── fastapi
│   │   ├── flake8
│   │   ├── funasr
│   │   ├── funasr-export
│   │   ├── funasr-jsonl2scp
│   │   ├── funasr-scp2jsonl
│   │   ├── funasr-sensevoice2jsonl
│   │   ├── funasr-train
│   │   ├── gtts-cli
│   │   ├── hf
│   │   ├── httpx
│   │   ├── huggingface-cli
│   │   ├── isympy
│   │   ├── jp.py
│   │   ├── jsonl2scp
│   │   ├── jsonschema
│   │   ├── mid3cp
│   │   ├── mid3iconv
│   │   ├── mid3v2
│   │   ├── modelscope
│   │   ├── moggsplit
│   │   ├── mutagen-inspect
│   │   ├── mutagen-pony
│   │   ├── nltk
│   │   ├── normalizer
│   │   ├── num2words
│   │   ├── numba
│   │   ├── numpy-config
│   │   ├── openai
│   │   ├── phonemize
│   │   ├── pip
│   │   ├── pip 2
│   │   ├── pip3
│   │   ├── pip3.13
│   │   ├── py.test
│   │   ├── pybabel
│   │   ├── pycodestyle
│   │   ├── pyflakes
│   │   ├── pygmentize
│   │   ├── pygrun
│   │   ├── pypinyin
│   │   ├── pytest
│   │   ├── python
│   │   ├── python3
│   │   ├── python3.13
│   │   ├── rdf2dot
│   │   ├── rdfgraphisomorphism
│   │   ├── rdfpipe
│   │   ├── rdfs2dot
│   │   ├── scp2jsonl
│   │   ├── segments
│   │   ├── sensevoice2jsonl
│   │   ├── sqlformat
│   │   ├── tabulate
│   │   ├── tiny-agents
│   │   ├── torchfrtrace
│   │   ├── torchrun
│   │   ├── tqdm
│   │   ├── transformers
│   │   ├── transformers-cli
│   │   └── uvicorn
│   ├── include
│   │   ├── python3.13
│   │   └── site
│   │       └── python3.13
│   ├── lib
│   │   └── python3.13
│   │       └── site-packages
│   ├── pyvenv.cfg
│   └── share
│       └── man
│           └── man1
└── 截屏2025-11-12 04.16.25.png

```