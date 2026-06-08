# emotion_assets 文件结构规划

## 定位

`emotion_assets` 是情绪表达视频模块的独立开发区。先在这里独立跑通，再嵌入 MetaPal 主项目。

## 推荐结构

```text
emotion_assets/
  data/
    emotions/
      常态（不说话）-1.mp4
      转头（不说话）-1.mp4
      赞同-1.mp4
      否定-1.mp4
      思考-1.mp4
      ...

  src/
    expression/
      expression_mapping.json
      expression_scheduler.js
      expression_player.js

  test/
    index.html
    test_expression_mapping.js
    test_expression_scheduler.js
```

## 文件职责

```text
expression_mapping.json
  配置 strategy_map 和 state_map，不在代码中硬编码视频文件。

expression_scheduler.js
  根据 strategy + audio_duration + speech_state 生成播放计划。

expression_player.js
  按播放计划播放视频，负责循环、截断、回落。

test/index.html
  独立测试页面。

test_expression_mapping.js
  测试映射配置是否完整、视频文件是否存在。

test_expression_scheduler.js
  测试播放计划、随机/轮换、循环截断逻辑。
```

## 配置核心

```json
{
  "strategy_map": {
    "Encourage": [],
    "Correct": [],
    "Guide": [],
    "Comfort": [],
    "Redirect": [],
    "Refine": [],
    "Challenge": []
  },
  "state_map": {
    "idle": [],
    "listening": [],
    "waiting": [],
    "thinking": []
  }
}
```

## 嵌入主项目

独立测试通过后同步到：

```text
emotion_assets/data/emotions
        ↓
MetaPal/static/emotion_videos

emotion_assets/src/expression/expression_mapping.json
        ↓
MetaPal/static/emotion_videos/expression_mapping.json

emotion_assets/src/expression/expression_player.js
        ↓
MetaPal/static/js/expression-player.js
```
