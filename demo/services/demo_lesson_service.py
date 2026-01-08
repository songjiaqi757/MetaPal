# demo/services/demo_lesson_service.py
"""
中文学习演示课程服务
管理教学流程状态机和关键词匹配
"""


class DemoLessonService:
    """演示课程服务类，管理教学流程状态"""
    
    def __init__(self):
        # 定义8个教学阶段
        self.stages = {
            0: {
                "name": "初始化/开场",
                "teacher_message": "Hi! 👋\nI'm your Chinese learning companion.\nWhat would you like to learn today?",
                "keywords": ["learn chinese", "chinese", "study chinese", "want to learn", "no experience"],
                "hint": "Try saying: 'I want to learn Chinese' or 'I want to learn Chinese. No experience at all.'",
                "next_stage": 1
            },
            1: {
                "name": "课程开始",
                "teacher_message": "Got it. 👍\nSince you're a beginner, HSK Level 1 is perfect for you.\nAre you ready to start your first class?",
                "keywords": ["start", "ready", "yes", "ok", "begin", "let's go"],
                "hint": "Try saying: 'Start' or 'Yes, I'm ready'",
                "next_stage": 2
            },
            2: {
                "name": "教学点一：打招呼「你好」",
                "teacher_message": "Very good.\nToday, you'll learn your first Chinese conversation.\nDon't worry — we'll go step by step.\n\nFirst, let's learn how to say \"hello\" in Chinese.\n\nIn Chinese, we say:\n👉 你好\n(nǐ hǎo)\n\nPlease listen first.\nnǐ hǎo\n\nNow, please say it.",
                "keywords": ["你好", "ni hao", "nǐ hǎo", "hello"],
                "hint": "Try saying: '你好' (nǐ hǎo)",
                "next_stage": 3,
                "wait_for_response": True
            },
            3: {
                "name": "教学点二：询问名字「你叫什么名字？」",
                "teacher_message": "I heard you say \"你好\".\nGreat job! 👍\nThat's your first Chinese word!\n\nNext, let's learn how to ask someone's name.\n\nIn Chinese, you say:\n👉 你叫什么名字？\n\nIt means:\n\"What is your name?\"\n\n你 — you\n叫 — to be called\n什么 — what\n名字 — name\n\nLet's listen again:\n你叫什么名字？",
                "keywords": ["你叫什么名字", "ni jiao shen me ming zi", "what is your name"],
                "hint": "Try saying: '你叫什么名字？'",
                "next_stage": 4,
                "wait_for_response": True
            },
            4: {
                "name": "教学点三：自我介绍「我叫…」",
                "teacher_message": "To answer, you say:\n👉 我叫…\n\nIt means:\n\"My name is…\"\n\nFor example:\n我叫 Anna.\n\nNow, please say your name.\nYou can say:\n我叫 Tom.",
                "keywords": ["我叫", "wo jiao", "my name is", "i'm", "i am"],
                "hint": "Try saying: '我叫 Tom' or '我叫 [your name]'",
                "next_stage": 5,
                "wait_for_response": True
            },
            5: {
                "name": "教学点四：告别「再见」",
                "teacher_message": "I heard: 我叫 Tom.\nPerfect! 👏\nThat sounds very natural.\n\nFinally, let's learn how to say \"goodbye\".\n\nIn Chinese, we say:\n👉 再见\n(zài jiàn)\n\nPlease say it.",
                "keywords": ["再见", "zai jian", "goodbye", "bye"],
                "hint": "Try saying: '再见' (zài jiàn)",
                "next_stage": 6,
                "wait_for_response": True
            },
            6: {
                "name": "综合对话练习",
                "teacher_message": "Nice! 👍\nYou're doing great.\n\nNow, let's put everything together.\nI'll talk to you in Chinese.\nJust answer after me.\n\n你好！",
                "keywords": ["你好"],
                "hint": "Say: '你好'",
                "next_stage": 7,
                "dialogue_step": 0,
                "dialogue_sequence": [
                    {"teacher": "你好！", "expected": ["你好"]},
                    {"teacher": "你叫什么名字？", "expected": ["我叫", "my name"]},
                    {"teacher": "很高兴认识你。\n(Nice to meet you.)", "expected": ["很高兴认识你", "nice to meet"]},
                    {"teacher": "再见！", "expected": ["再见", "goodbye"]}
                ]
            },
            7: {
                "name": "课程结束",
                "teacher_message": "Excellent work! 🎉\nYou've just finished your first Chinese lesson.\n\nToday, you learned:\n• How to say hello\n• How to say your name\n• How to say goodbye\n\nNext time, we can learn:\n• Numbers\n• Countries\n• Or simple daily conversations\n\nSee you next time! 👋",
                "keywords": [],
                "hint": "",
                "next_stage": None
            }
        }
    
    def get_stage(self, stage_id):
        """获取指定阶段的信息"""
        return self.stages.get(stage_id)
    
    def check_keyword_match(self, user_input, keywords):
        """检查用户输入是否匹配关键词（不区分大小写，支持部分匹配）"""
        if not user_input or not keywords:
            print(f"DEBUG check_keyword_match: 输入为空或关键词为空")
            return False
        
        user_lower = user_input.lower().strip()
        print(f"DEBUG check_keyword_match: 用户输入(小写): '{user_lower}', 关键词列表: {keywords}")
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in user_lower:
                print(f"DEBUG check_keyword_match: 匹配成功! 关键词 '{keyword}' 在输入中找到")
                return True
        print(f"DEBUG check_keyword_match: 未找到匹配的关键词")
        return False
    
    def process_student_input(self, user_input, current_stage, dialogue_progress=None):
        """
        处理学生输入，返回教师回复和下一阶段
        
        Args:
            user_input: 学生输入的文本
            current_stage: 当前阶段ID
            dialogue_progress: 对话练习的进度（仅用于阶段6）
        
        Returns:
            dict: {
                "success": bool,
                "teacher_message": str,
                "next_stage": int or None,
                "hint": str,
                "dialogue_progress": int or None
            }
        """
        stage_info = self.get_stage(current_stage)
        if not stage_info:
            print(f"DEBUG process_student_input: 无效的阶段 {current_stage}")
            return {
                "success": False,
                "teacher_message": "Invalid stage. Please restart the lesson.",
                "next_stage": None,
                "hint": ""
            }
        
        print(f"DEBUG process_student_input: 阶段 {current_stage} - {stage_info.get('name', 'Unknown')}")
        
        # 阶段6：综合对话练习，需要特殊处理
        if current_stage == 6:
            return self._process_dialogue_practice(user_input, dialogue_progress)
        
        # 其他阶段：检查关键词匹配
        keywords = stage_info.get("keywords", [])
        print(f"DEBUG process_student_input: 检查关键词匹配，关键词: {keywords}")
        if self.check_keyword_match(user_input, keywords):
            next_stage = stage_info["next_stage"]
            next_stage_info = self.get_stage(next_stage) if next_stage is not None else None
            
            return {
                "success": True,
                "teacher_message": next_stage_info["teacher_message"] if next_stage_info else "",
                "next_stage": next_stage,
                "hint": next_stage_info.get("hint", "") if next_stage_info else "",
                "dialogue_progress": None
            }
        else:
            # 匹配失败，返回提示
            return {
                "success": False,
                "teacher_message": "",
                "next_stage": current_stage,
                "hint": stage_info.get("hint", "Please try again."),
                "dialogue_progress": dialogue_progress
            }
    
    def _process_dialogue_practice(self, user_input, dialogue_progress):
        """处理综合对话练习（阶段6）"""
        stage_info = self.get_stage(6)
        dialogue_sequence = stage_info["dialogue_sequence"]
        
        if dialogue_progress is None:
            dialogue_progress = 0
        
        # 检查当前对话步骤的期望回复
        if dialogue_progress < len(dialogue_sequence):
            current_dialogue = dialogue_sequence[dialogue_progress]
            expected_keywords = current_dialogue["expected"]
            
            if self.check_keyword_match(user_input, expected_keywords):
                # 匹配成功，进入下一步
                dialogue_progress += 1
                
                if dialogue_progress < len(dialogue_sequence):
                    # 还有下一步对话
                    next_dialogue = dialogue_sequence[dialogue_progress]
                    return {
                        "success": True,
                        "teacher_message": next_dialogue["teacher"],
                        "next_stage": 6,
                        "hint": f"Expected: {', '.join(next_dialogue['expected'])}",
                        "dialogue_progress": dialogue_progress
                    }
                else:
                    # 对话练习完成，进入课程结束阶段
                    stage_7_info = self.get_stage(7)
                    return {
                        "success": True,
                        "teacher_message": stage_7_info["teacher_message"],
                        "next_stage": 7,
                        "hint": "",
                        "dialogue_progress": None
                    }
            else:
                # 匹配失败
                return {
                    "success": False,
                    "teacher_message": "",
                    "next_stage": 6,
                    "hint": f"Try saying: {', '.join(expected_keywords)}",
                    "dialogue_progress": dialogue_progress
                }
        else:
            # 对话练习已完成，应该已经进入阶段7
            return {
                "success": False,
                "teacher_message": "",
                "next_stage": 6,
                "hint": "Dialogue practice completed. Please proceed to next stage.",
                "dialogue_progress": dialogue_progress
            }
    
    def get_initial_message(self):
        """获取初始欢迎消息"""
        stage_0 = self.get_stage(0)
        return stage_0["teacher_message"]


# 全局实例
demo_lesson_service = DemoLessonService()

