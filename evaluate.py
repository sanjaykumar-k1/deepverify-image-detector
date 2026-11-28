import glob
import os

from detector.ai_detector import analyze_image, verdict_from_probability

rows = []
for label in ("real", "fake"):
    for f in glob.glob(f"test_images/{label}/*.*"):
        p, _ = analyze_image(f)
        v = verdict_from_probability(p)
        rows.append((label, p, v))
        print(f"{label:5} {os.path.basename(f):25} {p:.2f}  {v}")

good = {"real": "Likely Real", "fake": "Likely AI-generated"}
total_ok = total_wrong = total_unc = 0

print("\n===== SUMMARY =====")
for label in ("real", "fake"):
    r = [x for x in rows if x[0] == label]
    ok = sum(1 for x in r if x[2] == good[label])
    unc = sum(1 for x in r if x[2] == "Uncertain")
    wrong = len(r) - ok - unc
    total_ok += ok
    total_wrong += wrong
    total_unc += unc
    print(f"{label}: total={len(r)}  correct={ok}  uncertain={unc}  wrong={wrong}")

n = len(rows)
decided = total_ok + total_wrong
print(f"\nTotal images        : {n}")
print(f"Correct             : {total_ok}")
print(f"Wrong               : {total_wrong}")
print(f"Uncertain           : {total_unc}")
if decided:
    print(f"Accuracy (decided)  : {100 * total_ok / decided:.0f}%")
print(f"Overall correct     : {100 * total_ok / n:.0f}% of all images")