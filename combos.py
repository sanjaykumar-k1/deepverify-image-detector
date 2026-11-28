import itertools
import json

data = json.load(open("scores.json"))
names = list(data[0]["scores"])


def acc(keys, t=0.5):
    ok = 0
    for d in data:
        p = sum(d["scores"][k] for k in keys) / len(keys)
        ok += ("fake" if p >= t else "real") == d["label"]
    return ok / len(data)


for r in (1, 2, 3):
    for combo in itertools.combinations(names, r):
        print(f"{acc(combo):.0%}", combo)