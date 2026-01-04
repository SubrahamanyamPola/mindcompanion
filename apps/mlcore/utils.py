from __future__ import annotations
import os, logging
from typing import Tuple
from django.conf import settings

log = logging.getLogger(__name__)

# Optional OpenAI import
try:
    from .openai_client import classify_text_emotion
except Exception:
    classify_text_emotion = None  # type: ignore

# Optional OpenCV
try:
    import cv2, numpy as np
except Exception:
    cv2 = None  # type: ignore
    np = None   # type: ignore

EMOTIONS = ["sadness","joy","anger","fear","disgust","surprise","neutral"]
TEXT_MODEL_MODE = (getattr(settings, "TEXT_MODEL_MODE", os.getenv("TEXT_MODEL_MODE","mock")) or "mock").lower()

EMOTION_KEYWORDS = {
    "sadness": ["sad","down","unhappy","depressed","blue","tired","empty"],
    "joy": ["happy","glad","great","awesome","excited","joy","delighted"],
    "anger": ["angry","mad","furious","annoyed","irritated","rage"],
    "fear": ["afraid","scared","anxious","anxiety","worried","fear"],
    "disgust": ["disgust","gross","nasty","revolting"],
    "surprise": ["surprised","shocked","wow","unexpected"],
    "neutral": [],
}

def _mock_text_emotion(text: str) -> Tuple[str, float]:
    t = (text or "").lower()
    scores = {k: 0 for k in EMOTIONS}
    for label, words in EMOTION_KEYWORDS.items():
        scores[label] = sum(t.count(w) for w in words)
    if any(scores.values()):
        label = max(scores, key=scores.get)
        total = sum(v for v in scores.values() if v)
        conf = (scores[label] / max(total, 1.0))
        conf = max(0.5, min(1.0, conf))
    else:
        label, conf = "neutral", 0.55
    return label, float(conf)

def predict_text_emotion(text: str) -> Tuple[str, float]:
    if TEXT_MODEL_MODE == "openai" and classify_text_emotion:
        try:
            return classify_text_emotion(text)
        except Exception as e:
            log.warning("OpenAI classify failed; fallback to mock: %s", e)
    return _mock_text_emotion(text)

def predict_camera_emotion(img_bytes: bytes) -> Tuple[str, float]:
    if cv2 is None or np is None or not img_bytes:
        return "neutral", 0.5
    try:
        data = np.frombuffer(img_bytes, dtype=np.uint8)
        img = cv2.imdecode(data, cv2.IMREAD_GRAYSCALE)
        if img is None: return "neutral", 0.5
        mean, std = float(img.mean()), float(img.std())
        if std < 35: return "neutral", 0.55
        if mean < 80: return "sadness", 0.60
        if mean > 170: return "joy", 0.60
        return "surprise", 0.55
    except Exception as e:
        log.warning("Camera emotion heuristic failed: %s", e)
        return "neutral", 0.5
