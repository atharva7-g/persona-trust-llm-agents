"""Stated trust at the lake (experiments/PREREG_RQ1_STATED_TRUST_LAKE.md). Lake-only villages with monitoring and no
sanctions; trusting vs careful WVS agents, trust answers shown or not. Village level: persona catch / fair share, days the
lake lasted, collapse. Usage: .venv/bin/python -m analysis.rq1_lake_trust results/world/wvs_rq1t_qwen
"""
import json
import os
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_controls import gap_ci, runs
from analysis.world_summary import load, mean


def vrow(run):
    v = village(run)
    state, days, _ = load(run)
    left = [d["lake"]["left"] if "left" in d["lake"] else 0 for d in days if "lake" in d]  # 0 once collapsed
    return {"catch": v["catch"], "collapsed": v["collapsed"], "min_left": min(left) if left else None,
            "official": v["official"], "general": v["general"]}


def main(root):
    V = {c: [vrow(r) for r in runs(os.path.join(root, c))] for c in
         ("trusting_shown", "careful_shown", "trusting_hidden", "careful_hidden")}
    col = lambda c, k: [float(v[k]) for v in V[c] if v[k] is not None]
    res = {"villages": {c: len(v) for c, v in V.items()},
           "means": {c: {k: mean(col(c, k)) for k in ("catch", "collapsed", "min_left", "general")} for c in V if V[c]}}
    for c, m in res["means"].items():
        print(c, {k: round(x, 3) for k, x in m.items()})
    P = {}
    if V["trusting_shown"] and V["careful_shown"]:
        P["L1: shown, careful > trusting on catch / fair share"] = dict(zip(("diff", "p"), perm(col("careful_shown", "catch"), col("trusting_shown", "catch"), "greater")))
        P["L2: shown, careful < trusting on fish left at the low point"] = dict(zip(("diff", "p"), perm(col("careful_shown", "min_left"), col("trusting_shown", "min_left"), "less")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
    if all(V.values()):
        res["L3: (careful - trusting) catch, shown minus hidden"] = gap_ci(col("careful_shown", "catch"), col("trusting_shown", "catch"),
                                                                           col("careful_hidden", "catch"), col("trusting_hidden", "catch"))
    res["primary"] = P
    print({k: (round(v["diff"], 3), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    json.dump(res, open(f"results/rq1_lake_trust_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
