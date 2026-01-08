# demo/views.py
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User
import json
from chat.models import Conversation, Message
from chat.services.voice_service import VoiceService
from chat.services.digital_human import DigitalHumanService
from .services.demo_lesson_service import demo_lesson_service

# 初始化服务
voice_service = VoiceService()
digital_human = DigitalHumanService()


@csrf_exempt
@require_http_methods(["GET"])
@login_required
def start_demo_lesson(request):
    """启动演示课程"""
    try:
        # 创建演示会话
        conversation = Conversation.objects.create(
            user=request.user,
            title="🎓 中文学习演示课程",
            conversation_type="video_call"
        )
        
        # 初始化session状态
        request.session['demo_stage'] = 0
        request.session['demo_progress'] = None
        request.session['demo_conversation_id'] = conversation.id
        
        # 获取初始欢迎消息
        initial_message = demo_lesson_service.get_initial_message()
        
        # 生成TTS音频
        audio_url, audio_duration = voice_service.text_to_speech(
            initial_message, request.user
        )
        
        # 保存初始消息到数据库
        Message.objects.create(
            conversation=conversation,
            message_type="assistant",
            content=initial_message,
            audio_url=audio_url if audio_url != "browser_tts" else "",
            audio_duration=audio_duration
        )
        
        # 创建数字人视频房间
        room_config = digital_human.create_video_room(request.user.id)
        digital_human_config = digital_human.generate_digital_human_stream(
            initial_message, session_id=room_config["room_id"]
        )
        
        return JsonResponse({
            "success": True,
            "conversation_id": conversation.id,
            "teacher_message": initial_message,
            "audio_url": audio_url if audio_url != "browser_tts" else "",
            "audio_duration": audio_duration,
            "room_id": room_config["room_id"],
            "user_sig": room_config["user_sig"],
            "digital_human": digital_human_config,
            "stage": 0
        })
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })


@csrf_exempt
@require_http_methods(["POST"])
@login_required
def demo_lesson_response(request):
    """处理学生输入并返回教师回复"""
    try:
        data = json.loads(request.body)
        user_input = data.get("message", "").strip()
        student_audio_text = data.get("audio_text", "")  # 语音识别的文本
        
        # 优先使用语音识别结果，如果没有则使用文本输入
        student_message = student_audio_text if student_audio_text else user_input
        
        if not student_message:
            return JsonResponse({
                "success": False,
                "error": "Message cannot be empty"
            })
        
        # 获取当前状态
        current_stage = request.session.get('demo_stage', 0)
        dialogue_progress = request.session.get('demo_progress', None)
        conversation_id = request.session.get('demo_conversation_id')
        
        # 保存学生消息
        if conversation_id:
            try:
                conversation = Conversation.objects.get(
                    id=conversation_id, user=request.user
                )
                Message.objects.create(
                    conversation=conversation,
                    message_type="user",
                    content=student_message
                )
            except Conversation.DoesNotExist:
                pass
        
        # 处理学生输入
        print(f"DEBUG: 收到学生输入: '{student_message}', 当前阶段: {current_stage}")
        result = demo_lesson_service.process_student_input(
            student_message, current_stage, dialogue_progress
        )
        print(f"DEBUG: 处理结果: {result}")
        
        if result["success"]:
            # 匹配成功，进入下一阶段
            next_stage = result["next_stage"]
            teacher_message = result["teacher_message"]
            
            # 更新session状态
            request.session['demo_stage'] = next_stage
            request.session['demo_progress'] = result.get("dialogue_progress")
            
            # 生成TTS音频
            audio_url, audio_duration = voice_service.text_to_speech(
                teacher_message, request.user
            )
            
            # 保存教师回复
            if conversation_id:
                try:
                    conversation = Conversation.objects.get(
                        id=conversation_id, user=request.user
                    )
                    Message.objects.create(
                        conversation=conversation,
                        message_type="assistant",
                        content=teacher_message,
                        audio_url=audio_url if audio_url != "browser_tts" else "",
                        audio_duration=audio_duration
                    )
                except Conversation.DoesNotExist:
                    pass
            
            # 更新数字人状态
            digital_response = digital_human.process_user_input(
                teacher_message, session_id=None
            )
            
            return JsonResponse({
                "success": True,
                "teacher_message": teacher_message,
                "audio_url": audio_url if audio_url != "browser_tts" else "",
                "audio_duration": audio_duration,
                "stage": next_stage,
                "hint": result.get("hint", ""),
                "digital_human": digital_response.get("stream_config", {}),
                "digital_human_state": digital_response.get("digital_human_state", {})
            })
        else:
            # 匹配失败，返回提示
            print(f"DEBUG: 关键词匹配失败，用户输入: '{student_message}', 期望关键词: {result.get('hint', '')}")
            return JsonResponse({
                "success": False,
                "hint": result.get("hint", "Please try again."),
                "stage": current_stage,
                "teacher_message": ""  # 不返回教师消息，只显示提示
            })
    
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })


@csrf_exempt
@require_http_methods(["GET", "POST"])
@login_required
def demo_lesson_debug(request):
    """隐藏调试接口"""
    try:
        action = request.GET.get("action") or (json.loads(request.body).get("action") if request.method == "POST" else None)
        
        if action == "reset":
            # 重置状态
            request.session['demo_stage'] = 0
            request.session['demo_progress'] = None
            return JsonResponse({
                "success": True,
                "message": "State reset to initial stage",
                "stage": 0
            })
        
        elif action == "jump":
            # 跳转到指定阶段
            stage = int(request.GET.get("stage") or (json.loads(request.body).get("stage") if request.method == "POST" else 0))
            request.session['demo_stage'] = stage
            request.session['demo_progress'] = None
            
            stage_info = demo_lesson_service.get_stage(stage)
            return JsonResponse({
                "success": True,
                "message": f"Jumped to stage {stage}",
                "stage": stage,
                "stage_name": stage_info["name"] if stage_info else "Unknown",
                "teacher_message": stage_info["teacher_message"] if stage_info else ""
            })
        
        elif action == "status":
            # 查看当前状态
            current_stage = request.session.get('demo_stage', 0)
            dialogue_progress = request.session.get('demo_progress', None)
            conversation_id = request.session.get('demo_conversation_id')
            
            stage_info = demo_lesson_service.get_stage(current_stage)
            return JsonResponse({
                "success": True,
                "stage": current_stage,
                "stage_name": stage_info["name"] if stage_info else "Unknown",
                "dialogue_progress": dialogue_progress,
                "conversation_id": conversation_id
            })
        
        else:
            return JsonResponse({
                "success": False,
                "error": "Invalid action. Use: reset, jump, or status"
            })
    
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": str(e)
        })


def demo_lesson_page(request):
    """演示课程页面（自动登录）"""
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
                user = User.objects.get(username=default_username)
                user.set_password(default_password)
                user.save()
            except User.DoesNotExist:
                user = User.objects.create_user(
                    username=default_username, password=default_password
                )
            user = authenticate(
                request, username=default_username, password=default_password
            )
        
        # 登录用户
        if user:
            login(request, user)
    
    return render(request, "demo/lesson.html")
