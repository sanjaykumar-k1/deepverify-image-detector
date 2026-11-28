import base64
import io
import json
import os
import re

import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "qwen/qwen3.8-27b"

PROMPT = """Look at this image and reply with ONLY a JSON object, no other text:
{
  "summary": "one or two sentences describing the image",
  "people_count": 0,
  "people": [{"activity": "...", "clothing": "...", "position": "left/center/right"}],
  "objects": ["object1", "object2"],
  "scene": "indoor/outdoor and where, e.g. street, office, park"
}
Rules:
- people_count = number of people clearly visible. Use 0 if none.
- Do NOT guess anyone's name or identity. Describe only what is visible.
- If unsure about something, say so in the summary instead of guessing."""


def _to_data_url(img):
    img = img.convert("RGB")
    img.thumbnail((1024, 1024))            # size kammi pannum, API fast-ah irukkum
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/jpeg;base64,{b64}"


def describe_image(img):
    """PIL image-ah vision AI-ku anuppi, content details dict-ah return pannum."""
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY not found in .env")

    payload = {
        "model": GROQ_MODEL,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT},
                {"type": "image_url", "image_url": {"url": _to_data_url(img)}},
            ],
        }],
        "temperature": 0.1,
        "max_tokens": 1024,
    }
    resp = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {key}"},
        json=payload,
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"Groq error {resp.status_code}: {resp.text[:200]}")

    text = resp.json()["choices"][0]["message"]["content"]
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)   # model "yosanai" text irundha remove
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("Model did not return JSON")
    data = json.loads(m.group(0))

    data.setdefault("summary", "")
    data.setdefault("people_count", 0)
    data.setdefault("people", [])
    data.setdefault("objects", [])
    data.setdefault("scene", "")
    return data