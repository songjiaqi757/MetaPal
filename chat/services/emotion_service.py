from collections import Counter, deque
import importlib.util
import os
from pathlib import Path
import threading

from django.conf import settings

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")


EMOTION_VAD = {
    "happy": {"valence": 0.8, "arousal": 0.6, "dominance": 0.6},
    "surprise": {"valence": 0.3, "arousal": 0.8, "dominance": 0.4},
    "confused": {"valence": -0.2, "arousal": 0.55, "dominance": 0.35},
    "neutral": {"valence": 0.0, "arousal": 0.2, "dominance": 0.5},
    "sad": {"valence": -0.6, "arousal": 0.3, "dominance": 0.3},
    "angry": {"valence": -0.7, "arousal": 0.8, "dominance": 0.7},
    "fear": {"valence": -0.7, "arousal": 0.7, "dominance": 0.2},
    "disgust": {"valence": -0.6, "arousal": 0.5, "dominance": 0.4},
}


class EmotionServiceUnavailable(RuntimeError):
    """Raised when no emotion backend can be initialized."""

    def __init__(self, message, diagnostics=None):
        super().__init__(message)
        self.diagnostics = diagnostics or {}


def _module_available(module_name):
    return importlib.util.find_spec(module_name) is not None


def _model_candidate(path, required_files=None):
    required_files = required_files or []
    required_status = {
        filename: (path / filename).exists() for filename in required_files
    }
    return {
        "path": str(path),
        "exists": path.exists(),
        "required_files": required_status,
        "usable": path.exists() and all(required_status.values()),
    }


def _mediapipe_model_candidates():
    configured = getattr(settings, "MEDIAPIPE_FACE_LANDMARKER_PATH", None)
    candidates = []
    if configured:
        candidates.append(Path(configured))
    candidates.append(
        Path(settings.BASE_DIR)
        / "emotion-recognition"
        / "mediapipe"
        / "face_landmarker.task"
    )
    return candidates


def _vit_model_candidates():
    configured = getattr(settings, "EMOTION_MODEL_PATH", None)
    candidates = []
    if configured:
        candidates.append(Path(configured))
    candidates.append(Path(settings.BASE_DIR) / "emotion-recognition" / "model")
    return candidates


class EmotionService:
    """
    Real-time facial emotion service used by the video-call frame API.

    Preferred backend:
    - MediaPipe Face Landmarker blendshapes + lightweight rule classifier.

    Fallback backend:
    - Local ViT expression classifier, if MediaPipe cannot be initialized.
    """

    def __init__(self, smooth_window=5, surprise_threshold=0.6, frame_skip=1):
        import cv2

        self.cv2 = cv2
        self.surprise_threshold = surprise_threshold
        self.frame_skip = max(1, frame_skip)
        self.frame_count = 0
        self.emotion_history = deque(maxlen=smooth_window)
        self.backend = None
        self.last_result = self._empty_result("neutral")

        try:
            self._init_mediapipe()
            self.backend = "mediapipe_blendshape_rules"
            print("Emotion service loaded with MediaPipe blendshape backend")
        except Exception as exc:
            mediapipe_error = str(exc)
            print(f"MediaPipe emotion backend unavailable: {mediapipe_error}")
            try:
                self._init_vit()
                self.backend = "vit_expression_classifier"
                print("Emotion service loaded with ViT fallback backend")
            except Exception as vit_exc:
                vit_error = str(vit_exc)
                raise RuntimeError(
                    "Emotion service unavailable. "
                    f"MediaPipe error: {mediapipe_error}; ViT error: {vit_error}"
                ) from vit_exc

    def _empty_result(self, emotion, has_face=False):
        learning_state = "calm" if has_face else "distracted"
        return {
            "emotion": emotion,
            "confidence": 0.0,
            "learning_state": learning_state,
            "learning_confidence": 0.75 if not has_face else 0.0,
            "engagement": 0.0,
            "has_face": has_face,
            "backend": self.backend,
            "rationale": "no face detected" if not has_face else "",
            "learning_rationale": "未检测到有效人脸，判断为走神或离开画面。" if not has_face else "",
            "features": {},
            "top_blendshapes": [],
            **EMOTION_VAD.get(emotion, EMOTION_VAD["neutral"]),
        }

    def _init_mediapipe(self):
        import atexit
        import mediapipe as mp
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision

        model_path = self._resolve_mediapipe_model_path()
        self.model_path = str(model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=str(model_path)),
            output_face_blendshapes=True,
            output_facial_transformation_matrixes=False,
            num_faces=1,
            running_mode=vision.RunningMode.IMAGE,
        )
        self.mp = mp
        self.mp_vision = vision
        self.face_landmarker = vision.FaceLandmarker.create_from_options(options)
        atexit.register(self.close)

    def close(self):
        detector = getattr(self, "face_landmarker", None)
        if detector is not None:
            try:
                detector.close()
            except Exception:
                pass
            self.face_landmarker = None

    def _init_vit(self):
        import torch
        from transformers import AutoModelForImageClassification, ViTImageProcessor

        self.torch = torch
        self.ViTImageProcessor = ViTImageProcessor
        self.AutoModelForImageClassification = AutoModelForImageClassification

        self.face_detector = self.cv2.CascadeClassifier(
            self.cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        model_path = self._resolve_vit_model_path()
        self.model_path = str(model_path)
        print(f"Loading fallback ViT emotion model from: {model_path}")
        self.processor = ViTImageProcessor.from_pretrained(str(model_path))
        self.model = AutoModelForImageClassification.from_pretrained(str(model_path))
        self.model.eval()
        self.id2label = self.model.config.id2label

    def _resolve_mediapipe_model_path(self):
        for candidate in _mediapipe_model_candidates():
            if candidate.exists():
                return candidate

        raise FileNotFoundError(
            "MediaPipe face_landmarker.task not found. Download it to "
            f"{Path(settings.BASE_DIR) / 'emotion-recognition' / 'mediapipe' / 'face_landmarker.task'} "
            "or set MEDIAPIPE_FACE_LANDMARKER_PATH."
        )

    def _resolve_vit_model_path(self):
        for candidate in _vit_model_candidates():
            if (
                candidate.exists()
                and (candidate / "config.json").exists()
                and (candidate / "model.safetensors").exists()
            ):
                return candidate

        raise FileNotFoundError(
            "Fallback ViT emotion model not found. Copy the model folder to "
            f"{Path(settings.BASE_DIR) / 'emotion-recognition' / 'model'} "
            "or set EMOTION_MODEL_PATH."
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
        if emotion == "confused" and confidence > 0.45:
            score += 0.05
        if confidence > 0.8:
            score += 0.15
        if emotion in {"sad", "fear"} and confidence > 0.5:
            score -= 0.15
        return round(max(0.0, min(score, 1.0)), 2)

    def _score(self, scores, name):
        return float(scores.get(name, 0.0))

    def _avg(self, scores, *names):
        if not names:
            return 0.0
        return sum(self._score(scores, name) for name in names) / len(names)

    def _classify_blendshapes(self, scores):
        smile = self._avg(scores, "mouthSmileLeft", "mouthSmileRight")
        frown = self._avg(scores, "mouthFrownLeft", "mouthFrownRight")
        brow_down = self._avg(scores, "browDownLeft", "browDownRight")
        brow_inner_up = self._score(scores, "browInnerUp")
        eye_squint = self._avg(scores, "eyeSquintLeft", "eyeSquintRight")
        eye_wide = self._avg(scores, "eyeWideLeft", "eyeWideRight")
        jaw_open = self._score(scores, "jawOpen")
        mouth_press = self._avg(scores, "mouthPressLeft", "mouthPressRight")
        mouth_lower_down = self._avg(scores, "mouthLowerDownLeft", "mouthLowerDownRight")
        smile_left = self._score(scores, "mouthSmileLeft")
        smile_right = self._score(scores, "mouthSmileRight")
        smile_asymmetry = abs(smile_left - smile_right)
        mouth_pucker = self._score(scores, "mouthPucker")
        mouth_stretch = self._avg(scores, "mouthStretchLeft", "mouthStretchRight")
        brow_outer_up = self._avg(scores, "browOuterUpLeft", "browOuterUpRight")
        eye_look_up = self._avg(scores, "eyeLookUpLeft", "eyeLookUpRight")
        eye_look_down = self._avg(scores, "eyeLookDownLeft", "eyeLookDownRight")

        features = {
            "mouthSmile": round(smile, 3),
            "mouthSmileLeft": round(smile_left, 3),
            "mouthSmileRight": round(smile_right, 3),
            "mouthSmileAsymmetry": round(smile_asymmetry, 3),
            "mouthFrown": round(frown, 3),
            "mouthPucker": round(mouth_pucker, 3),
            "mouthStretch": round(mouth_stretch, 3),
            "browDown": round(brow_down, 3),
            "browInnerUp": round(brow_inner_up, 3),
            "browOuterUp": round(brow_outer_up, 3),
            "eyeSquint": round(eye_squint, 3),
            "eyeWide": round(eye_wide, 3),
            "eyeLookUp": round(eye_look_up, 3),
            "eyeLookDown": round(eye_look_down, 3),
            "jawOpen": round(jaw_open, 3),
            "mouthPress": round(mouth_press, 3),
            "mouthLowerDown": round(mouth_lower_down, 3),
        }

        is_clear_smile = smile > 0.28 and brow_down < 0.45
        is_subtle_smile = (
            smile > 0.18
            and max(smile_left, smile_right) > 0.28
            and brow_down < 0.5
            and frown < 0.15
            and mouth_press < 0.2
        )
        is_smiling_eye_pattern = smile > 0.16 and eye_squint > 0.18 and brow_down < 0.42
        is_low_score_smile = (
            smile > 0.02
            and eye_squint > 0.22
            and brow_down < 0.12
            and frown < 0.03
            and mouth_press < 0.11
            and jaw_open < 0.08
        )
        is_stretched_smile = (
            smile > 0.005
            and mouth_stretch > 0.18
            and eye_squint > 0.22
            and brow_down < 0.12
            and frown < 0.03
            and mouth_press < 0.11
            and jaw_open < 0.1
        )
        is_brow_smile = (
            brow_inner_up > 0.5
            and eye_squint > 0.22
            and mouth_pucker < 0.2
            and frown < 0.01
            and brow_down < 0.02
            and jaw_open < 0.2
            and mouth_press < 0.11
        )

        if (
            is_clear_smile
            or is_subtle_smile
            or is_smiling_eye_pattern
            or is_low_score_smile
            or is_stretched_smile
            or is_brow_smile
        ):
            emotion = "happy"
            if (is_low_score_smile or is_stretched_smile or is_brow_smile) and not (
                is_clear_smile or is_subtle_smile or is_smiling_eye_pattern
            ):
                confidence = min(0.72, 0.46 + eye_squint * 0.35 + smile * 0.8)
                rationale = "嘴角上扬分数较低，但眼部有笑意或嘴部横向拉伸，且无皱眉和嘴角下撇，判断为轻微积极/微笑状态。"
            else:
                confidence = min(
                    0.95,
                    0.5 + smile * 0.65 + max(smile_left, smile_right) * 0.15,
                )
                rationale = "嘴角上扬明显，眉头没有明显下压，判断为积极/愉快状态。"
        elif (
            (jaw_open > 0.38 and mouth_pucker > 0.45 and mouth_lower_down < 0.12)
            or (jaw_open > 0.22 and mouth_pucker > 0.55)
            or (jaw_open > 0.4 and brow_inner_up > 0.6 and eye_wide < 0.12)
        ):
            emotion = "surprise"
            confidence = min(0.9, 0.45 + jaw_open * 0.25 + mouth_pucker * 0.2)
            rationale = "下颌张开且嘴部明显收拢，眉部上扬，判断为惊讶或突然反应。"
        elif (
            jaw_open > 0.5
            and mouth_lower_down > 0.18
            and mouth_pucker < 0.45
            and (eye_wide > 0.12 or eye_look_up > 0.18)
        ):
            emotion = "fear"
            confidence = min(0.86, 0.42 + jaw_open * 0.28 + brow_inner_up * 0.16)
            rationale = "下颌明显张开、嘴部下拉，并伴随睁眼或上视，判断为害怕或紧张状态。"
        elif (
            jaw_open > 0.08
            and eye_squint > 0.28
            and eye_wide < 0.08
            and (frown > 0.008 or mouth_lower_down > 0.08 or jaw_open > 0.45)
        ):
            emotion = "disgust"
            confidence = min(0.85, 0.42 + eye_squint * 0.25 + jaw_open * 0.25 + mouth_pucker * 0.1)
            rationale = "眼部收紧、嘴部张开或收拢，并伴随嘴部低落信号，判断为厌恶或抗拒状态。"
        elif (
            jaw_open < 0.04
            and smile < 0.03
            and frown < 0.005
            and mouth_press < 0.006
            and mouth_lower_down < 0.006
            and eye_look_up < 0.06
            and eye_squint < 0.31
            and mouth_pucker > 0.6
        ):
            emotion = "neutral"
            confidence = 0.58
            rationale = "嘴部虽有收拢信号，但其他嘴部和眼部特征平稳，判断为中性状态。"
        elif (
            jaw_open < 0.12
            and smile < 0.03
            and (
                (brow_inner_up > 0.3 and frown > 0.05)
                or (
                    0.18 < mouth_pucker < 0.75
                    and 0.28 < brow_inner_up < 0.58
                    and eye_look_down > 0.16
                    and eye_look_up < 0.17
                    and brow_outer_up < 0.58
                )
            )
        ):
            emotion = "sad"
            confidence = min(0.85, 0.45 + brow_inner_up * 0.35 + frown * 0.2)
            rationale = "内眉上扬且嘴角缺少上扬，判断为低落或需要鼓励。"
        elif (
            jaw_open < 0.25
            and smile < 0.03
            and mouth_pucker > 0.12
            and eye_squint > 0.24
            and brow_inner_up < 0.58
            and brow_outer_up < 0.37
            and eye_look_down < 0.14
            and eye_look_up > 0.14
        ):
            emotion = "angry"
            confidence = min(0.82, 0.4 + mouth_pucker * 0.2 + eye_squint * 0.25 + eye_look_up * 0.25)
            rationale = "眼部收紧、嘴部收拢且视线上抬，判断为生气或挫败状态。"
        elif (
            jaw_open < 0.05
            and smile < 0.03
            and (
                (brow_inner_up > 0.35 and eye_squint > 0.2 and brow_outer_up > 0.5)
                or (brow_inner_up > 0.7 and mouth_pucker < 0.85)
            )
            and not (eye_look_down > 0.32 and brow_inner_up < 0.58)
        ):
            emotion = "confused"
            confidence = min(0.88, 0.4 + brow_inner_up * 0.25 + eye_squint * 0.25)
            rationale = "内眉上扬、眼部收紧、嘴角无笑意且下颌未张开，判断为困惑或认知负荷较高。"
        else:
            emotion = "neutral"
            confidence = 0.55
            rationale = "没有明显微笑、惊讶、困惑或低落特征，判断为平稳状态。"

        return emotion, round(confidence, 2), features, rationale

    def _classify_learning_state(self, features, emotion, confidence, has_face=True):
        if not has_face:
            return "distracted", 0.75, "未检测到有效人脸，判断为走神或离开画面。"

        smile = features.get("mouthSmile", 0.0)
        mouth_pucker = features.get("mouthPucker", 0.0)
        brow_inner_up = features.get("browInnerUp", 0.0)
        brow_outer_up = features.get("browOuterUp", 0.0)
        eye_squint = features.get("eyeSquint", 0.0)
        eye_wide = features.get("eyeWide", 0.0)
        eye_look_down = features.get("eyeLookDown", 0.0)
        jaw_open = features.get("jawOpen", 0.0)
        mouth_press = features.get("mouthPress", 0.0)

        if (
            jaw_open > 0.25
            and mouth_pucker > 0.45
            and brow_inner_up > 0.55
            and mouth_press < 0.02
        ):
            score = min(0.9, 0.5 + jaw_open * 0.35 + brow_inner_up * 0.15)
            return "aha", round(score, 2), "下颌张开、眉部上扬且嘴部收拢，判断为突然理解或顿悟。"

        if smile > 0.12 or (emotion == "happy" and confidence > 0.5):
            score = min(0.92, 0.48 + smile * 0.55 + confidence * 0.2)
            return "pleased", round(score, 2), "检测到明显微笑或积极表情，判断为愉悦/开心。"

        if (
            jaw_open < 0.13
            and smile < 0.04
            and eye_look_down > 0.2
            and brow_inner_up > 0.34
            and eye_squint > 0.28
            and eye_wide < 0.04
        ):
            score = min(
                0.86,
                0.45 + eye_look_down * 0.22 + eye_squint * 0.18 + brow_inner_up * 0.12,
            )
            return "discouraged", round(score, 2), "视线偏低、眼部收紧且缺少微笑，判断为低落或受挫。"

        if (
            jaw_open < 0.09
            and smile < 0.04
            and eye_squint > 0.3
            and brow_outer_up < 0.5
            and eye_wide < 0.05
        ):
            score = min(0.84, 0.45 + eye_squint * 0.25 + brow_inner_up * 0.12)
            return "confused", round(score, 2), "眼部收紧、嘴角无明显上扬且没有张口反应，判断为困惑。"

        return "calm", 0.58, "没有明显困惑、顿悟、低落或愉悦特征，判断为平稳状态。"

    def _analyze_with_mediapipe(self, frame):
        image_rgb = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2RGB)
        mp_image = self.mp.Image(
            image_format=self.mp.ImageFormat.SRGB,
            data=image_rgb,
        )
        result = self.face_landmarker.detect(mp_image)

        if not result.face_landmarks or not result.face_blendshapes:
            self.last_result = self._empty_result("neutral", has_face=False)
            self.last_result["backend"] = self.backend
            return self.last_result

        categories = result.face_blendshapes[0]
        scores = {item.category_name: float(item.score) for item in categories}
        current_emotion, confidence, features, current_rationale = self._classify_blendshapes(scores)
        smoothed_emotion = self._smooth_emotion(current_emotion)
        vad = EMOTION_VAD.get(smoothed_emotion, EMOTION_VAD["neutral"])
        rationale = current_rationale
        if smoothed_emotion != current_emotion:
            rationale = (
                f"当前帧倾向 {current_emotion}，但平滑窗口综合后输出 "
                f"{smoothed_emotion}；当前帧理由：{current_rationale}"
            )
        learning_state, learning_confidence, learning_rationale = self._classify_learning_state(
            features,
            smoothed_emotion,
            confidence,
            has_face=True,
        )
        top_blendshapes = sorted(
            (
                {"name": item.category_name, "score": round(float(item.score), 3)}
                for item in categories
            ),
            key=lambda item: item["score"],
            reverse=True,
        )[:12]

        self.last_result = {
            "emotion": smoothed_emotion,
            "confidence": confidence,
            "learning_state": learning_state,
            "learning_confidence": learning_confidence,
            "learning_rationale": learning_rationale,
            "engagement": self._compute_engagement(smoothed_emotion, confidence, True),
            "has_face": True,
            "backend": self.backend,
            "rationale": rationale,
            "current_emotion": current_emotion,
            "smoothed_emotion": smoothed_emotion,
            "features": features,
            "top_blendshapes": top_blendshapes,
            **vad,
        }
        return self.last_result

    def _predict_vit_face(self, face_img_bgr):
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

    def _analyze_with_vit(self, frame):
        gray = self.cv2.cvtColor(frame, self.cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(gray, 1.1, 4)

        if len(faces) == 0:
            self.last_result = self._empty_result("neutral", has_face=False)
            self.last_result["backend"] = self.backend
            return self.last_result

        x, y, width, height = max(faces, key=lambda face: face[2] * face[3])
        if width < 30 or height < 30:
            return self.last_result

        face_img = frame[y : y + height, x : x + width]
        raw_emotion, confidence = self._predict_vit_face(face_img)

        if raw_emotion == "surprise" and confidence < self.surprise_threshold:
            raw_emotion = "neutral"

        emotion = self._smooth_emotion(raw_emotion)
        vad = EMOTION_VAD.get(emotion, EMOTION_VAD["neutral"])
        learning_state, learning_confidence, learning_rationale = self._classify_learning_state(
            {},
            emotion,
            confidence,
            has_face=True,
        )
        self.last_result = {
            "emotion": emotion,
            "confidence": round(confidence, 2),
            "learning_state": learning_state,
            "learning_confidence": learning_confidence,
            "learning_rationale": learning_rationale,
            "engagement": self._compute_engagement(emotion, confidence, True),
            "has_face": True,
            "backend": self.backend,
            "rationale": "fallback ViT classifier output; no blendshape rationale available",
            "features": {},
            "top_blendshapes": [],
            "face_box": {
                "x": int(x),
                "y": int(y),
                "width": int(width),
                "height": int(height),
            },
            **vad,
        }
        return self.last_result

    def analyze_frame(self, frame):
        if frame is None:
            return self.last_result

        self.frame_count += 1
        if self.frame_count % self.frame_skip != 0:
            return self.last_result

        if self.backend == "mediapipe_blendshape_rules":
            return self._analyze_with_mediapipe(frame)
        return self._analyze_with_vit(frame)

    def analyze_emotion(self, frame):
        return self.analyze_frame(frame)


_emotion_service_instance = None
_emotion_service_lock = threading.Lock()
_emotion_service_init_error = None


def get_emotion_diagnostics():
    dependencies = {
        "cv2": _module_available("cv2"),
        "numpy": _module_available("numpy"),
        "PIL": _module_available("PIL"),
        "mediapipe": _module_available("mediapipe"),
        "torch": _module_available("torch"),
        "transformers": _module_available("transformers"),
    }
    mediapipe_candidates = [
        _model_candidate(candidate) for candidate in _mediapipe_model_candidates()
    ]
    vit_candidates = [
        _model_candidate(
            candidate,
            required_files=[
                "config.json",
                "model.safetensors",
                "preprocessor_config.json",
            ],
        )
        for candidate in _vit_model_candidates()
    ]

    mediapipe_ready = (
        dependencies["cv2"]
        and dependencies["numpy"]
        and dependencies["mediapipe"]
        and any(candidate["usable"] for candidate in mediapipe_candidates)
    )
    vit_ready = (
        dependencies["cv2"]
        and dependencies["numpy"]
        and dependencies["PIL"]
        and dependencies["torch"]
        and dependencies["transformers"]
        and any(candidate["usable"] for candidate in vit_candidates)
    )
    initialized = _emotion_service_instance is not None
    active_backend = (
        getattr(_emotion_service_instance, "backend", None)
        if _emotion_service_instance is not None
        else None
    )
    active_model_path = (
        getattr(_emotion_service_instance, "model_path", None)
        if _emotion_service_instance is not None
        else None
    )

    return {
        "available": initialized or mediapipe_ready or vit_ready,
        "initialized": initialized,
        "active_backend": active_backend,
        "active_model_path": active_model_path,
        "last_error": _emotion_service_init_error,
        "dependencies": dependencies,
        "models": {
            "mediapipe_face_landmarker": {
                "ready": mediapipe_ready,
                "candidates": mediapipe_candidates,
            },
            "vit_fallback": {
                "ready": vit_ready,
                "candidates": vit_candidates,
            },
        },
    }


def get_emotion_service():
    global _emotion_service_instance, _emotion_service_init_error
    if _emotion_service_instance is None:
        with _emotion_service_lock:
            if _emotion_service_instance is None:
                try:
                    _emotion_service_instance = EmotionService()
                    _emotion_service_init_error = None
                except Exception as exc:
                    _emotion_service_init_error = str(exc)
                    raise EmotionServiceUnavailable(
                        str(exc),
                        diagnostics=get_emotion_diagnostics(),
                    ) from exc
    return _emotion_service_instance
