from __future__ import annotations
import os, json
from typing import List, Tuple, Optional
from openai import OpenAI

EMOTIONS = ["sadness","joy","anger","fear","disgust","surprise","neutral"]
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

_client: Optional[OpenAI] = None
def client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return _client

# Emotion classification (strict JSON)
_SYSTEM_EMO = (
    "You are an emotion classifier for a mental-health chat app. "
    "Given one user message, return JSON with keys: "
    '{"label": one of [sadness, joy, anger, fear, disgust, surprise, neutral], '
    '"confidence": float 0..1}. Return ONLY JSON.'
)
def classify_text_emotion(text: str) -> Tuple[str, float]:
    resp = client().chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role":"system","content":_SYSTEM_EMO},
            {"role":"user","content":text}
        ],
        timeout=25,
    )
    data = json.loads(resp.choices[0].message.content or "{}")
    label = str(data.get("label","neutral")).lower().strip()
    if label not in EMOTIONS: label = "neutral"
    try: conf = float(data.get("confidence", 0.6))
    except Exception: conf = 0.6
    return label, max(0.0, min(1.0, conf))

# General assistant reply
_SYSTEM_ASSISTANT = (
    "You are a helpful, careful assistant. "
    "Be concise, accurate, and kind. Avoid clinical/medical advice."
)
def generate_reply(user_text: str, history: Optional[List[Tuple[str,str]]] = None) -> str:
    msgs = [{"role":"system","content":_SYSTEM_ASSISTANT}]
    if history:
        for role, content in history[-8:]:
            msgs.append({"role": role, "content": content})
    msgs.append({"role":"user","content": user_text})

    resp = client().chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0.7,
        messages=msgs,
        timeout=45,
    )
    return resp.choices[0].message.content.strip()
