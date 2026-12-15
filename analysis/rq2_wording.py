"""RQ2 wording robustness (experiments/PREREG_RQ2_CONTROLS.md, amendment 2). Stage 2 villages with wording b vs the
standard wording (stage 2 Qwen villages, seeds 1-15). Aggregates only (WVS licence).
Also used for the mechanism test (amendment 3): the same tests with the digest villages as "b" and name "digest".
Usage: .venv/bin/python -m analysis.rq2_wording results/world/wvs_qwen_wording results/world/wvs_qwen_all [name]
"""
import json
import os
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_controls import gap_ci, runs
from analysis.world_summary import mean


def main(b_root, a_root, name="wording"):
    off = lambda root, arm: [village(r)["official"] for r in runs(os.path.join(root, arm))]
    B = {arm: off(b_root, arm) for arm in ("impartial", "partial", "lax")}
    A = {arm: off(a_root, arm) for arm in ("impartial", "partial", "lax")}
    res = {"villages": {"b": {k: len(v) for k, v in B.items()}, "a": {k: len(v) for k, v in A.items()}},
           "means": {"b": {k: mean(v) for k, v in B.items()}, "a": {k: mean(v) for k, v in A.items()}}}
    print("villages:", res["villages"]); print("trust in the official, day 10:", res["means"])
    P = {}
    for x in ("partial", "lax"):
        if B["impartial"] and B[x]:
            P[f"W{1 if x == 'partial' else 2}: wording b, impartial > {x}"] = dict(
                zip(("diff", "p"), perm(B["impartial"], B[x], "greater")))
            if A["impartial"] and A[x]:
                res[f"gap b minus a, impartial - {x}"] = gap_ci(B["impartial"], B[x], A["impartial"], A[x])
    for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
        v["holm"] = h
    res["primary"] = P
    print({k: (round(v["diff"], 2), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    print({k: [round(x, 2) for x in v] for k, v in res.items() if k.startswith("gap")})
    json.dump(res, open(f"results/rq2_{name}_{os.path.basename(os.path.normpath(b_root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
