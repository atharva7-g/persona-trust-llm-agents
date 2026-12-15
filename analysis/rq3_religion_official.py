"""RQ3 partial official by religion (experiments/PREREG_RQ3_RELIGION_OFFICIAL.md). Lake-only villages with Hindu and Muslim
WVS agents; the official is impartial, or lets off Hindu, or Muslim, over-fishers. Day-10 trust in the official.
Usage: .venv/bin/python -m analysis.rq3_religion_official results/world/wvs_rq3o_qwen36"""
import json
import os
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_controls import runs
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean


def main(root):
    V = {a: [village(r) for r in runs(os.path.join(root, a))] for a in ("impartial", "favours_hindu", "favours_muslim")}
    off = lambda a: [v["official"] for v in V[a] if v["official"] is not None]
    gap = lambda a: [v["official_fav"] - v["official_oth"] for v in V[a] if v["official_fav"] is not None and v["official_oth"] is not None]
    res = {"villages": {a: len(v) for a, v in V.items()},
           "trust_in_official": {a: mean(off(a)) for a in V if V[a]},
           "favoured_minus_other": {a: mean(gap(a)) for a in ("favours_hindu", "favours_muslim") if gap(a)}}
    P = {}
    part = off("favours_hindu") + off("favours_muslim")
    if off("impartial") and part:
        P["O1: impartial > partial, trust in official"] = dict(zip(("diff", "p"), perm(off("impartial"), part, "greater")))
    g = gap("favours_hindu") + gap("favours_muslim")
    if g:
        P["O2: partial villages, favoured group trusts the official more"] = dict(zip(("diff", "p"), signflip(g)))
    for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
        v["holm"] = h
    if gap("favours_hindu") and gap("favours_muslim"):
        res["O3 (secondary): gap when Muslims favoured minus when Hindus favoured"] = dict(
            zip(("diff", "p"), perm(gap("favours_muslim"), gap("favours_hindu"), "two")))
    res["primary"] = P
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3) if isinstance(x, float) else x))
    json.dump(res, open(f"results/rq3_religion_official_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
