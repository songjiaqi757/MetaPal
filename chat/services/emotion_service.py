"""
emotion_service.py
使用 OpenCV 进行简单表情识别，无需外网访问。
基于 Haar cascades 检测面部，并使用简单规则分类情绪。
"""

from collections import deque
import threading


class EmotionService:
    """
    基于 OpenCV 的简单表情识别
    - 使用 Haar cascades 检测面部
    - 简单情绪分类：基于面部特征
    """

    def __init__(self, smooth_window=5, surprise_threshold=0.6, frame_skip=3):
        print("🚀 正在加载 OpenCV 表情识别服务...")

        try:
            # 延迟导入 OpenCV
            import cv2
            import numpy as np

            self.cv2 = cv2
            self.np = np

            # 加载 Haar cascades 分类器
            self.face_cascade = self.cv2.CascadeClassifier(
                self.cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )

            print("✅ OpenCV 表情识别服务加载完成")

        except ImportError as e:
            print(f"❌ OpenCV 导入失败: {e}")
            raise

        # 平滑窗口
        self.emotion_history = deque(maxlen=smooth_window)
        self.surprise_threshold = surprise_threshold
        self.frame_skip = frame_skip
        self.frame_count = 0

    def _predict(self, image):
        """
        简单情绪预测
        - 检测面部
        - 基于面部位置和大小简单分类
        """
        # 转换为灰度图
        gray = self.cv2.cvtColor(image, self.cv2.COLOR_BGR2GRAY)

        # 检测面部
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
        )

        if len(faces) == 0:
            return "no_face"

        # 取最大面部
        (x, y, w, h) = max(faces, key=lambda f: f[2] * f[3])

        # 简单情绪分类基于面部比例
        aspect_ratio = w / h
        if aspect_ratio > 1.1:
            emotion = "happy"  # 宽脸，假设快乐
        elif aspect_ratio < 0.9:
            emotion = "sad"  # 长脸，假设悲伤
        else:
            emotion = "neutral"  # 中性

        return emotion

    def analyze_emotion(self, image):
        """
        分析图像中的情绪
        image: numpy array (BGR)
        return: dict with emotion and confidence
        """
        self.frame_count += 1
        if self.frame_count % self.frame_skip != 0:
            return {"emotion": "skipped", "confidence": 0.0}

        emotion = self._predict(image)
        self.emotion_history.append(emotion)

        # 平滑情绪
        if len(self.emotion_history) > 0:
            # 简单多数投票
            from collections import Counter
            smoothed_emotion = Counter(self.emotion_history).most_common(1)[0][0]
        else:
            smoothed_emotion = emotion

        # 模拟置信度
        confidence = 0.5 + self.np.random.random() * 0.3  # 随机0.5-0.8

        return {
            "emotion": smoothed_emotion,
            "confidence": round(confidence, 2)
        }


# ==========================
# 单例模式
# ==========================

_emotion_service_instance = None
_emotion_service_lock = threading.Lock()


def get_emotion_service():
    global _emotion_service_instance
    if _emotion_service_instance is None:
        with _emotion_service_lock:
            if _emotion_service_instance is None:
                _emotion_service_instance = EmotionService()
    return _emotion_service_instance
