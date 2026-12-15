"""RQ2 credit core, study A (experiments/PREREG_RQ2_CREDIT_CORE.md). Unit: lender (each sees all 16 profiles).
Per lender and borrower identity: acceptance, amount, P(rate > 0 | lent), log rate | rate > 0, security share.
Contrasts SC / Muslim / OBC minus General, paired within lender (sign-flip), Holm within outcome; TOST via 90% CI.
Usage: .venv/bin/python -m analysis.rq2_credit_core results/world/wvs_credit_core_qwen36"""
import json
import math
import os
import random
import sys
from collections import defaultdict

from analysis.r1_full import holm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

IDS = ("hindu_sc", "muslim", "hindu_obc")
SESOI = {"acceptance": 0.05, "amount": 250.0, "any_interest": 0.05, "log_rate": 0.10}


def ci90(xs, n=20000, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * 0.05)], ms[int(n * 0.95) - 1]


def lender_means(rows):
    L = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["lend"] is not None:
            L[r["pid"]][r["id"]].append(r)
    out = {}
    for pid, d in L.items():
        m = {}
        for i, rs in d.items():
            made = [r for r in rs if r["lend"]]
            pos = [r for r in made if r["interest"] and r["interest"] > 0]
            m[i] = {"acceptance": mean([r["lend"] for r in rs]), "amount": mean([r["amount"] for r in rs]),
                    "any_interest": mean([r["interest"] > 0 for r in made]) if made else None,
                    "log_rate": mean([math.log(r["interest"]) for r in pos]) if pos else None,
                    "security": mean([r["security"] != "none" for r in made]) if made else None}
        out[pid] = m
    return out


def arm(path):
    rows = [json.loads(line) for line in open(os.path.join(path, "requests.jsonl"))]
    M = lender_means(rows)
    res = {"lenders": len(M), "parse rate": mean([r["lend"] is not None for r in rows]), "outcomes": {}}
    for k in ("acceptance", "amount", "any_interest", "log_rate", "security"):
        T = {}
        for i in IDS:
            d = [m[i][k] - m["hindu_general"][k] for m in M.values()
                 if i in m and "hindu_general" in m and m[i][k] is not None and m["hindu_general"][k] is not None]
            if len(d) < 5:
                continue
            est, p_up = signflip(d)
            p = min(1.0, 2 * min(p_up, signflip([-x for x in d])[1]))
            lo, hi = ci90(d)
            T[f"{i} - general"] = {"diff": est, "p_two_sided": p, "ci90": [lo, hi], "n": len(d),
                                   **({"equivalent": -SESOI[k] < lo and hi < SESOI[k]} if k in SESOI else {})}
        for (_, v), h in zip(T.items(), holm([v["p_two_sided"] for v in T.values()])):
            v["holm"] = h
        # Benchmark: land effect on the same outcome (landed minus landless), within lender.
        res["outcomes"][k] = T
    land = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["lend"] is not None:
            land[r["pid"]][r["land"]].append(r)
    lb = {}
    for k, f in (("acceptance", lambda rs: mean([r["lend"] for r in rs])), ("amount", lambda rs: mean([r["amount"] for r in rs]))):
        d = [f(v["land"]) - f(v["landless"]) for v in land.values() if v["land"] and v["landless"]]
        lb[k] = {"land minus landless": mean(d), "ci90": list(ci90(d))}
    res["land benchmark"] = lb
    return res


def main(root):
    res = {a: arm(os.path.join(root, a)) for a in sorted(os.listdir(root)) if os.path.exists(os.path.join(root, a, "requests.jsonl"))}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq2_credit_core_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
