```
strategy + audio_duration + speech_state
```

**推荐方案：循环 + 截断**

一个但单独的设置文件，去配置映射策略对应的视频文件

### 项目已有strategy(说话交互策略) + state(待机策略)
strategy_map：说话交互策略映射
```text
Encourage  鼓励
Correct  纠错
Guide  引导，给提示和引导
Comfort  安抚
Redirect  拉回话题，把话题拉回来
Refine  精修，优化表达质量
Challenge 挑战，提高任务难度
```

可以搭配待机策略
state_map：非说话状态映射
```
idle 待机
listening 倾听
waiting 等待
thinking 思考
```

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
