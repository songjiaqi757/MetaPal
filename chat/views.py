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
import os
import zhipuai
from django.conf import settings
from django.conf import settings

api_key = settings.ZHIPU_API_KEY


# 添加类型导入来解决Pylance错误
from typing import List, Optional, Any
from django.db.models import QuerySet
from django.contrib.auth.models import User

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
            # 如果标题是"新对话"，更新为第一条用户消息
            if conversation.title == "新对话" and message_content:
                new_title = (
                    message_content[:25] + "..."
                    if len(message_content) > 25
                    else message_content
                )
                conversation.title = new_title
                print(f"🔄 更新对话标题: {new_title}")
            conversation.updated_at = timezone.now()
            conversation.save()
        else:
            # 新对话：使用第一条消息作为标题
            title = (
                message_content[:25] + "..."
                if len(message_content) > 25
                else message_content
            )
            conversation = Conversation.objects.create(user=request.user, title=title)
            print(f"📝 创建新对话，标题: {title}")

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
            "conversation_title": conversation.title,  # 返回更新后的标题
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


import zhipuai
from django.conf import settings


def get_enhanced_ai_response(user_message):
    """用智谱 AI 大模型生成回复"""
    try:
        # 初始化
        client = zhipuai.ZhipuAI(api_key=settings.ZHIPU_API_KEY)

        # 调用智谱 AI Chat接口
        response = client.chat.completions.create(
            model="glm-4",  # 可换成 "glm-4-air" 更快但稍微弱一点
            messages=[
                {
                    "role": "system",
                    "content": "你是一个友好、幽默的数字学伴AI助手，用温暖亲切的口吻回答我的问题。",
                },
                {"role": "user", "content": user_message},
            ],
            temperature=0.8,
            top_p=0.9,
        )

        # 正确取结果
        ai_reply = response.choices[0].message.content
        return ai_reply

    except Exception as e:
        print(f"❌ 智谱AI调用失败: {e}")
        return "抱歉，我暂时无法获取信息，请稍后再试。"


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

        # 🔥 关键：生成TTS音频
        audio_url = voice_service.text_to_speech(ai_response, request.user)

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
                    audio_url=audio_url,  # 🔥 保存音频URL
                )
            except Conversation.DoesNotExist:
                pass

        return JsonResponse(
            {
                "success": digital_response["success"],
                "response": ai_response,
                "audio_url": audio_url,  # 🔥 返回音频URL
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
