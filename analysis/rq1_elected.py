"""RQ1 elected vs appointed official (experiments/PREREG_RQ1_ELECTED.md). Day-10 trust in the official, village level.
Usage: .venv/bin/python -m analysis.rq1_elected results/world/wvs_rq1e_qwen
"""
import json
import os
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_controls import gap_ci, runs
from analysis.world_summary import mean


def main(root):
    V = {c: [village(r) for r in runs(os.path.join(root, c))] for c in
         ("elected_impartial", "appointed_impartial", "elected_partial", "appointed_partial")}
    col = lambda c, k: [v[k] for v in V[c] if v[k] is not None]
    res = {"villages": {c: len(v) for c, v in V.items()},
           "means": {c: {k: mean(col(c, k)) for k in ("official", "general", "rules")} for c in V if V[c]}}
    for c, m in res["means"].items():
        print(c, {k: round(x, 2) for k, x in m.items()})
    P = {}
    if all(V.values()):
        P["E1: partial official, elected vs appointed (two-sided)"] = dict(zip(("diff", "p"), perm(col("elected_partial", "official"), col("appointed_partial", "official"), "two")))
        P["E2: impartial official, elected vs appointed (two-sided)"] = dict(zip(("diff", "p"), perm(col("elected_impartial", "official"), col("appointed_impartial", "official"), "two")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
        res["E3: trust lost to partiality, appointed minus elected (impartial - partial gap)"] = gap_ci(
            col("appointed_impartial", "official"), col("appointed_partial", "official"),
            col("elected_impartial", "official"), col("elected_partial", "official"))
    res["primary"] = P
    print({k: (round(v["diff"], 2), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    print({k: [round(x, 2) for x in v] for k, v in res.items() if k.startswith("E3")})
    json.dump(res, open(f"results/rq1_elected_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
