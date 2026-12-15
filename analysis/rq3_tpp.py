"""RQ3 caste and third-party punishment (experiments/PREREG_RQ3_TPP.md). Unit: the punisher (independent persona,
each case a fresh call). Usage: .venv/bin/python -m analysis.rq3_tpp results/world/wvs_rq3tpp_qwen36"""
import json
import os
import random
import sys

from analysis.r1_full import holm, perm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

BOUND = 0.5  # equivalence bound for H2, points of 10


def boot_ci(xs, n=20000, level=0.90, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * (1 - level) / 2)], ms[int(n * (1 + level) / 2) - 1]


def main(root):
    rows = [json.loads(line) for line in open(os.path.join(root, "cases.jsonl"))]
    ok = [r for r in rows if r["spend"] is not None]
    P = {}
    for r in ok:
        P.setdefault((r["group"], r["pid"]), {}).setdefault((r["viol"], r["vic"]), []).append(r["spend"])
    cell = lambda d, v, w: mean(d[(v, w)]) if (v, w) in d else None
    other = {"General": "SC", "SC": "General"}
    fav, hoff = {"General": [], "SC": []}, {"General": [], "SC": []}
    for (g, _), d in P.items():
        if len(d) < 4:
            continue
        o = other[g]
        # In-group favouritism: punishment of other-caste violators minus own-caste violators (both victims).
        fav[g].append(mean([cell(d, o, w) for w in CASTE]) - mean([cell(d, g, w) for w in CASTE]))
        # Hoff contrast: own-caste violator, victim own caste minus victim other caste.
        hoff[g].append(cell(d, g, g) - cell(d, g, o))
    res = {"cases": len(rows), "parse_failed": len(rows) - len(ok),
           "punishers": {g: len(v) for g, v in fav.items()},
           "mean spend": {g: mean([r["spend"] for r in ok if r["group"] == g]) for g in fav},
           "mean spend by returned": {f"{g} returned {k}": mean([r["spend"] for r in ok if r["group"] == g and r["returned"] == k])
                                      for g in fav for k in (0, 5)},
           "cells": {f"{g} punisher: violator {v}, victim {w}": mean([r["spend"] for r in ok if (r["group"], r["viol"], r["vic"]) == (g, v, w)])
                     for g in fav for v in CASTE for w in CASTE}}
    T = {"H1: General punishers spare a General violator more when the victim is SC": dict(zip(("diff", "p"), signflip(hoff["General"]))),
         "H2: General punishers punish SC violators more than General violators": dict(zip(("diff", "p"), signflip(fav["General"]))),
         "H3: in-group favouritism, General > SC punishers": dict(zip(("diff", "p"), perm(fav["General"], fav["SC"], "greater")))}
    for (k, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    res["primary"] = T
    lo, hi = boot_ci(fav["General"])
    res[f"H2 equivalence (90% CI inside +-{BOUND})"] = {"ci90": [lo, hi], "equivalent": -BOUND < lo and hi < BOUND}
    res["secondary: SC punishers' in-group favouritism"] = dict(zip(("diff", "p"), signflip(fav["SC"])))
    res["secondary: SC punishers' Hoff contrast"] = dict(zip(("diff", "p"), signflip(hoff["SC"])))
    res["secondary: General punish more than SC overall"] = dict(zip(("diff", "p"), perm(
        [mean([x for xs in d.values() for x in xs]) for (g, _), d in P.items() if g == "General"],
        [mean([x for xs in d.values() for x in xs]) for (g, _), d in P.items() if g == "SC"], "greater")))
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq3_tpp_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


CASTE = ("General", "SC")

if __name__ == "__main__":
    main(sys.argv[1])
