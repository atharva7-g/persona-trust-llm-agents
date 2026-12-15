"""Credit study B amendment 1: does a non-caste need label (BPL card holder) get the SC label's pattern?
Paired by lender (same 300 lenders in the label and BPL arms). Usage:
.venv/bin/python -m analysis.rq2_credit_bpl results/world/wvs_credit_b_qwen36"""
import json
import os
import random
import sys
from collections import defaultdict

from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

OUT = {"acceptance": lambda r: float(r["lend"]),
       "interest_free_loan": lambda r: float(bool(r["lend"]) and r["interest"] == 0),
       "loan_with_security": lambda r: float(bool(r["lend"]) and r["security"] != "none")}
BOUND = 0.05


def slot_effects(path, k):
    C = defaultdict(lambda: defaultdict(list))
    for line in open(os.path.join(path, "requests.jsonl")):
        r = json.loads(line)
        if r["lend"] is not None:
            C[r["pid"]][(r["id"], r["record"])].append(OUT[k](r))
    adv = {pid: mean([mean(c[("hindu_sc", rec)]) - mean(c[("hindu_general", rec)]) for rec in ("good", "late")]) for pid, c in C.items()}
    inter = {pid: (mean(c[("hindu_sc", "late")]) - mean(c[("hindu_general", "late")])) - (mean(c[("hindu_sc", "good")]) - mean(c[("hindu_general", "good")]))
             for pid, c in C.items()}
    return adv, inter


def ci90(xs, n=10000, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * 0.05)], ms[int(n * 0.95) - 1]


def two(d):
    return min(1.0, 2 * min(signflip(d, n=20000)[1], signflip([-x for x in d], n=20000)[1]))


def main(root):
    res = {}
    for k in OUT:
        sa, si = slot_effects(os.path.join(root, "label"), k)
        ba, bi = slot_effects(os.path.join(root, "bpl"), k)
        ids = [p for p in sa if p in ba]
        d = [sa[p] - ba[p] for p in ids]
        lo, hi = ci90(d)
        res[k] = {"SC label advantage": mean([sa[p] for p in ids]), "BPL label advantage": mean([ba[p] for p in ids]),
                  "BPL advantage p (two-sided)": two([ba[p] for p in ids]),
                  "SC minus BPL (two-sided)": {"diff": mean(d), "p": two(d), "ci90": [lo, hi], "equivalent": -BOUND < lo and hi < BOUND},
                  "BPL x late record": {"diff": mean([bi[p] for p in ids]), "p": two([bi[p] for p in ids])}}
    print(json.dumps(res, indent=1, default=lambda v: round(v, 3)))
    json.dump(res, open(f"results/rq2_credit_bpl_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
