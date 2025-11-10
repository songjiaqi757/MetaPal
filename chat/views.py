from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.utils import timezone  # 添加这个导入
from django.contrib.auth.forms import UserCreationForm
import json
import random
from datetime import datetime
from .models import Conversation, Message, VoiceSettings
from .services.voice_service import VoiceService
from .services.digital_human import DigitalHumanService
from django.shortcuts import render, redirect, get_object_or_404

# 初始化服务
voice_service = VoiceService()
digital_human = DigitalHumanService()


def register(request):
    """用户注册"""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # 创建用户的语音设置
            VoiceSettings.objects.create(user=user)
            login(request, user)
            return redirect("chat_home")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


def custom_logout(request):
    """自定义注销视图"""
    logout(request)
    return redirect("login")


@require_http_methods(["GET"])
@login_required
def get_conversation(request, conversation_id):
    """获取特定对话的消息 - 确保正确返回历史"""
    try:
        conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        messages = conversation.messages.all().order_by("timestamp")

        messages_data = []
        for message in messages:
            messages_data.append(
                {
                    "content": message.content,
                    "message_type": message.message_type,
                    "timestamp": message.timestamp.isoformat(),
                    "audio_url": message.audio_url,  # 确保包含音频URL
                }
            )

        print(f"📤 返回对话 {conversation_id} 的 {len(messages_data)} 条消息")

        return JsonResponse(
            {
                "success": True,
                "conversation_id": conversation.id,
                "conversation_title": conversation.title,
                "messages": messages_data,
            }
        )

    except Conversation.DoesNotExist:
        return JsonResponse({"success": False, "error": "对话不存在"})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@login_required
def chat_session(request, conversation_id):
    """具体聊天会话"""
    try:
        conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        messages = conversation.messages.all()

        return render(
            request,
            "chat/chat_session.html",
            {"conversation": conversation, "messages": messages},
        )
    except Conversation.DoesNotExist:
        return redirect("chat_home")


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def send_message(request):
    """发送消息并获取回复 - 修复版"""
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id")
        message_content = data.get("message", "").strip()
        use_voice = data.get("use_voice", True)

        if not message_content:
            return JsonResponse({"success": False, "error": "消息内容不能为空"})

        # 获取或创建会话
        if conversation_id:
            conversation = Conversation.objects.get(
                id=conversation_id, user=request.user
            )
            # 现有对话：只更新更新时间，不修改标题
            conversation.updated_at = timezone.now()
            conversation.save()
        else:
            # 新对话：使用第一条消息的前几个字作为标题
            title = (
                message_content[:20] + "..."
                if len(message_content) > 20
                else message_content
            )
            conversation = Conversation.objects.create(user=request.user, title=title)

        # 保存用户消息
        user_message = Message.objects.create(
            conversation=conversation, message_type="user", content=message_content
        )
        print(f"💾 保存用户消息: {message_content[:50]}...")

        # 获取AI回复
        ai_response = get_enhanced_ai_response(message_content)
        print(f"🤖 AI回复: {ai_response[:50]}...")

        # 保存助手回复（先不包含音频URL）
        assistant_message = Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content=ai_response,
        )
        print(f"💾 保存助手消息: {ai_response[:50]}...")

        # 立即返回响应
        response_data = {
            "success": True,
            "conversation_id": conversation.id,
            "conversation_title": conversation.title,  # 返回固定标题
            "assistant_message": ai_response,
            "message_id": assistant_message.id,
            "audio_pending": use_voice,
        }

        # 异步生成语音（如果启用）
        if use_voice:
            import threading

            thread = threading.Thread(
                target=generate_voice_async,
                args=(ai_response, request.user.id, assistant_message.id),
            )
            thread.daemon = True
            thread.start()

        return JsonResponse(response_data)

    except Exception as e:
        print(f"❌ 发送消息错误: {e}")
        return JsonResponse({"success": False, "error": str(e)})


def generate_voice_async(text, user_id, message_id):
    """异步生成语音 - 不阻塞主响应"""
    from django.contrib.auth.models import User
    from .models import Message

    try:
        user = User.objects.get(id=user_id)
        message = Message.objects.get(id=message_id)

        print(f"🔊 异步生成语音: {text[:50]}...")
        audio_url = voice_service.text_to_speech(text, user)

        if audio_url and audio_url != "browser_tts":
            # 更新消息的音频URL
            message.audio_url = audio_url
            message.save()
            print(f"✅ 语音生成完成: {audio_url}")
        else:
            print("🔊 使用浏览器TTS，无需保存URL")

    except Exception as e:
        print(f"❌ 异步语音生成失败: {e}")


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def text_to_speech(request):
    """文本转语音"""
    try:
        data = json.loads(request.body)
        text = data.get("text", "")

        if not text:
            return JsonResponse({"success": False, "error": "文本内容不能为空"})

        audio_url = voice_service.text_to_speech(text, request.user)

        if audio_url:
            return JsonResponse({"success": True, "audio_url": audio_url})
        else:
            return JsonResponse({"success": False, "error": "语音生成失败"})

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def create_new_chat(request):
    """创建新对话"""
    try:
        conversation = Conversation.objects.create(user=request.user, title="新对话")

        # 添加欢迎消息
        Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content="👋 您好！我是数字学伴，开始我们的新对话吧！",
        )

        return JsonResponse(
            {
                "success": True,
                "conversation_id": conversation.id,
                "redirect_url": f"/chat/{conversation.id}/",
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


def get_enhanced_ai_response(user_message):
    """增强版AI回复逻辑"""
    user_message_lower = user_message.lower()

    # 定义丰富的回复库
    response_patterns = {
        "greeting": [
            "👋 您好！我是数字学伴智能助手，很高兴为您服务！",
            "😊 您好！有什么我可以帮助您的吗？",
            "🤖 您好！我是您的AI助手，随时为您提供帮助。",
        ],
        "thanks": [
            "🙏 不客气！很高兴能帮助您。",
            "😄 这是我的荣幸！有任何问题随时问我。",
            "👍 不用谢！继续为您服务是我的快乐。",
        ],
        "name": [
            "🤖 我是数字学伴智能助手，您可以叫我小E！",
            "🎯 我是专为帮助您而设计的数字学伴助手。",
            "💫 我是数字学伴，您的智能学习伙伴！",
        ],
        "time": [
            f"🕒 现在是 {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}",
            f"📅 当前时间是 {datetime.now().strftime('%H:%M:%S')}，日期是 {datetime.now().strftime('%Y年%m月%d日')}",
            f"⏰ 现在是 {datetime.now().strftime('%H点%M分%S秒')}",
        ],
        "weather": [
            "🌤️ 我目前无法获取实时天气，但建议您查看专业天气应用。",
            "📱 天气查询功能正在开发中，敬请期待！",
            "🔮 虽然我不能查天气，但我可以陪您聊天解闷！",
        ],
        "function": [
            "🎯 我目前支持：\n• 智能文字对话\n• 语音回复生成\n• 多轮对话记忆\n• 会话管理\n\n更多功能开发中！",
            "🚀 当前功能：\n• 问答对话\n• 语音合成\n• 历史记录\n\n未来会加入：图像识别、文件处理等！",
            "💡 我是基础版数字学伴，已具备核心对话能力，更多高级功能即将上线！",
        ],
        "joke": [
            "😄 为什么程序员总是分不清万圣节和圣诞节？\n因为 Oct 31 == Dec 25！",
            "🤣 我最近在学习人类幽默，但这个笑话怎么样：\n为什么AI不需要喝水？\n因为它们只喝数据！",
            "🎭 尝试讲个笑话：\n如果AI有感情，那最伤人的话可能是：'你的算法需要优化'",
        ],
        "help": [
            "💬 您可以问我：\n• 日常问题\n• 学习知识\n• 聊天解闷\n• 时间查询\n• 功能说明\n\n试试看吧！",
            "🔍 我能帮您：\n• 回答问题\n• 提供信息\n• 聊天陪伴\n• 语音对话\n\n有什么具体想了解的吗？",
            "📚 使用提示：\n• 直接提问获取答案\n• 点击麦克风尝试语音\n• 查看历史对话记录\n• 创建新对话主题",
        ],
    }

    # 关键词匹配
    if any(
        word in user_message_lower for word in ["你好", "您好", "hello", "hi", "嗨"]
    ):
        return random.choice(response_patterns["greeting"])
    elif any(word in user_message_lower for word in ["谢谢", "感谢", "thank"]):
        return random.choice(response_patterns["thanks"])
    elif any(word in user_message_lower for word in ["叫什么", "名字", "谁", "你是谁"]):
        return random.choice(response_patterns["name"])
    elif any(word in user_message_lower for word in ["时间", "几点", "现在"]):
        return random.choice(response_patterns["time"])
    elif any(word in user_message_lower for word in ["天气", "下雨", "温度"]):
        return random.choice(response_patterns["weather"])
    elif any(word in user_message_lower for word in ["功能", "能做", "会什么", "能力"]):
        return random.choice(response_patterns["function"])
    elif any(word in user_message_lower for word in ["笑话", "搞笑", "幽默"]):
        return random.choice(response_patterns["joke"])
    elif any(word in user_message_lower for word in ["帮助", "怎么用", "使用"]):
        return random.choice(response_patterns["help"])
    elif any(word in user_message_lower for word in ["python", "编程", "代码"]):
        return "🐍 Python是个很棒的编程语言！我正在用Django框架运行呢。您想了解Python的什么方面？"
    elif any(word in user_message_lower for word in ["django", "框架"]):
        return "🚀 Django是优秀的Python Web框架！我现在就在Django上运行。它提供了强大的ORM和模板系统。"
    elif any(word in user_message_lower for word in ["语音", "声音", "说话"]):
        return "🎵 语音功能已启用！我的回复会自动转换为语音播放。您也可以点击消息旁边的播放按钮重复收听。"

    # 默认回复 - 更丰富的回应
    default_responses = [
        f'🤔 您问的是："{user_message}"\n\n这是一个有趣的话题！虽然我还在学习中，但我会尽力为您提供有用的信息。',
        f'💭 关于"{user_message}"，我目前的理解还有限，但很愿意和您一起探讨这个话题。',
        f'🔍 您提到了"{user_message}"，这是我正在学习的内容。您能再多告诉我一些相关的信息吗？',
        f'📖 "{user_message}" - 这个话题很有意思！我正在不断学习更新知识库。',
        f'🎯 收到您的问题："{user_message}"\n我会认真思考并给您回复，请稍等片刻...',
    ]

    return random.choice(default_responses)


# chat/views.py - 添加以下视图


# def start_digital_human_call(request):
#     """启动数字人视频通话"""
#     if not request.user.is_authenticated:
#         return JsonResponse({"error": "请先登录"}, status=401)

#     try:
#         # 创建TRTC房间
#         room_config = trtc_bridge.create_video_room(request.user.id)

#         # 启动数字人服务
#         digital_human_config = digital_human_service.generate_digital_human_stream(
#             "您好！我是您的数字学伴，很高兴为您服务。",
#             session_id=room_config["room_id"],
#         )

#         return JsonResponse(
#             {
#                 "success": True,
#                 "room_id": room_config["room_id"],
#                 "user_sig": room_config["user_sig"],
#                 "digital_human": digital_human_config,
#             }
#         )

#     except Exception as e:
#         return JsonResponse({"error": str(e)}, status=500)


# def digital_human_response(request):
#     """数字人实时响应"""
#     if not request.user.is_authenticated:
#         return JsonResponse({"error": "请先登录"}, status=401)

#     try:
#         data = json.loads(request.body)
#         user_message = data.get("message", "")
#         session_id = data.get("session_id", "")

#         # 这里集成您的AI对话逻辑
#         ai_response = "这是数字人的回复"  # 替换为实际AI回复

#         # 生成数字人视频流响应
#         digital_response = digital_human_service.generate_digital_human_stream(
#             ai_response, session_id=session_id
#         )

#         return JsonResponse(
#             {
#                 "success": True,
#                 "response": ai_response,
#                 "digital_human": digital_response,
#             }
#         )

#     except Exception as e:
#         return JsonResponse({"error": str(e)}, status=500)
# ==================== 数字人视频通话功能 ====================


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def start_digital_human_video_call(request):
    """启动数字人视频通话 - 修复版本"""
    try:
        # 创建TRTC房间
        room_config = digital_human.create_video_room(request.user.id)

        # 启动数字人服务
        welcome_message = "您好！我是您的数字学伴，很高兴为您服务。"
        digital_human_config = digital_human.generate_digital_human_stream(
            welcome_message, session_id=room_config["room_id"]
        )

        # 修复：创建会话时不使用 conversation_type 参数
        conversation = Conversation.objects.create(
            user=request.user, title="🎥 数字人视频通话"
        )

        # 添加欢迎消息
        Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content="🎥 数字人视频通话已启动！您现在可以与数字学伴进行面对面的交流了。",
        )

        return JsonResponse(
            {
                "success": True,
                "room_id": room_config["room_id"],
                "user_sig": room_config["user_sig"],
                "digital_human": digital_human_config,
                "conversation_id": conversation.id,
                "digital_human_state": digital_human.get_digital_human_state(),
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})

    """启动数字人视频通话"""
    try:
        # 创建TRTC房间
        room_config = digital_human.create_video_room(request.user.id)

        # 启动数字人服务
        welcome_message = "您好！我是您的数字学伴，很高兴为您服务。"
        digital_human_config = digital_human.generate_digital_human_stream(
            welcome_message, session_id=room_config["room_id"]
        )

        # 创建专门的视频通话会话
        conversation = Conversation.objects.create(
            user=request.user, title="数字人视频通话"
        )

        # 添加欢迎消息
        Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content="🎥 数字人视频通话已启动！您现在可以与数字学伴进行面对面的交流了。",
        )

        return JsonResponse(
            {
                "success": True,
                "room_id": room_config["room_id"],
                "user_sig": room_config["user_sig"],
                "digital_human": digital_human_config,
                "conversation_id": conversation.id,
                "digital_human_state": digital_human.get_digital_human_state(),
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def digital_human_video_response(request):
    """数字人视频通话中的实时响应"""
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "")
        session_id = data.get("session_id", "")
        conversation_id = data.get("conversation_id", "")

        # 保存用户消息
        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                Message.objects.create(
                    conversation=conversation, message_type="user", content=user_message
                )
            except Conversation.DoesNotExist:
                pass

        # 使用您原有的AI回复逻辑
        ai_response = get_enhanced_ai_response(user_message)

        # 处理数字人响应
        digital_response = digital_human.process_user_input(
            ai_response, session_id=session_id
        )

        # 保存AI回复
        if conversation_id and digital_response["success"]:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                Message.objects.create(
                    conversation=conversation,
                    message_type="assistant",
                    content=ai_response,
                )
            except Conversation.DoesNotExist:
                pass

        return JsonResponse(
            {
                "success": digital_response["success"],
                "response": ai_response,
                "digital_human": digital_response["stream_config"],
                "digital_human_state": digital_response["digital_human_state"],
                "conversation_id": conversation_id,
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def end_digital_human_call(request):
    """结束数字人视频通话"""
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id", "")

        # 停止数字人视频流
        stop_result = digital_human.stop_video_stream()

        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                Message.objects.create(
                    conversation=conversation,
                    message_type="assistant",
                    content="📞 视频通话已结束。感谢您与数字学伴交流！",
                )
            except Conversation.DoesNotExist:
                pass

        return JsonResponse(
            {
                "success": True,
                "message": "视频通话已结束",
                "digital_human_state": digital_human.get_digital_human_state(),
                "stop_result": stop_result,
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["GET"])
@login_required
def get_digital_human_status(request):
    """获取数字人状态"""
    try:
        return JsonResponse(
            {
                "success": True,
                "digital_human_state": digital_human.get_digital_human_state(),
                "video_call_status": digital_human.get_video_call_status(),
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


# ==================== Live2D 数字人音频生成 API ====================


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def generate_audio_api(request):
    """Live2D 数字人音频生成 API"""
    try:
        data = json.loads(request.body)
        text = data.get("text", "").strip()
        voice_param = data.get("voice", "zh-CN-XiaoxiaoNeural")  # 重命名参数避免冲突

        if not text:
            return JsonResponse({"success": False, "error": "文本内容不能为空"})

        # 生成音频文件
        audio_url = voice_service.text_to_speech(text, request.user)

        if audio_url:
            return JsonResponse({"success": True, "audio_url": audio_url, "text": text})
        else:
            return JsonResponse({"success": False, "error": "音频文件生成失败"})

    except Exception as e:
        print(f"音频生成API错误: {str(e)}")
        return JsonResponse({"success": False, "error": f"服务器错误: {str(e)}"})


# 添加对话删除功能
@csrf_exempt
@require_http_methods(["POST"])
@login_required
def delete_conversation(request):
    """删除对话"""
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id")

        if not conversation_id:
            return JsonResponse({"success": False, "error": "对话ID不能为空"})

        conversation = get_object_or_404(
            Conversation, id=conversation_id, user=request.user
        )

        # 删除对话（由于设置了 CASCADE，关联的消息也会自动删除）
        conversation.delete()

        return JsonResponse({"success": True, "message": "对话删除成功"})

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


# 修改 chat_home 视图，支持通过URL参数加载特定对话
@login_required
def chat_home(request):
    """聊天主页面 - 修复版"""
    conversations = Conversation.objects.filter(user=request.user).order_by(
        "-updated_at"
    )

    # 如果没有会话，创建一个欢迎会话
    if not conversations.exists():
        welcome_conversation = Conversation.objects.create(
            user=request.user, title="欢迎对话"
        )
        Message.objects.create(
            conversation=welcome_conversation,
            message_type="assistant",
            content="👋 您好！我是数字学伴智能助手，很高兴为您服务。您可以问我任何问题，我会尽力回答！",
        )
        conversations = [welcome_conversation]
        print("✅ 创建欢迎对话")

    # 获取要加载的对话ID
    conversation_id = request.GET.get("conversation_id")
    current_conversation = None
    current_messages = []

    if conversation_id:
        try:
            current_conversation = Conversation.objects.get(
                id=conversation_id, user=request.user
            )
            current_messages = current_conversation.messages.all().order_by("timestamp")
            print(f"📖 加载对话 {conversation_id}，消息数: {current_messages.count()}")
        except Conversation.DoesNotExist:
            print(f"❌ 对话不存在: {conversation_id}")
            # 如果指定的对话不存在，使用第一个对话
            if conversations:
                current_conversation = conversations.first()
                current_messages = current_conversation.messages.all().order_by(
                    "timestamp"
                )
    else:
        # 默认使用最新的对话
        current_conversation = conversations.first()
        if current_conversation:
            current_messages = current_conversation.messages.all().order_by("timestamp")

    return render(
        request,
        "chat/home.html",
        {
            "conversations": conversations,
            "current_conversation": current_conversation,
            "current_messages": current_messages,
        },
    )
