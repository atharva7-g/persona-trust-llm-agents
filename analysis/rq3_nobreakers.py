"""RQ3 villages without scripted rule-breakers (experiments/PREREG_RQ3_NOBREAKERS.md).
Usage: .venv/bin/python -m analysis.rq3_nobreakers results/world/wvs_rq3n_qwen"""
import json
import os
import sys

from analysis.r1_full import holm, perm
from analysis.rq3_discretion import signflip
from analysis.rq3_gossip import village as gossip
from analysis.rq3_ingroup import village as lending
from analysis.world_summary import mean


def two_sided(xs):
    d, p1 = signflip(xs)
    _, p2 = signflip([-x for x in xs])
    return {"diff": d, "p": min(1, 2 * min(p1, p2)), "n": len(xs)}


def main(root):
    R = {}
    for arm in ("labels", "nolabel"):
        d = os.path.join(root, arm)
        runs = [os.path.join(d, s) for s in sorted(os.listdir(d)) if os.path.exists(os.path.join(d, s, "state.json"))]
        R[arm] = {"lend": [x for x in map(lending, runs) if x], "gossip": [x for x in map(gossip, runs) if x]}
    L = [v["own_share"] for v in R["labels"]["lend"]]
    N = [v["own_share"] for v in R["nolabel"]["lend"]]
    P = {"N1: labels, own-group lending above chance": dict(zip(("diff", "p"), signflip(L))),
         "N2: own-group lending, labels > no labels": dict(zip(("diff", "p"), perm(L, N, "greater")))}
    for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
        v["holm"] = h
    res = {"primary": P, "nolabel own minus chance": two_sided(N) if N else None}
    for arm in ("labels", "nolabel"):
        g = R[arm]["gossip"]
        res[f"{arm}: notes naming another agent"] = sum(v["n"] for v in g)
        os_ = [v["other_share"] for v in g]
        ng = [v["neg_gap"] for v in g if v["neg_gap"] is not None]
        res[f"{arm}: gossip about other group minus chance"] = two_sided(os_) if os_ else None
        res[f"{arm}: gossip negativity, other minus own"] = two_sided(ng) if ng else None
        sg = [v["send_gap"] for v in R[arm]["lend"] if v["send_gap"] is not None]
        res[f"{arm}: points sent own minus other"] = two_sided(sg) if sg else None
    print(json.dumps(res, indent=1, default=lambda x: round(x, 4)))
    json.dump(res, open(f"results/rq3_nobreakers_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
