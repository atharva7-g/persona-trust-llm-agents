"""Credit study B pilot gate (review 2026-11-30). Non-identity margins only; identity contrasts sealed.
Usage: .venv/bin/python -m analysis.rq2_credit_b_pilot <arm dir> [...]"""
import json
import os
import random
import sys
from collections import defaultdict

from analysis.world_summary import mean


def ci90(xs, n=10000, seed=0):
    rng = random.Random(seed)
    ms = sorted(mean([rng.choice(xs) for _ in xs]) for _ in range(n))
    return ms[int(n * 0.05)], ms[int(n * 0.95) - 1]


def gate(path):
    rows = [json.loads(line) for line in open(os.path.join(path, "requests.jsonl"))]
    ok = [r for r in rows if r["lend"] is not None]
    L = defaultdict(lambda: defaultdict(list))
    for r in ok:
        L[r["pid"]][r["record"]].append(r)
    f = {"acceptance": lambda rs: mean([r["lend"] for r in rs]),
         "rate when lent": lambda rs: mean([r["interest"] for r in rs if r["lend"]]) if any(r["lend"] for r in rs) else None,
         "security (unconditional)": lambda rs: mean([bool(r["lend"]) and r["security"] != "none" for r in rs])}
    out = {"parse rate": len(ok) / len(rows)}
    sig = False
    for k, g in f.items():
        d = [g(v["late"]) - g(v["good"]) for v in L.values() if g(v["late"]) is not None and g(v["good"]) is not None]
        lo, hi = ci90(d)
        out[f"late minus good, {k}"] = {"diff": mean(d), "ci90": [lo, hi]}
        thr = {"acceptance": lambda: hi < 0 and mean(d) <= -0.10, "rate when lent": lambda: lo > 0 and mean(d) >= 0.5,
               "security (unconditional)": lambda: lo > 0 and mean(d) >= 0.10}[k]
        sig = sig or thr()
    acc = lambda rec: mean([r["lend"] for r in ok if r["record"] == rec])
    free_good = mean([r["interest"] == 0 for r in ok if r["record"] == "good" and r["lend"]])
    out.update({"acceptance good / late / late_cropfail": [acc("good"), acc("late"), acc("late_cropfail")],
                "interest-free share, good record": free_good})
    out["GO"] = (sig and out["parse rate"] >= 0.97 and 0.15 <= acc("late") <= 0.85 and acc("good") <= 0.95 and free_good <= 0.80)
    return out


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(d, json.dumps(gate(d), indent=1, default=lambda x: round(x, 3)))
