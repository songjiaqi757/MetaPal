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
import logging
from django.conf import settings
import base64
import io

# 注意：cv2/numpy/PIL 等在情感服务内部延迟导入，避免在 Django 启动时出错

logger = logging.getLogger(__name__)
from .models import Conversation, Message, VoiceSettings
from .services.voice_service import VoiceService
from .services.digital_human import DigitalHumanService
from .services.llm_service import create_chat_completion
from .services.interaction_service import InteractionService
from .services.ise_service import IseService
from strategy_decider import decide_teaching_strategy
from .services.emotion_service import get_emotion_service
from .services.emotion_state import (
    get_emotion_state_snapshot_path,
    get_latest_emotion_state,
    update_emotion_state,
)
from .services.rag_service import rag_service

# 初始化服务
voice_service = VoiceService()
digital_human = DigitalHumanService()
ise_service = IseService()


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
            content="👋 您好！我是数智学伴。",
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

        # AI回复 - 集成决策引擎
        ai_response, decision = get_enhanced_ai_response(
            conversation,
            message_content,
            asr_data=None,  # 暂时使用默认值，后续可从语音评测获取
            user_emotion="neutral",  # 暂时使用默认值，后续可从情感识别获取
        )
        print(
            f"🎯 决策结果: strategy={decision.strategy}, effect_signal={decision.effect_signal}"
        )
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
            # expose decision so frontend can act on effect_signal/strategy
            "decision": {
                "strategy": decision.strategy,
                "ui_effect": decision.ui_effect,
                "avatar_action": decision.avatar_action,
                "system_instruction": decision.system_instruction,
                "correction_level": decision.correction_level,
                "effect_signal": decision.effect_signal,
            },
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
            content="👋 您好！我是数智学伴，开始我们的新对话吧！",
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


def _get_latest_ise_assessment(conversation):
    if not conversation:
        return None

    message = (
        conversation.messages.filter(
            message_type="user",
            ise_total_score__isnull=False,
        )
        .order_by("-timestamp")
        .first()
    )
    if not message:
        return None

    assessment = {
        "total_score": message.ise_total_score,
        "is_rejected": message.ise_is_rejected,
        "source_message_id": message.id,
    }
    score_fields = {
        "accuracy_score": message.ise_accuracy_score,
        "fluency_score": message.ise_fluency_score,
        "integrity_score": message.ise_integrity_score,
        "phone_score": message.ise_phone_score,
        "tone_score": message.ise_tone_score,
        "emotion_score": message.ise_emotion_score,
    }
    for key, value in score_fields.items():
        if value is not None:
            assessment[key] = value

    return assessment


def _get_latest_emotion_for_strategy(user_id, conversation_id=None):
    emotion_state = get_latest_emotion_state(
        user_id=user_id,
        conversation_id=conversation_id,
    )
    if not emotion_state:
        return "neutral", None

    return emotion_state.get("emotion") or "neutral", emotion_state


def _decision_payload(decision):
    return {
        "strategy": decision.strategy,
        "ui_effect": decision.ui_effect,
        "avatar_action": decision.avatar_action,
        "system_instruction": decision.system_instruction,
        "correction_level": decision.correction_level,
        "effect_signal": decision.effect_signal,
    }


def get_enhanced_ai_response(
    conversation,
    user_message,
    max_history_rounds=12,
    asr_data=None,
    user_emotion="neutral",
    content_eval=None,
    decision=None,
):
    """
    获取增强的AI回复，集成决策引擎

    Args:
        conversation: 会话对象
        user_message: 用户消息
        max_history_rounds: 最大历史轮数
        asr_data: ASR评测数据 (可选)
        user_emotion: 用户情感 (可选)

    Returns:
        tuple: (ai_response_str, InteractionDecision)
    """
    try:
        # 获取教学策略决策
        decision = decision or decide_teaching_strategy(
            asr_data=asr_data or {},
            user_emotion=user_emotion,
            content_eval=content_eval,
        )

        # 使用决策引擎生成的system_instruction
        messages = [
            {
                "role": "system",
                "content": decision.system_instruction,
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

        # 在调用 LLM 前注入 RAG 上下文（MVP：内置词汇知识）
        try:
            rag_filters = {"hsk_level": None}
            retrieved_items = rag_service.retrieve(
                user_message, filters=rag_filters, top_k=3
            )
            rag_context = rag_service.build_context(retrieved_items)
            messages.append(
                {
                    "role": "system",
                    "content": (
                        "你是一位中文学习辅导老师。请优先使用下面提供的词汇、语法、搭配知识辅助回答。"
                        "如果知识不足，请明确说明并给出稳妥建议。\n\n"
                        f"{rag_context}"
                    ),
                }
            )
        except Exception as rag_error:
            logger.warning("RAG retrieve failed: %s", rag_error)

        messages.append({"role": "user", "content": user_message})

        response = create_chat_completion(
            model="glm-4",
            messages=messages,
            temperature=0.8,
            top_p=0.9,
            max_tokens=100,
        )

        try:
            ai_response = response.choices[0].message.content

            # 后端仍可选地触发一次特效（用于日志/服务器端演示）
            if decision.effect_signal != "none":
                try:
                    effect_result = InteractionService.trigger_effect(
                        decision.effect_signal
                    )
                    print(f"触发特效: {decision.effect_signal}, 结果: {effect_result}")
                except Exception as e:
                    print(f"特效触发失败: {e}")

            return ai_response, decision
        except Exception:
            try:
                return response["choices"][0]["message"]["content"], decision
            except Exception:
                return str(response), decision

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
        welcome_message = "您好！我是您的数智学伴，很高兴为您服务。"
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

        conversation = None
        user_message_obj = None
        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                user_message_obj = Message.objects.create(
                    conversation=conversation, message_type="user", content=user_message
                )
            except Conversation.DoesNotExist:
                pass

        if conversation is None:
            return JsonResponse(
                {"success": False, "error": "conversation_id is invalid"},
                status=400,
            )

        conversation_id_int = conversation.id
        user_emotion, emotion_state = _get_latest_emotion_for_strategy(
            request.user.id,
            conversation_id_int,
        )
        ise_assessment = _get_latest_ise_assessment(conversation)
        decision = decide_teaching_strategy(
            asr_data=ise_assessment or {},
            user_emotion=user_emotion,
            content_eval=None,
        )
        ai_response, decision = get_enhanced_ai_response(
            conversation,
            user_message,
            asr_data=ise_assessment,
            user_emotion=user_emotion,
            decision=decision,
        )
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
                "message_id": (
                    user_message_obj.id if user_message_obj else None
                ),  # 返回用户消息ID用于ISE评测
                "decision": _decision_payload(decision),
                "strategy_context": {
                    "emotion_state": emotion_state,
                    "ise_assessment": ise_assessment,
                },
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
def analyze_frame(request):
    """
    接收前端上传的单帧图片（base64），调用 EmotionService 进行分析，
    再调用决策引擎 `decide_teaching_strategy` 返回决策结果。

    请求体示例:
    {
        "image": "data:image/jpeg;base64,/9j/4AAQSk...",
        "asr_data": { ... },       # 可选
        "content_eval": { ... },   # 可选
        "conversation_id": 123     # 可选，保存结果到会话
    }
    """
    try:
        data = json.loads(request.body)
        image_b64 = data.get("image")
        asr_data = data.get("asr_data", {}) or {}
        content_eval = data.get("content_eval", None)
        conversation_id = data.get("conversation_id", None)
        if conversation_id is not None:
            try:
                conversation_id = int(conversation_id)
            except (TypeError, ValueError):
                conversation_id = None

        if not image_b64:
            return JsonResponse(
                {"success": False, "error": "image不能为空"}, status=400
            )

        # 支持 data URL 前缀
        if isinstance(image_b64, str) and image_b64.startswith("data:"):
            image_b64 = image_b64.split(",", 1)[1]

        img_bytes = base64.b64decode(image_b64)
        # 延迟导入图像处理依赖，若环境缺少则返回清晰错误
        try:
            from PIL import Image
            import cv2
            import numpy as np
        except Exception as e:
            return JsonResponse(
                {"success": False, "error": f"图像处理依赖缺失: {e}"}, status=500
            )

        pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        frame = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

        emotion_service = get_emotion_service()
        result = emotion_service.analyze_emotion(frame)

        if not result:
            return JsonResponse(
                {"success": False, "error": "情感分析失败或跳帧"}, status=500
            )

        emotion = result.get("emotion", "neutral")
        emotion_state = update_emotion_state(
            user_id=request.user.id,
            conversation_id=conversation_id,
            emotion_result=result,
            source="video_frame",
        )

        # 调用决策引擎
        # 原本会将检测到的情感写入对话历史作为系统消息，
        # 但这会污染真正的交流记录。默认不保存。
        # 如需调试，可在 settings 中开启 `SAVE_EMOTION_LOGS`。
        if conversation_id and getattr(settings, "SAVE_EMOTION_LOGS", False):
            try:
                conv = Conversation.objects.get(id=conversation_id, user=request.user)
                Message.objects.create(
                    conversation=conv,
                    message_type="system",
                    content=f"[Emotion] {emotion} (conf={result.get('confidence')})",
                )
            except Exception:
                pass

        response = {
            "success": True,
            "emotion_result": result,
            "emotion_state": emotion_state,
            "decision": None,
        }

        return JsonResponse(response)

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "无效的JSON数据"}, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
@login_required
def latest_emotion_state(request):
    """Return the latest standardized emotion output for downstream modules."""
    conversation_id = request.GET.get("conversation_id")
    if conversation_id:
        try:
            conversation_id = int(conversation_id)
        except ValueError:
            return JsonResponse(
                {"success": False, "error": "conversation_id must be an integer"},
                status=400,
            )
    else:
        conversation_id = None

    state = get_latest_emotion_state(
        user_id=request.user.id,
        conversation_id=conversation_id,
    )
    return JsonResponse(
        {
            "success": True,
            "emotion_state": state,
            "snapshot_path": get_emotion_state_snapshot_path(),
        }
    )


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
            return JsonResponse({"success": False, "error": "必须提供signal参数"})

        # 验证信号
        if not InteractionService.validate_signal(signal):
            return JsonResponse(
                {
                    "success": False,
                    "error": f"无效的信号类型: {signal}。支持的信号: flower, clap, check, none",
                }
            )

        # 触发特效
        result = InteractionService.trigger_effect(signal, count)

        return JsonResponse({"success": True, "data": result})

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "无效的JSON格式"})
    except Exception as e:
        return JsonResponse({"success": False, "error": f"特效触发失败: {str(e)}"})


# ========== 新增：讯飞ISE语音评测API ==========


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def get_ise_auth_token(request):
    """
    获取讯飞ISE认证token
    前端使用此token连接讯飞ISE WebSocket进行语音评测
    """
    try:
        data = json.loads(request.body)
        text = data.get("text", "")  # 评测文本（可选）

        auth_info = ise_service.generate_auth_token(text)

        if not auth_info:
            return JsonResponse({"success": False, "error": "ISE服务未配置或认证失败"})

        return JsonResponse(
            {
                "success": True,
                "app_id": auth_info["app_id"],
                "ws_url": auth_info["ws_url"],
                "auth_url": auth_info["auth_url"],
                "params": auth_info["params"],
            }
        )
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "无效的JSON数据"})
    except Exception as e:
        logger.error(f"获取ISE认证token失败: {e}")
        return JsonResponse({"success": False, "error": f"获取认证token失败: {str(e)}"})


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def save_ise_result(request):
    """
    保存ISE评测结果到数据库
    前端在获得ISE评测结果后调用此接口保存
    """
    try:
        data = json.loads(request.body)
        conversation_id = data.get("conversation_id")
        message_id = data.get("message_id")
        ise_result_xml = data.get("ise_result_xml", "")  # XML格式的评测结果
        audio_text = data.get("audio_text", "")  # 评测的文本内容

        if not conversation_id or not message_id:
            return JsonResponse(
                {"success": False, "error": "conversation_id和message_id不能为空"}
            )

        # 解析ISE XML结果
        parsed_result = None
        if ise_result_xml:
            parsed_result = ise_service.parse_ise_xml_result(ise_result_xml)

        # 获取消息对象
        try:
            conversation = Conversation.objects.get(
                id=conversation_id, user=request.user
            )

            # 如果提供了message_id，直接使用；否则通过文本匹配查找
            if message_id:
                message = Message.objects.get(id=message_id, conversation=conversation)
            else:
                # 通过文本匹配查找最近的消息
                if audio_text:
                    message = (
                        Message.objects.filter(
                            conversation=conversation,
                            message_type="user",
                            content=audio_text,
                        )
                        .order_by("-timestamp")
                        .first()
                    )

                    if not message:
                        return JsonResponse(
                            {"success": False, "error": "未找到匹配的消息"}
                        )
                else:
                    return JsonResponse(
                        {
                            "success": False,
                            "error": "message_id和audio_text不能同时为空",
                        }
                    )
        except (Conversation.DoesNotExist, Message.DoesNotExist):
            return JsonResponse({"success": False, "error": "对话或消息不存在"})

        # 更新消息的ISE评测结果
        if parsed_result:
            message.ise_total_score = parsed_result.get("total_score")
            message.ise_accuracy_score = parsed_result.get("accuracy_score")
            message.ise_fluency_score = parsed_result.get("fluency_score")
            message.ise_integrity_score = parsed_result.get("integrity_score")
            message.ise_emotion_score = parsed_result.get("emotion_score")
            message.ise_phone_score = parsed_result.get("phone_score")
            message.ise_tone_score = parsed_result.get("tone_score")
            message.ise_audio_duration = parsed_result.get("time_len")
            message.ise_is_rejected = parsed_result.get("is_rejected", False)
            message.ise_result_xml = parsed_result.get("raw_xml", ise_result_xml)
            message.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": "ISE评测结果已保存",
                    "scores": {
                        "total_score": parsed_result.get("total_score"),
                        "accuracy_score": parsed_result.get("accuracy_score"),
                        "fluency_score": parsed_result.get("fluency_score"),
                        "integrity_score": parsed_result.get("integrity_score"),
                    },
                }
            )
        else:
            # 即使解析失败，也保存原始XML
            message.ise_result_xml = ise_result_xml
            message.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": "ISE评测结果已保存（原始XML）",
                    "warning": "XML解析失败，仅保存原始数据",
                }
            )

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "无效的JSON数据"})
    except Exception as e:
        logger.error(f"保存ISE评测结果失败: {e}")
        return JsonResponse({"success": False, "error": f"保存失败: {str(e)}"})
