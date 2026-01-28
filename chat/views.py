from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
import json
from django.conf import settings
from .models import Conversation, Message, VoiceSettings
from .services.voice_service import VoiceService
from .services.digital_human import DigitalHumanService
from .services.llm_service import create_chat_completion
from .services.interaction_service import InteractionService

# 初始化服务
voice_service = VoiceService()
digital_human = DigitalHumanService()


def register(request):
    """用户注册"""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            VoiceSettings.objects.create(user=user)
            login(request, user)
            return redirect("chat_home")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


def custom_logout(request):
    """注销"""
    logout(request)
    return redirect("login")


def chat_home_public(request):
    """公开访问的主页，自动登录默认用户"""
    # 检查用户是否已登录
    if not request.user.is_authenticated:
        default_username = "shaohui"
        default_password = "Sh521125"

        # 尝试认证
        user = authenticate(
            request, username=default_username, password=default_password
        )

        # 如果用户不存在，创建用户
        if not user:
            try:
                # 检查是否已经存在
                user = User.objects.get(username=default_username)
                # 更新密码
                user.set_password(default_password)
                user.save()
                print(f"✅ 已更新用户密码: {user.username}")
            except User.DoesNotExist:
                # 创建新用户
                user = User.objects.create_user(
                    username=default_username, password=default_password
                )
                print(f"✅ 已创建新用户: {user.username}")

            # 重新认证
            user = authenticate(
                request, username=default_username, password=default_password
            )

        # 登录用户
        if user:
            login(request, user)
            print(f"✅ 已自动登录用户: {user.username}")
        else:
            # 如果所有方法都失败，返回错误
            return JsonResponse(
                {"success": False, "error": "无法自动登录默认用户"}, status=500
            )

    # 调用原来的聊天主页逻辑
    return render_chat_home(request)


def render_chat_home(request):
    """实际的聊天主页渲染逻辑"""
    conversations = Conversation.objects.filter(user=request.user).order_by(
        "-updated_at"
    )
    if not conversations.exists():
        welcome_conversation = Conversation.objects.create(
            user=request.user, title="欢迎对话"
        )
        Message.objects.create(
            conversation=welcome_conversation,
            message_type="assistant",
            content="👋 您好！我是丽娃学伴。",
            audio_duration=0.0,
        )
        # 重新查询，让 conversations 始终是 QuerySet
        conversations = Conversation.objects.filter(user=request.user).order_by(
            "-updated_at"
        )

    conversation_id = request.GET.get("conversation_id")
    current_conversation, current_messages = None, []

    if conversation_id:
        try:
            current_conversation = Conversation.objects.get(
                id=conversation_id, user=request.user
            )
            current_messages = current_conversation.messages.all().order_by("timestamp")
        except Conversation.DoesNotExist:
            if conversations.exists():
                current_conversation = conversations.first()
                current_messages = current_conversation.messages.all().order_by(
                    "timestamp"
                )
    else:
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


# 保留原有的 chat_home 函数作为别名或内部使用
chat_home = chat_home_public


@require_http_methods(["GET"])
@login_required
def get_conversation(request, conversation_id):
    """获取特定会话的所有消息"""
    try:
        conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        messages_data = [
            {
                "content": m.content,
                "message_type": m.message_type,
                "timestamp": m.timestamp.isoformat(),
                "audio_url": m.audio_url,
                "audio_duration": m.audio_duration,  # 新增时长字段
            }
            for m in conversation.messages.all().order_by("timestamp")
        ]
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


@login_required
def chat_session(request, conversation_id):
    """会话页面"""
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
    """发送消息并获取AI回复"""
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id")
        message_content = data.get("message", "").strip()
        use_voice = data.get("use_voice", True)

        if not message_content:
            return JsonResponse({"success": False, "error": "消息不能为空"})

        # 获取或创建会话
        if conversation_id:
            conversation = Conversation.objects.get(
                id=conversation_id, user=request.user
            )
            if conversation.title == "新对话":
                conversation.title = message_content[:25] + (
                    "..." if len(message_content) > 25 else ""
                )
            conversation.updated_at = timezone.now()
            conversation.save()
        else:
            title = message_content[:25] + ("..." if len(message_content) > 25 else "")
            conversation = Conversation.objects.create(user=request.user, title=title)

        # 保存用户消息
        Message.objects.create(
            conversation=conversation, message_type="user", content=message_content
        )

        # AI回复
        ai_response = get_enhanced_ai_response(conversation, message_content)
        assistant_message = Message.objects.create(
            conversation=conversation, message_type="assistant", content=ai_response
        )

        response_data = {
            "success": True,
            "conversation_id": conversation.id,
            "conversation_title": conversation.title,
            "assistant_message": ai_response,
            "message_id": assistant_message.id,
            "audio_pending": use_voice,
        }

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
        return JsonResponse({"success": False, "error": str(e)})


def generate_voice_async(text, user_id, message_id):
    """异步生成语音并保存时长"""
    try:
        user = User.objects.get(id=user_id)
        message = Message.objects.get(id=message_id)
        audio_url, audio_duration = voice_service.text_to_speech(text, user)
        if audio_url and audio_url != "browser_tts":
            message.audio_url = audio_url
            message.audio_duration = audio_duration
            message.save()
    except Exception as e:
        print(f"异步语音失败: {e}")


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def text_to_speech(request):
    """文本转语音接口"""
    try:
        data = json.loads(request.body)
        text = data.get("text", "")
        if not text:
            return JsonResponse({"success": False, "error": "文本不能为空"})
        audio_url, audio_duration = voice_service.text_to_speech(text, request.user)
        if audio_url and audio_url != "browser_tts":
            return JsonResponse(
                {
                    "success": True,
                    "audio_url": audio_url,
                    "audio_duration": audio_duration,
                }
            )
        else:
            return JsonResponse({"success": False, "error": "生成失败"})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def create_new_chat(request):
    """创建新对话"""
    try:
        conversation = Conversation.objects.create(user=request.user, title="新对话")
        Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content="👋 您好！我是丽娃学伴，开始我们的新对话吧！",
            audio_duration=0.0,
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


def get_enhanced_ai_response(conversation, user_message, max_history_rounds=12):
    try:
        messages = [
            {
                "role": "system",
                "content": (
                    """严格按照下面剧本，输出丽娃学伴冒号后的内容 学生：你好，我在上海虹桥机场，想去华东师范大学。 丽娃学伴：你好，欢迎你。你现在在虹桥机场对吗？ 学生：对的，我来自新加坡，中文不太好。 丽娃学伴：没关系，我会慢慢说。你去哪个学院？ 学生：我是国际交流学院的学生。 丽娃学伴：好的，在中山北路校区。 学生：我想坐地铁去，可以吗？ 丽娃学伴：可以，很方便。 学生：请问要坐哪条线？ 丽娃学伴：先坐2号线，到中山公园。 学生：然后呢？ 丽娃学伴：换3号线，到金沙江路，走几分钟就到。"""
                ),
            }
        ]

        # 获取历史消息
        history_qs = conversation.messages.filter(
            message_type__in=["user", "assistant"]
        ).order_by("timestamp")

        # ✅ 修复：转换为列表再负索引切片
        history_list = list(history_qs)

        if len(history_list) > max_history_rounds * 2:
            history_list = history_list[-max_history_rounds * 2 :]

        # 转成 LLM messages
        for msg in history_list:
            role = "user" if msg.message_type == "user" else "assistant"
            messages.append({"role": role, "content": msg.content})

        messages.append({"role": "user", "content": user_message})

        response = create_chat_completion(
            model="glm-4",
            messages=messages,
            temperature=0.8,
            top_p=0.9,
            max_tokens=100,
        )

        try:
            return response.choices[0].message.content
        except Exception:
            try:
                return response["choices"][0]["message"]["content"]
            except Exception:
                return str(response)

    except Exception as e:
        print("LLM 调用失败:", e)
        return "抱歉，我刚刚走神了一下，可以再说一遍吗？"


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def start_digital_human_video_call(request):
    """启动数字人视频通话"""
    try:
        room_config = digital_human.create_video_room(request.user.id)
        welcome_message = "您好！我是您的丽娃学伴，很高兴为您服务。"
        digital_human_config = digital_human.generate_digital_human_stream(
            welcome_message, session_id=room_config["room_id"]
        )
        conversation = Conversation.objects.create(
            user=request.user, title="🎥 数字人视频通话"
        )
        Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content="🎥 数字人视频通话已启动！",
            audio_duration=0.0,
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
    """数字人通话响应"""
    try:
        data = json.loads(request.body)
        user_message = data.get("message", "")
        session_id = data.get("session_id", "")
        conversation_id = data.get("conversation_id", "")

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

        ai_response = get_enhanced_ai_response(conversation, user_message)
        audio_url, audio_duration = voice_service.text_to_speech(
            ai_response, request.user
        )
        digital_response = digital_human.process_user_input(
            ai_response, session_id=session_id
        )

        if conversation_id and digital_response["success"]:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                Message.objects.create(
                    conversation=conversation,
                    message_type="assistant",
                    content=ai_response,
                    audio_url=audio_url,
                    audio_duration=audio_duration,
                )
            except Conversation.DoesNotExist:
                pass

        return JsonResponse(
            {
                "success": digital_response["success"],
                "response": ai_response,
                "audio_url": audio_url,
                "audio_duration": audio_duration,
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
    """结束数字人通话"""
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id", "")
        stop_result = digital_human.stop_video_stream()
        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                Message.objects.create(
                    conversation=conversation,
                    message_type="assistant",
                    content="📞 视频通话已结束。",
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


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def generate_audio_api(request):
    """生成Live2D音频"""
    try:
        data = json.loads(request.body)
        text = data.get("text", "").strip()
        if not text:
            return JsonResponse({"success": False, "error": "文本不能为空"})
        audio_url, audio_duration = voice_service.text_to_speech(text, request.user)
        if audio_url:
            return JsonResponse(
                {
                    "success": True,
                    "audio_url": audio_url,
                    "audio_duration": audio_duration,
                    "text": text,
                }
            )
        else:
            return JsonResponse({"success": False, "error": "生成失败"})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def delete_conversation(request):
    """删除会话"""
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id")
        if not conversation_id:
            return JsonResponse({"success": False, "error": "ID不能为空"})
        conversation = get_object_or_404(
            Conversation, id=conversation_id, user=request.user
        )
        conversation.delete()
        return JsonResponse({"success": True, "message": "删除成功"})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})


# ========== 新增：双语字幕API ==========


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def generate_subtitles_api(request):
    """
    独立字幕生成API
    不依赖现有业务逻辑，完全旁路处理
    """
    try:
        data = json.loads(request.body)
        chinese_text = data.get("text", "")
        audio_duration = data.get("audio_duration", 0)

        if not chinese_text:
            return JsonResponse(
                {
                    "success": False,
                    "error": "文本不能为空",
                    "subtitles": {
                        "full_chinese": "",
                        "full_english": "",
                        "segments": [],
                    },
                }
            )

        # 使用独立的字幕服务
        try:
            from .services.subtitles_service import get_subtitle_service

            subtitle_service = get_subtitle_service()
            subtitles = subtitle_service.generate_subtitles(
                chinese_text, audio_duration
            )

            return JsonResponse(
                {"success": True, "subtitles": subtitles, "message": "字幕生成成功"}
            )
        except ImportError:
            # 如果字幕服务不可用，返回降级数据
            return JsonResponse(
                {
                    "success": True,
                    "subtitles": {
                        "full_chinese": chinese_text,
                        "full_english": "",
                        "segments": [
                            {
                                "chinese": chinese_text,
                                "english": "",
                                "start_time": 0,
                                "duration": max(3, min(8, len(chinese_text) / 10)),
                            }
                        ],
                    },
                    "message": "字幕服务未启用，仅显示中文",
                }
            )

    except json.JSONDecodeError:
        return JsonResponse(
            {
                "success": False,
                "error": "无效的JSON数据",
                "subtitles": {"full_chinese": "", "full_english": "", "segments": []},
            }
        )
    except Exception as e:
        return JsonResponse(
            {
                "success": False,
                "error": f"字幕生成失败: {str(e)}",
                "subtitles": {"full_chinese": "", "full_english": "", "segments": []},
            }
        )


# ========== 新增：交互特效触发API ==========
@csrf_exempt
@require_http_methods(["POST"])
def trigger_interaction_effect(request):
    """
    触发前端交互特效的中转接口

    接收LLM输出的4种信号：鲜花、鼓掌、对号、不交互
    返回特效配置信息，驱动前端显示相应特效

    请求体示例：
    {
        "signal": "flower",  // 或 "clap", "check", "none"
        "count": 10          // 可选，特效数量，默认10
    }
    """
    try:
        data = json.loads(request.body)
        signal = data.get("signal", "").strip()
        count = data.get("count", 10)

        if not signal:
            return JsonResponse({
                "success": False,
                "error": "必须提供signal参数"
            })

        # 验证信号
        if not InteractionService.validate_signal(signal):
            return JsonResponse({
                "success": False,
                "error": f"无效的信号类型: {signal}。支持的信号: flower, clap, check, none"
            })

        # 触发特效
        result = InteractionService.trigger_effect(signal, count)

        return JsonResponse({
            "success": True,
            "data": result
        })

    except json.JSONDecodeError:
        return JsonResponse({
            "success": False,
            "error": "无效的JSON格式"
        })
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": f"特效触发失败: {str(e)}"
        })
