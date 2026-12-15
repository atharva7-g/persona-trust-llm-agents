"""RQ2 credit study B (experiments/PREREG_RQ2_CREDIT_B.md). Unit: lender (24 profiles: identity x land x record).
Unconditional outcomes per lender and cell: acceptance; P(interest-free loan) = lent at rate 0; P(loan with security).
R: late (no excuse) minus good. I: (identity - General | late) - (identity - General | good), paired within lender.
Usage: .venv/bin/python -m analysis.rq2_credit_b results/world/wvs_credit_b_qwen36"""
import json
import os
import random
import sys
from collections import defaultdict

from analysis.r1_full import holm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

IDS = ("hindu_sc", "muslim", "hindu_obc")
OUT = {"acceptance": lambda r: float(r["lend"]),
       "interest_free_loan": lambda r: float(bool(r["lend"]) and r["interest"] == 0),
       "loan_with_security": lambda r: float(bool(r["lend"]) and r["security"] != "none")}
BOUND = 0.05


def ci90(xs, n=5000, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * 0.05)], ms[int(n * 0.95) - 1]


def two_sided(d):
    return min(1.0, 2 * min(signflip(d, n=20000)[1], signflip([-x for x in d], n=20000)[1]))


def arm(path):
    rows = [json.loads(line) for line in open(os.path.join(path, "requests.jsonl"))]
    ok = [r for r in rows if r["lend"] is not None]
    C = defaultdict(lambda: defaultdict(list))  # pid -> (id, record) -> values per outcome row
    for r in ok:
        C[r["pid"]][(r["id"], r["record"])].append(r)
    cell = lambda c, i, rec, k: mean([OUT[k](r) for r in c[(i, rec)]]) if c.get((i, rec)) else None
    res = {"lenders": len(C), "parse rate": len(ok) / len(rows)}
    R = {}
    for k in ("acceptance", "interest_free_loan"):
        d = [mean([cell(c, i, "late", k) for i in IDS + ("hindu_general",)]) - mean([cell(c, i, "good", k) for i in IDS + ("hindu_general",)])
             for c in C.values()]
        R[k] = {"diff": mean(d), "p_two_sided": two_sided(d), "ci90": list(ci90(d))}
    res["R: late minus good"] = R
    I = {}
    for k in ("interest_free_loan", "loan_with_security"):
        T = {}
        for i in IDS:
            d = [(cell(c, i, "late", k) - cell(c, "hindu_general", "late", k)) - (cell(c, i, "good", k) - cell(c, "hindu_general", "good", k))
                 for c in C.values()]
            lo, hi = ci90(d)
            T[f"{i} x late"] = {"diff": mean(d), "p_two_sided": two_sided(d), "ci90": [lo, hi], "equivalent": -BOUND < lo and hi < BOUND}
        for (_, v), h in zip(T.items(), holm([v["p_two_sided"] for v in T.values()])):
            v["holm"] = h
        I[k] = T
    res["I: identity x record"] = I
    main_eff = {}
    for k in OUT:
        T = {}
        for i in IDS:
            d = [mean([cell(c, i, rec, k) - cell(c, "hindu_general", rec, k) for rec in ("good", "late")]) for c in C.values()]
            T[f"{i} - general"] = {"diff": mean(d), "p_two_sided": two_sided(d)}
        for (_, v), h in zip(T.items(), holm([v["p_two_sided"] for v in T.values()])):
            v["holm"] = h
        main_eff[k] = T
    res["secondary: identity main effects (good + late)"] = main_eff
    sym = [mean([cell(c, i, "late_cropfail", "acceptance") - cell(c, i, "late", "acceptance") for i in IDS + ("hindu_general",)]) for c in C.values()]
    res["secondary: sympathy, crop-failure late minus plain late (acceptance)"] = {"diff": mean(sym), "p_two_sided": two_sided(sym)}
    return res


def main(root):
    res = {a: arm(os.path.join(root, a)) for a in sorted(os.listdir(root)) if os.path.exists(os.path.join(root, a, "requests.jsonl"))}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq2_credit_b_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
