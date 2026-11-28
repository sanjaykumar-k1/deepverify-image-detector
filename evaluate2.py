import glob
import json
import os

from detector.ai_detector import analyze_image

CACHE = "scores.json"

if os.path.exists(CACHE):
    data = json.load(open(CACHE))
else:
    data = []
    for label in ("real", "fake"):
        for f in sorted(glob.glob(f"test_images/{label}/*.*")):
            p, scores = analyze_image(f)
            data.append({"file": f, "label": label, "avg": p, "scores": scores})
            print("done", f)
    json.dump(data, open(CACHE, "w"))


def acc(items, key, t):
    ok = 0
    for d in items:
        p = d["avg"] if key == "avg" else d["scores"][key]
        pred = "fake" if p >= t else "real"
        ok += pred == d["label"]
    return ok / len(items)


models = list(data[0]["scores"].keys())
print("\nForced real/fake accuracy (threshold 0.5):")
print(f"  ensemble average : {acc(data, 'avg', 0.5):.0%}")
for m in models:
    print(f"  {m:28}: {acc(data, m, 0.5):.0%}")

train = data[0::2]
test = data[1::2]
best_t, best_a = 0.5, 0
for i in range(10, 91, 5):
    t = i / 100
    a = acc(train, "avg", t)
    if a > best_a:
        best_t, best_a = t, a

print(f"\nBest threshold on train half : {best_t}  ({best_a:.0%}, n={len(train)})")
print(f"Same threshold on unseen half: {acc(test, 'avg', best_t):.0%}  (n={len(test)})")