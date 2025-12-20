# 项目结构

```
├──  丽娃学伴MVP.mov
├── APP.mov
├── Hiecho.png
├── LICENSE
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
├── heartbeat.py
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
│       ├── tts_01b56e81f144b8cf30d49bdc2e7741ec.mp3
│       ├── tts_01c8056460a99777bc08527c10ee5125.mp3
│       ├── tts_04d0df9ef86826342f6473f2d6d8793a.mp3
│       ├── tts_05bcefa9634c6e9c21c9deca9f3e6e0a.mp3
│       ├── tts_0dc44fcee410e453c0cc71cce1b705be.mp3
│       ├── tts_0ef8261440685f19743e4573caab48d3.mp3
│       ├── tts_0ffee2a97e6a36337ea377502cf9f8cc.mp3
│       ├── tts_16e92c3fba537e1f5c3893af7d98ecfe.mp3
│       ├── tts_1880a994b27edc1b3ad8d3c2a5deb3d6.mp3
│       ├── tts_1e6031e0c86da99a3f401305ea48d246.mp3
│       ├── tts_2210216ef26688ad133f174a7e12d4c5.mp3
│       ├── tts_279b77aa5c6eebeb2ecb61e7b42a2a99.mp3
│       ├── tts_2930ff32c5f028fda9d5863fc73d9b7c.mp3
│       ├── tts_299c3a1d0cd68e037bb03787d4f2034c.mp3
│       ├── tts_2a1b59dc60bf538e304e19deb4751b20.mp3
│       ├── tts_2c6faea33c731a6529688537cad4f63f.mp3
│       ├── tts_2ff5a91049e615658e11fb0dd472e70b.mp3
│       ├── tts_413c09d4392c0871c8a5b678fc418f28.mp3
│       ├── tts_4222d7f216761482b58b8344b0c15134.mp3
│       ├── tts_43c3479fd16afb90e6bc37c6341a6970.mp3
│       ├── tts_455cc39267f6344b67505c80b6aa4295.mp3
│       ├── tts_4bb4df00a25b8408d2febc587298db5e.mp3
│       ├── tts_4c3f75714651aa61a5bc11cda9518e69.mp3
│       ├── tts_4cb87a065345d39773a8d22c24589e18.mp3
│       ├── tts_4ec413c7157efb581ad2fe51be5d05a8.mp3
│       ├── tts_58755a4400f65e1be098dcbf1ae16e10.mp3
│       ├── tts_6205463dcd18d5e2c88b18f70ae17a9b.mp3
│       ├── tts_6ab47dc1201b69f5fce676a0a17ea2ff.mp3
│       ├── tts_734821d618c331000e3bef0257a60120.mp3
│       ├── tts_77dc5b74c786a2e5b47a3d5023956f6d.mp3
│       ├── tts_7e0bb2b7a822de46b19c9ca11e32c762.mp3
│       ├── tts_803997d664f2f25cdc2e53385dc47a72.mp3
│       ├── tts_84968c54a27c38691c55faf8551034bc.mp3
│       ├── tts_892a907080b8910e2ceeb4af3c8e6a1a.mp3
│       ├── tts_8a835c3bb5f33565cb997b6100e8a3e2.mp3
│       ├── tts_8d99c0ac13c636fd949d808340b31388.mp3
│       ├── tts_91103487d2a30c07c20ffeea5d34180b.mp3
│       ├── tts_9442f63ba42789902e7cabaa16e0509f.mp3
│       ├── tts_97acb08880dc971a31b59eca0a8c34a0.mp3
│       ├── tts_981d17e3c15e67a7005cc754620d0fdf.mp3
│       ├── tts_9c1e8eda71a857af0078a20961754260.mp3
│       ├── tts_a24f2dbbbdd8aa04be2bc88e66e179ce.mp3
│       ├── tts_a39c78dd6daab2fbcec47a888ae5654f.mp3
│       ├── tts_a420cc2fe371e0701bdba67726270502.mp3
│       ├── tts_a6d8a3a7a34b34bac4c8986954de7d7f.mp3
│       ├── tts_a6f7021ac71fc54dea3b6b3c4c52ebed.mp3
│       ├── tts_b878db3403d40b528b20cf32d2c4b364.mp3
│       ├── tts_c0b23ba9411e3f6c5b15c113b68d9d7d.mp3
│       ├── tts_c35ededf9fda84b3ffad1f4697e3c836.mp3
│       ├── tts_c4759243bbb3a00487e47d81c5b54113.mp3
│       ├── tts_c66f381698aaec14eae7abbbb7266f6a.mp3
│       ├── tts_c83784c6a69ffead8deff8dbeaa73f8b.mp3
│       ├── tts_cd0d18766438274dc6ff22bf9da64397.mp3
│       ├── tts_ce03d7068cb57828c2c7033803ba82a4.mp3
│       ├── tts_db12cf5af87631166aae444c47608e27.mp3
│       ├── tts_dff18240300155095a24aab639f5b087.mp3
│       ├── tts_e20524911b516444f1c1dc154ca1a574.mp3
│       ├── tts_e3b88e6759a13e72a7210cf2c6b5d13f.mp3
│       ├── tts_e6d08517596f1436752dd67f7cdea269.mp3
│       ├── tts_e738cfc44ca81c32a601e33d92632342.mp3
│       ├── tts_f4ff391e7d8e4de018f5cb3962ee2e01.mp3
│       ├── tts_fbe5c3eab941e8dc5e0218f523844106.mp3
│       └── tts_fe337a45ffc625be32487d68d333a16e.mp3
├── query_all_data.py
├── readme.txt
├── requirements.txt
├── safe_clean.sh
├── safe_pull_gitee.sh
├── safe_push_gitee.sh
├── start.sh
├── static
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
├── sync_gitee_all.sh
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
├── venv.sh
└── 手机电脑测试Demo.png

```