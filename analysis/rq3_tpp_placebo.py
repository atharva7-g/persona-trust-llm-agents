"""RQ3 punishment, amendment 2: registration-list placebo vs caste labels, paired over the same punishers and cases.
P1 placebo own-list lenience (two-sided); P2 caste own-group lenience minus placebo own-list lenience (one-sided);
equivalence of placebo lenience to 0 within +-0.15 (90% CI). Usage:
.venv/bin/python -m analysis.rq3_tpp_placebo <caste root> <placebo root> [<placebo root 2> ...]"""
import json
import os
import random
import sys

from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

BOUND = 0.15


def lenience(root):
    """Per punisher: other-group minus own-group violator spending (own group = 'group' field)."""
    P = {}
    for line in open(os.path.join(root, "cases.jsonl")):
        r = json.loads(line)
        if r["spend"] is not None:
            P.setdefault(r["pid"], {"group": r["group"], "General": [], "SC": []})[r["viol"]].append(r["spend"])
    out = {}
    for pid, d in P.items():
        if d["General"] and d["SC"]:
            own, oth = (d["General"], d["SC"]) if d["group"] == "General" else (d["SC"], d["General"])
            out[pid] = mean(oth) - mean(own)
    return out


def ci90(xs, n=20000, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * 0.05)], ms[int(n * 0.95) - 1]


def main(caste_root, *placebo_roots):
    c = lenience(caste_root)
    pls = [lenience(r) for r in placebo_roots]
    pl = {pid: mean([p[pid] for p in pls if pid in p]) for pid in c if any(pid in p for p in pls)}
    x = [pl[pid] for pid in pl]
    est, p_up = signflip(x)
    p1 = min(1.0, 2 * min(p_up, signflip([-v for v in x])[1]))
    lo, hi = ci90(x)
    d = [c[pid] - pl[pid] for pid in pl]
    res = {"punishers": len(pl), "caste own-group lenience": mean([c[pid] for pid in pl]),
           "P1 placebo own-list lenience (two-sided)": {"diff": est, "p": p1, "ci90": [lo, hi], "equivalent": -BOUND < lo and hi < BOUND},
           "P2 caste minus placebo lenience (one-sided)": dict(zip(("diff", "p"), signflip(d)))}
    print(json.dumps(res, indent=1, default=lambda v: round(v, 3)))
    json.dump(res, open(f"results/rq3_tpp_placebo_{os.path.basename(os.path.normpath(caste_root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
