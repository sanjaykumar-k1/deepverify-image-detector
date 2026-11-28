from PIL import Image
from transformers import pipeline

MODEL_NAMES = [
    "Ateeqq/ai-vs-human-image-detector",
    "umm-maybe/AI-image-detector",
    "Organika/sdxl-detector",
]
FAKE_WORDS = ("fake", "artificial", "synthetic", "generated", "sdxl")
_pipes = {}


def _get_pipe(name):
    """Ovvoru model-um first time mattum load aagum."""
    if name not in _pipes:
        _pipes[name] = pipeline("image-classification", model=name)
    return _pipes[name]


def _is_fake_label(label):
    l = label.lower()
    return l.startswith("ai") or any(w in l for w in FAKE_WORDS)


def analyze_pil(img):
    """PIL image-ku (average AI probability, per-model scores) return pannum."""
    scores = {}
    for name in MODEL_NAMES:
        prob = 0.0
        for r in _get_pipe(name)(img, top_k=None):
            if _is_fake_label(r["label"]):
                prob = float(r["score"])
                break
        scores[name.split("/")[-1]] = round(prob, 3)
    avg = sum(scores.values()) / len(scores)
    return avg, scores


def analyze_image(filepath):
    return analyze_pil(Image.open(filepath).convert("RGB"))


def ai_probability(filepath):
    return analyze_image(filepath)[0]


def verdict_from_probability(p):
    if p >= 0.75:
        return "Likely AI-generated"
    if p <= 0.45:
        return "Likely Real"
    return "Uncertain"