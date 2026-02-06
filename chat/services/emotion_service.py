"""
emotion_service.py
延迟导入重量级依赖（torch / transformers / cv2 / PIL / numpy），
以避免 Django 在启动时因缺少这些库而崩溃。
"""

from collections import deque


class EmotionService:
    """
    基于 Vision Transformer (ViT) 的高精度表情识别
    - 模型: HardlyHumans/Facial-expression-detection
    - 架构: ViT (Vision Transformer)
    - 修复: 强制指定 ViTImageProcessor 解决配置报错问题
    """

    def __init__(self, smooth_window=5, surprise_threshold=0.6, frame_skip=3):
        model_id = "HardlyHumans/Facial-expression-detection"
        print(f"🚀 正在加载 ViT 模型: {model_id} ...")
        print("💡 第一次运行会自动下载约 300MB+ 模型文件，请耐心等待...")

        try:
            # 延迟导入重量级库，避免在模块导入时触发 ImportError
            import cv2
            import numpy as np
            import torch

            # 关键修改：直接导入 ViTImageProcessor，不再使用 AutoImageProcessor
            from transformers import ViTImageProcessor, AutoModelForImageClassification
            from PIL import Image
            import torch.nn.functional as F

            # 绑定到实例，方法里通过 self. 前缀访问
            self.cv2 = cv2
            self.np = np
            self.torch = torch
            self.ViTImageProcessor = ViTImageProcessor
            self.AutoModelForImageClassification = AutoModelForImageClassification
            self.Image = Image
            self.F = F

            # 1. 加载预处理器 (强制指定 ViTImageProcessor)
            self.processor = self.ViTImageProcessor.from_pretrained(model_id)

            # 2. 加载模型
            self.model = self.AutoModelForImageClassification.from_pretrained(model_id)

            # 3. 标签映射
            self.id2label = self.model.config.id2label

            # 设为评估模式
            self.model.eval()

            print("✅ ViT 模型加载完成")
        except Exception as e:
            print(f"❌ 模型加载失败: {e}")
            print("如果依然报错，请尝试: pip install --upgrade transformers")
            raise e

        # 参数配置
        self.surprise_threshold = surprise_threshold
        self.frame_skip = frame_skip
        self.frame_count = 0
        self.emotion_buffer = deque(maxlen=smooth_window)

        # 人脸检测器
        try:
            self.face_detector = self.cv2.CascadeClassifier(
                self.cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            )
        except Exception:
            self.face_detector = None

    # ==========================
    # 内部逻辑
    # ==========================

    def _smooth_emotion(self, emotion):
        self.emotion_buffer.append(emotion)
        return max(set(self.emotion_buffer), key=self.emotion_buffer.count)

    def _compute_engagement(self, emotion, conf, has_face):
        if not has_face:
            return 0.0
        score = 0.5

        # 积极情绪或惊讶通常代表高投入
        # 注意: 此模型标签通常是全小写，如 'happy'
        if emotion in ["happy", "surprise"] and conf > 0.4:
            score += 0.3

        if conf > 0.8:
            score += 0.2

        return round(min(score, 1.0), 2)

    def _predict(self, face_img_bgr):
        """ViT 推理核心"""
        # 1. OpenCV(BGR) -> PIL(RGB)
        img_rgb = self.cv2.cvtColor(face_img_bgr, self.cv2.COLOR_BGR2RGB)
        pil_img = self.Image.fromarray(img_rgb)

        # 2. 预处理
        inputs = self.processor(images=pil_img, return_tensors="pt")

        # 3. 推理
        with self.torch.no_grad():
            outputs = self.model(**inputs)

        # 4. Softmax
        logits = outputs.logits
        probs = self.F.softmax(logits, dim=-1)

        # 5. 解析结果
        top_prob, top_idx = probs.max(dim=-1)

        conf = top_prob.item()
        label_idx = top_idx.item()
        emotion = self.id2label[label_idx]

        return emotion, conf

    # ==========================
    # 对外接口
    # ==========================

    def analyze_frame(self, frame):
        if frame is None:
            return None

        self.frame_count += 1
        if self.frame_count % self.frame_skip != 0:
            return None

        # 1. 人脸检测
        try:
            gray = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2GRAY)
            faces = (
                self.face_detector.detectMultiScale(gray, 1.1, 4)
                if self.face_detector
                else []
            )
        except Exception:
            faces = []

        if len(faces) == 0:
            return {
                "emotion": "neutral",
                "confidence": 0.0,
                "engagement": 0.0,
                "has_face": False,
            }

        # 2. 取最大人脸
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        x, y, w, h = faces[0]

        if w < 30 or h < 30:
            return {
                "emotion": "neutral",
                "confidence": 0.0,
                "engagement": 0.0,
                "has_face": False,
            }

        # 3. 抠图
        face_img = frame[y : y + h, x : x + w]

        # 4. ViT 推理
        try:
            raw_emotion, conf = self._predict(face_img)

            # Surprise 抑制
            if raw_emotion == "surprise" and conf < self.surprise_threshold:
                raw_emotion = "neutral"

            # 5. 平滑与结算
            final_emotion = self._smooth_emotion(raw_emotion)
            engagement = self._compute_engagement(final_emotion, conf, True)

            return {
                "emotion": final_emotion,
                "confidence": round(conf, 2),
                "engagement": engagement,
                "has_face": True,
            }

        except Exception as e:
            print(f"推理错误: {e}")
            return None


# 单例访问器，避免在每次请求时重复加载模型
_emotion_service_instance = None


def get_emotion_service(**kwargs):
    """
    返回单例 `EmotionService` 实例。
    可传入 EmotionService 的构造参数（首次创建时生效）。
    """
    global _emotion_service_instance
    if _emotion_service_instance is None:
        _emotion_service_instance = EmotionService(**kwargs)
    return _emotion_service_instance
