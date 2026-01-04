from __future__ import annotations
import base64, json, logging
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from .models import Message, EmotionTip
from apps.mlcore.utils import predict_text_emotion, predict_camera_emotion

# Optional OpenAI reply
try:
    from apps.mlcore.openai_client import generate_reply
except Exception:
    generate_reply = None  # type: ignore

log = logging.getLogger(__name__)

@login_required
def chat_page(request):
    tips = EmotionTip.objects.all()[:10]
    return render(request, "chat.html", {"tips": tips})

def _extract_text(request) -> str:
    txt = (request.POST.get("text") or "").strip()
    if txt: return txt
    try:
        if request.body:
            data = json.loads(request.body.decode("utf-8"))
            return (data.get("text") or "").strip()
    except Exception:
        pass
    return ""

@login_required
@require_POST
def api_chat(request):
    text = _extract_text(request)
    if not text:
        return JsonResponse({"error":"empty"}, status=400)

    # 1) Emotion
    label, conf = predict_text_emotion(text)

    # 2) Reply (OpenAI when enabled)
    use_openai = str(getattr(settings,"TEXT_MODEL_MODE","mock")).lower() == "openai" and generate_reply
    reply, source = None, "template"
    if use_openai:
        try:
            history = []
            recent = Message.objects.filter(user=request.user).order_by("-created_at")[:4]
            for m in reversed(list(recent)):
                history.append(("user", m.text))
                if m.bot_reply: history.append(("assistant", m.bot_reply))
            reply = generate_reply(text, history=history)  # type: ignore
            source = "openai"
        except Exception as e:
            log.warning("OpenAI reply failed, fallback to template: %s", e)

    if not reply:
        reply = f"I hear you. It sounds like you're feeling {label}. Would you like a tip or to try a short breathing exercise?"

    msg = Message.objects.create(
        user=request.user, text=text, bot_reply=reply,
        text_emotion=label, text_confidence=float(conf)
    )

    return JsonResponse({
        "reply": reply,
        "detected_text_emotion": label,
        "confidence": float(conf),
        "timestamp": msg.created_at.isoformat(),
        "source": source
    })

@login_required
@require_POST
def api_camera_emotion(request):
    if not getattr(settings, "USE_CAMERA_INFERENCE", False):
        return JsonResponse({"error":"camera inference disabled"}, status=400)
    b64 = request.POST.get("image_base64","")
    if not b64:
        try:
            data = json.loads(request.body.decode("utf-8"))
            b64 = data.get("image_base64","")
        except Exception:
            pass
    if not b64:
        return JsonResponse({"error":"no image"}, status=400)
    if "," in b64: b64 = b64.split(",",1)[1]
    try:
        img_bytes = base64.b64decode(b64)
    except Exception:
        return JsonResponse({"error":"bad image"}, status=400)
    label, conf = predict_camera_emotion(img_bytes)
    return JsonResponse({"emotion": label, "confidence": float(conf)})
