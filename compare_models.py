import glob
from PIL import Image
from transformers import pipeline

MODELS = [
    "Ateeqq/ai-vs-human-image-detector",
    "umm-maybe/AI-image-detector",
    "Organika/sdxl-detector",
    "dima806/ai_vs_real_image_detection",
    "prithivMLmods/Deep-Fake-Detector-v2-Model",
]
FAKE_WORDS = ("fake", "artificial", "synthetic", "generated", "sdxl")


def is_fake_label(label):
    l = label.lower()
    return l.startswith("ai") or any(w in l for w in FAKE_WORDS)


def fake_prob(pipe, img):
    for r in pipe(img, top_k=None):
        if is_fake_label(r["label"]):
            return r["score"]
    return 0.0


files = [(f, 'real' in f.lower().split('\\')[-2:-1][0] if '\\' in f else 'real' in f)
         for f in glob.glob('test_images/*/*.*')]

for name in MODELS:
    print("\n=== ", name)
    try:
        pipe = pipeline("image-classification", model=name)
        ok = 0
        for f, is_real in files:
            p = fake_prob(pipe, Image.open(f).convert("RGB"))
            correct = (p < 0.5) if is_real else (p >= 0.5)
            ok += correct
            print(f"{f:35} fake_prob={p:.3f} {'OK' if correct else 'WRONG'}")
        print(f"ACCURACY: {ok}/{len(files)}")
    except Exception as e:
        print("FAILED:", str(e)[:150])