"""Amaravati v3 (experiments/PREREG_AMARAVATI_V3.md). Unit: village. Primary outcome: phase-2 owners' year-6 stated
chance (of 10 families who pool, how many get the plot or its value by year 8), asked before their own decision.
Usage: .venv/bin/python -m analysis.amaravati3 results/world/wvs_amaravati3_qwen36"""
import json
import os
import random
import sys

from analysis.r1_full import holm, perm
from analysis.rq2_controls import runs
from analysis.world_summary import load, mean

TYPES = ("owner", "assigned", "assigned_patta")


def village(run):
    st, _, dec = load(run)
    land = {a["name"]: a["traits"].get("land") for a in st["agents"]}
    p2 = [n for n, l in land.items() if l in TYPES]
    b = {d["agent"]: d["value"] for d in dec if d["kind"] == "belief" and d["day"] == 6 and d.get("value") is not None}
    tr = lambda yr: [d["value"]["state"] for d in dec if d["kind"] == "survey" and d["day"] == yr and isinstance(d.get("value"), dict)]
    out = {"chance": mean([b[n] for n in p2 if n in b]) if any(n in b for n in p2) else None,
           "trust_y5": mean(tr(5)) if tr(5) else None,
           "comprehension_keep": (mean([d["value"] == "keep" for d in dec if d["kind"] == "comprehension" and d.get("value")])
                                  if any(d["kind"] == "comprehension" for d in dec) else None)}
    for t in TYPES:
        out[f"pooled_{t}"] = mean([n in st["pooled"] for n in p2 if land[n] == t])
        out[f"chance_{t}"] = mean([b[n] for n in p2 if land[n] == t and n in b]) if any(land[n] == t and n in b for n in p2) else None
    return out


def interaction(c, n=100000, seed=0):
    """(on - stalled | risky) - (on - stalled | guaranteed) > 0; conduct labels permuted within offer."""
    stat = lambda c: (mean(c["on_risky"]) - mean(c["st_risky"])) - (mean(c["on_guar"]) - mean(c["st_guar"]))
    obs, rng, k = stat(c), random.Random(seed), 0
    for _ in range(n):
        s = {}
        for o in ("risky", "guar"):
            xs = c[f"on_{o}"] + c[f"st_{o}"]
            rng.shuffle(xs)
            m = len(c[f"on_{o}"])
            s[f"on_{o}"], s[f"st_{o}"] = xs[:m], xs[m:]
        k += stat(s) >= obs - 1e-12
    return obs, k / n


def main(root):
    arms = ["on_time_risky_threat", "on_time_risky_nothreat", "stalled_risky_threat", "stalled_risky_nothreat",
            "on_time_guaranteed_threat", "stalled_guaranteed_threat"]
    V = {a: [village(r) for r in runs(os.path.join(root, a))] for a in arms}
    ch = lambda *a_: [v["chance"] for a in a_ for v in V[a] if v["chance"] is not None]
    c = {"on_risky": ch(arms[0], arms[1]), "st_risky": ch(arms[2], arms[3]),
         "on_guar": ch(arms[4]), "st_guar": ch(arms[5])}
    res = {"villages": {a: len(v) for a, v in V.items()},
           "means": {a: {k: mean([v[k] for v in vs if v[k] is not None]) for k in vs[0]} for a, vs in V.items() if vs},
           "H1 (manipulation check): stated chance, on time > stalled, risky": dict(zip(("diff", "p"), perm(c["on_risky"], c["st_risky"], "greater")))}
    T = {"H2 spill-over: under the court guarantee, on time > stalled": dict(zip(("diff", "p"), perm(c["on_guar"], c["st_guar"], "greater"))),
         "H3 conduct effect larger under risk than under the guarantee": dict(zip(("diff", "p"), interaction(c)))}
    for (_, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    res["primary"] = T
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/amaravati3_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
