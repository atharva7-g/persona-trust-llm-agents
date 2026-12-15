"""RQ2 meeting frequency v2 (experiments/PREREG_RQ2_MEETINGS_V2.md). Lending-only villages, two groups of 4, group
meetings every day vs every 5 days, no breakers. Day-10 survey rates every other villager.
Usage: .venv/bin/python -m analysis.rq2_meetings_v2 results/world/wvs_rq2g_qwen36"""
import json
import os
import random
import sys

from analysis.r1_full import holm, perm
from analysis.rq2_controls import runs
from analysis.rq2_values import vrow
from analysis.world_summary import load, mean

BOUND = 0.25  # equivalence bound on the 1-5 scale (Feigenberg et al. found +0.27)


def ratings(run):
    """Mean day-10 rating by rater of own-group and other-group villagers, all and never dealt with."""
    st = json.load(open(os.path.join(run, "state.json")))
    A = {a["name"]: a for a in st["agents"]}
    grp = {n: a["traits"].get("group") for n, a in A.items()}
    _, _, dec = load(run)
    last = max(d["day"] for d in dec if d["kind"] == "survey")
    out = {k: [] for k in ("own", "other", "own_never", "other_never")}
    for d in dec:
        if d["kind"] != "survey" or d["day"] != last or not isinstance(d.get("value"), dict):
            continue
        L = A[d["agent"]]["ledger"]
        for p, v in (d["value"].get("people") or {}).items():
            side = "own" if grp[p] == grp[d["agent"]] else "other"
            out[side].append(v)
            if not (L.get(p, {}).get("n_out") or L.get(p, {}).get("n_in")):
                out[side + "_never"].append(v)
    r = {k: (mean(v) if v else None) for k, v in out.items()}
    r["gap"] = r["own"] - r["other"] if r["own"] is not None and r["other"] is not None else None
    return r


def boot_ci(a, b, n=20000, level=0.90, seed=0):
    rng, ds = random.Random(seed), []
    for _ in range(n):
        ds.append(mean([rng.choice(a) for _ in a]) - mean([rng.choice(b) for _ in b]))
    ds.sort()
    return ds[int(n * (1 - level) / 2)], ds[int(n * (1 + level) / 2) - 1]


def main(root):
    V = {c: [{**vrow(r), **ratings(r)} for r in runs(os.path.join(root, c))] for c in ("often", "rare")}
    col = lambda c, k: [v[k] for v in V[c] if v.get(k) is not None]
    keys = ("own", "other", "own_never", "other_never", "gap", "returned", "sent")
    res = {"villages": {c: len(v) for c, v in V.items()},
           "means": {c: {k: mean(col(c, k)) for k in keys if col(c, k)} for c in V if V[c]}}
    P = {}
    if V["often"] and V["rare"]:
        for name, k in (("G1: trust in own-group members, often > rare", "own"),
                        ("G2: own-minus-other-group gap, often > rare", "gap"),
                        ("G3: share returned, often > rare", "returned")):
            P[name] = dict(zip(("diff", "p"), perm(col("often", k), col("rare", k), "greater")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
        lo, hi = boot_ci(col("often", "own"), col("rare", "own"))
        res[f"G1 equivalence (90% CI inside +-{BOUND})"] = {"ci90": [lo, hi], "equivalent": -BOUND < lo and hi < BOUND}
        if col("often", "own_never") and col("rare", "own_never"):
            res["secondary: own-group never dealt with, often - rare"] = dict(
                zip(("diff", "p"), perm(col("often", "own_never"), col("rare", "own_never"), "greater")))
    res["primary"] = P
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3) if isinstance(x, float) else x))
    json.dump(res, open(f"results/rq2_meetings_v2_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
