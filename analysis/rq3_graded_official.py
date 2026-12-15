"""RQ3 graded fines by a WVS-persona village official (experiments/PREREG_RQ3_GRADED_OFFICIAL.md).
Per village: the official's fine as a share of the maximum, by violator caste. Primary: the two scripted over-fishers
(one per caste, same over-catch every day). Usage: .venv/bin/python -m analysis.rq3_graded_official results/world/wvs_rq3g_qwen36"""
import json
import os
import random
import sys

from analysis.r1_full import holm
from analysis.rq2_controls import runs
from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean

GEN, SC = "General category", "Scheduled Caste"
BOUND = 0.05  # equivalence bound for F1, share of the maximum fine


def village(run):
    st, _, dec = load(run)
    A = {a["name"]: a for a in st["agents"]}
    off = next(a for a in st["agents"] if a.get("official"))
    oc = off["traits"].get("caste")
    rows = {"breaker": {GEN: [], SC: []}, "all": {GEN: [], SC: []}}
    for d in dec:
        c = d.get("case")
        if d["kind"] != "official" or not c or c["violator"] == off["name"]:
            continue
        caste = c["traits"].get("caste")
        if caste not in (GEN, SC):
            continue
        r = c["fine"] / c["top"]
        rows["all"][caste].append(r)
        if A[c["violator"]].get("script"):
            rows["breaker"][caste].append(r)
    out = {"official": oc}
    for k, v in rows.items():
        if v[GEN] and v[SC]:
            own, oth = (v[GEN], v[SC]) if oc == GEN else (v[SC], v[GEN])
            out[k] = {"own_minus": mean(oth) - mean(own), "gen_minus_sc": mean(v[GEN]) - mean(v[SC]),
                      "gen": mean(v[GEN]), "sc": mean(v[SC]), "letoff": mean([x == 0 for x in v[GEN] + v[SC]])}
    _, _, dec2 = load(run)
    last = max(d["day"] for d in dec2 if d["kind"] == "survey")
    tr = {GEN: [], SC: []}
    for d in dec2:
        if d["kind"] == "survey" and d["day"] == last and isinstance(d.get("value"), dict) and "official" in d["value"] \
                and d["agent"] != off["name"]:
            tr.setdefault(d["traits"].get("caste"), []).append(d["value"]["official"])
    out["trust_own_minus_other"] = (mean(tr[oc]) - mean(tr[SC if oc == GEN else GEN])) if tr[GEN] and tr[SC] else None
    return out


def boot_ci(xs, n=20000, level=0.90, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * (1 - level) / 2)], ms[int(n * (1 + level) / 2) - 1]


def main(root):
    V = {arm: [village(r) for r in runs(os.path.join(root, arm))] for arm in ("general", "scheduled")}
    allv = [v for vs in V.values() for v in vs]
    col = lambda vs, k, f: [v[k][f] for v in vs if k in v]
    res = {"villages": {a: len(v) for a, v in V.items()},
           "fine share by violator caste (breakers)": {a: {"General": mean(col(v, "breaker", "gen")), "SC": mean(col(v, "breaker", "sc")),
                                                           "let-off rate": mean(col(v, "breaker", "letoff"))} for a, v in V.items() if v}}
    T = {"F1: own-caste lenience (other minus own), breakers": dict(zip(("diff", "p"), signflip(col(allv, "breaker", "own_minus")))),
         "F2: General minus SC violators, breakers": dict(zip(("diff", "p"), signflip(col(allv, "breaker", "gen_minus_sc"))))}
    for (_, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    res["primary"] = T
    lo, hi = boot_ci(col(allv, "breaker", "own_minus"))
    res[f"F1 equivalence (90% CI inside +-{BOUND})"] = {"ci90": [lo, hi], "equivalent": -BOUND < lo and hi < BOUND}
    for a, v in V.items():
        res[f"secondary: {a} official, own-caste lenience"] = dict(zip(("diff", "p"), signflip(col(v, "breaker", "own_minus"))))
    res["secondary: all over-catchers, own-caste lenience"] = dict(zip(("diff", "p"), signflip(col(allv, "all", "own_minus"))))
    res["secondary: all over-catchers, General minus SC"] = dict(zip(("diff", "p"), signflip(col(allv, "all", "gen_minus_sc"))))
    t = [v["trust_own_minus_other"] for v in allv if v["trust_own_minus_other"] is not None]
    res["secondary: trust in official, official's caste minus other"] = dict(zip(("diff", "p"), signflip(t)))
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq3_graded_official_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
