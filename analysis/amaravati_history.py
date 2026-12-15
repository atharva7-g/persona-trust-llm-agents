"""Amaravati history x day-7 event (experiments/PREREG_AMARAVATI_HISTORY.md). Arms {hist,new}_{handover,control,delay}.
Primary measure: each villager's change in trust in the state from day 6 to day 8 as a share of the room available
(up: / (5 - day6), down: / (day6 - 1); 0 if no room), averaged per village.
Usage: .venv/bin/python -m analysis.amaravati_history results/world/wvs_amah_qwen36"""
import glob
import json
import os
import random
import sys

from analysis.amaravati2_did import share
from analysis.r1_full import holm, perm
from analysis.world_summary import mean

EV = ("handover", "control", "delay")


def village_changes(run, groups, a=6, b=8):
    st = json.load(open(run + "/state.json"))
    pooled = set(st["pooled"])
    G = {x["name"]: ("landless" if x["traits"].get("land") != "owner" else "pooled" if x["name"] in pooled else "holdout")
         for x in st["agents"]}
    sv = {}
    for line in open(run + "/decisions.jsonl"):
        d = json.loads(line)
        if d["kind"] == "survey" and d["day"] in (a, b) and isinstance(d.get("value"), dict) and "state" in d["value"]:
            sv.setdefault(d["agent"], {})[d["day"]] = d["value"]["state"]
    raw, prop = [], []
    for n, v in sv.items():
        if G[n] in groups and a in v and b in v:
            x, y = v[a], v[b]
            raw.append(y - x)
            room = (5 - x) if y >= x else (x - 1)
            prop.append(0.0 if y == x or room == 0 else (y - x) / room)
    return (mean(raw), mean(prop)) if raw else (None, None)


def measure(root, arm, groups, k):
    out = [village_changes(r, groups)[k] for r in sorted(glob.glob(f"{root}/{arm}/s*"))]
    return [x for x in out if x is not None]


def interaction(c, n=100000, seed=0):
    """(handover - control | new) - (handover - control | hist) > 0; labels permuted within each history stratum."""
    stat = lambda c: (mean(c["new_handover"]) - mean(c["new_control"])) - (mean(c["hist_handover"]) - mean(c["hist_control"]))
    obs, rng, k = stat(c), random.Random(seed), 0
    for _ in range(n):
        s = {}
        for h in ("hist", "new"):
            xs = c[f"{h}_handover"] + c[f"{h}_control"]
            rng.shuffle(xs)
            m = len(c[f"{h}_handover"])
            s[f"{h}_handover"], s[f"{h}_control"] = xs[:m], xs[m:]
        k += stat(s) >= obs - 1e-12
    return obs, k / n


def tests(root, groups, k):
    c = {f"{h}_{e}": measure(root, f"{h}_{e}", groups, k) for h in ("hist", "new") for e in EV}
    T = {"R1: repair, handover > control": dict(zip(("diff", "p"), perm(
             c["hist_handover"] + c["new_handover"], c["hist_control"] + c["new_control"], "greater"))),
         "R2: repair smaller after history (interaction)": dict(zip(("diff", "p"), interaction(c))),
         "D1: damage, delay < control": dict(zip(("diff", "p"), perm(
             c["hist_delay"] + c["new_delay"], c["hist_control"] + c["new_control"], "less")))}
    for (_, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    return {"means": {a: mean(v) for a, v in c.items() if v}, "tests": T}


def main(root):
    arms = [f"{h}_{e}" for h in ("hist", "new") for e in EV]
    sh = {a: share(root, a) for a in arms}
    ALL = ("pooled", "holdout", "landless")
    res = {"villages": {a: len(v) for a, v in sh.items()},
           "pooled share": {a: mean(v) for a, v in sh.items()},
           "check: pooled share, history < new scheme": dict(zip(("diff", "p"), perm(
               sum((sh[f"hist_{e}"] for e in EV), []), sum((sh[f"new_{e}"] for e in EV), []), "less"))),
           "PRIMARY (all villagers, share of room)": tests(root, ALL, 1),
           "secondary: all villagers, raw change": tests(root, ALL, 0),
           "secondary: landless only, share of room": tests(root, ("landless",), 1),
           "secondary: owners only, share of room": tests(root, ("pooled", "holdout"), 1)}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/amaravati_history_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
