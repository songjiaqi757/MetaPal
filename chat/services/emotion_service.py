from collections import Counter, deque
import os
from pathlib import Path
import threading

from django.conf import settings

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")


EMOTION_VAD = {
    "happy": {"valence": 0.8, "arousal": 0.6, "dominance": 0.6},
    "surprise": {"valence": 0.3, "arousal": 0.8, "dominance": 0.4},
    "neutral": {"valence": 0.0, "arousal": 0.2, "dominance": 0.5},
    "sad": {"valence": -0.6, "arousal": 0.3, "dominance": 0.3},
    "angry": {"valence": -0.7, "arousal": 0.8, "dominance": 0.7},
    "fear": {"valence": -0.7, "arousal": 0.7, "dominance": 0.2},
    "disgust": {"valence": -0.6, "arousal": 0.5, "dominance": 0.4},
}


class EmotionService:
    """
    Real-time facial emotion service used by the video-call frame API.

    The browser sends one JPEG frame every few seconds. This service detects the
    largest face, classifies it with the local ViT model, smooths the result, and
    returns emotion plus simple VAD/engagement signals for the decision layer.
    """

    def __init__(self, smooth_window=5, surprise_threshold=0.6, frame_skip=1):
        import cv2
        import torch
        from transformers import AutoModelForImageClassification, ViTImageProcessor

        self.cv2 = cv2
        self.torch = torch
        self.ViTImageProcessor = ViTImageProcessor
        self.AutoModelForImageClassification = AutoModelForImageClassification

        self.surprise_threshold = surprise_threshold
        self.frame_skip = max(1, frame_skip)
        self.frame_count = 0
        self.emotion_history = deque(maxlen=smooth_window)
        self.last_result = {
            "emotion": "neutral",
            "confidence": 0.0,
            "engagement": 0.0,
            "has_face": False,
            **EMOTION_VAD["neutral"],
        }

        self.face_detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        model_path = self._resolve_model_path()
        print(f"Loading emotion model from: {model_path}")
        self.processor = ViTImageProcessor.from_pretrained(str(model_path))
        self.model = AutoModelForImageClassification.from_pretrained(str(model_path))
        self.model.eval()
        self.id2label = self.model.config.id2label
        print("Emotion model loaded successfully")

    def _resolve_model_path(self):
        configured = getattr(settings, "EMOTION_MODEL_PATH", None)
        candidates = []
        if configured:
            candidates.append(Path(configured))
        candidates.append(Path(settings.BASE_DIR) / "emotion-recognition" / "model")
        candidates.append(Path("F:/数字学伴/LiwaPal-main/emotion-recognition/model"))

        for candidate in candidates:
            if (
                candidate.exists()
                and (candidate / "config.json").exists()
                and (candidate / "model.safetensors").exists()
            ):
                return candidate

        raise FileNotFoundError(
            "Emotion model not found. Copy the model folder to "
            "E:\\MetaPal\\emotion-recognition\\model or set EMOTION_MODEL_PATH."
        )

    def _smooth_emotion(self, emotion):
        self.emotion_history.append(emotion)
        return Counter(self.emotion_history).most_common(1)[0][0]

    def _compute_engagement(self, emotion, confidence, has_face):
        if not has_face:
            return 0.0
        score = 0.45
        if emotion in {"happy", "surprise"} and confidence > 0.4:
            score += 0.3
        if confidence > 0.8:
            score += 0.2
        if emotion in {"sad", "fear"} and confidence > 0.5:
            score -= 0.15
        return round(max(0.0, min(score, 1.0)), 2)

    def _predict_face(self, face_img_bgr):
        import torch.nn.functional as F
        from PIL import Image

        image_rgb = self.cv2.cvtColor(face_img_bgr, self.cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(image_rgb)
        inputs = self.processor(images=pil_image, return_tensors="pt")

        with self.torch.no_grad():
            outputs = self.model(**inputs)

        probabilities = F.softmax(outputs.logits, dim=-1)
        top_probability, top_index = probabilities.max(dim=-1)
        emotion = self.id2label[top_index.item()].lower()
        return emotion, top_probability.item()

    def analyze_frame(self, frame):
        if frame is None:
            return self.last_result

        self.frame_count += 1
        if self.frame_count % self.frame_skip != 0:
            return self.last_result

        gray = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.1, 4)

        if len(faces) == 0:
            self.last_result = {
                "emotion": "neutral",
                "confidence": 0.0,
                "engagement": 0.0,
                "has_face": False,
                **EMOTION_VAD["neutral"],
            }
            return self.last_result

        x, y, width, height = max(faces, key=lambda face: face[2] * face[3])
        if width < 30 or height < 30:
            return self.last_result

        face_img = frame[y : y + height, x : x + width]
        raw_emotion, confidence = self._predict_face(face_img)

        if raw_emotion == "surprise" and confidence < self.surprise_threshold:
            raw_emotion = "neutral"

        emotion = self._smooth_emotion(raw_emotion)
        vad = EMOTION_VAD.get(emotion, EMOTION_VAD["neutral"])
        self.last_result = {
            "emotion": emotion,
            "confidence": round(confidence, 2),
            "engagement": self._compute_engagement(emotion, confidence, True),
            "has_face": True,
            "face_box": {
                "x": int(x),
                "y": int(y),
                "width": int(width),
                "height": int(height),
            },
            **vad,
        }
        return self.last_result

    def analyze_emotion(self, frame):
        return self.analyze_frame(frame)


_emotion_service_instance = None
_emotion_service_lock = threading.Lock()


def get_emotion_service():
    global _emotion_service_instance
    if _emotion_service_instance is None:
        with _emotion_service_lock:
            if _emotion_service_instance is None:
                _emotion_service_instance = EmotionService()
    return _emotion_service_instance
