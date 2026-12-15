"""RQ1 memory control for the repair asymmetry (experiments/PREREG_RQ1_MEMORY.md). Arms {IP,PI}_{mem8,memfull}.
Usage: .venv/bin/python -m analysis.rq1_memory results/world/wvs_rq1m_qwen36"""
import json
import os
import random
import sys

from analysis.r1_full import holm, perm
from analysis.rq2_controls import runs
from analysis.rq2_repair import trajectory
from analysis.world_summary import mean


def changes(root, arm, lo, hi):
    """Change from day lo to day hi as a share of the room with a fixed denominator per arm (review 2026-11-30):
    IP (falls) divides by day-lo trust - 1, PI (rises) by 5 - day-lo trust; positive = the expected direction."""
    out = []
    for r in runs(os.path.join(root, arm)):
        t = trajectory(r)
        if lo in t and hi in t:
            room = (t[lo] - 1) if arm.startswith("IP") else (5 - t[lo])
            move = (t[lo] - t[hi]) if arm.startswith("IP") else (t[hi] - t[lo])
            out.append(move / room if room else 0.0)
    return out


def asym(c, m):
    return mean(c[f"IP_{m}"]) - mean(c[f"PI_{m}"])


def interaction(c, n=100000, seed=0):
    """asymmetry(mem8) - asymmetry(memfull) > 0; memory labels permuted within each arm."""
    obs, rng, k = asym(c, "mem8") - asym(c, "memfull"), random.Random(seed), 0
    for _ in range(n):
        s = {}
        for a in ("IP", "PI"):
            xs = c[f"{a}_mem8"] + c[f"{a}_memfull"]
            rng.shuffle(xs)
            m = len(c[f"{a}_mem8"])
            s[f"{a}_mem8"], s[f"{a}_memfull"] = xs[:m], xs[m:]
        k += asym(s, "mem8") - asym(s, "memfull") >= obs - 1e-12
    return obs, k / n


def max_recent(root):
    return max(len(a["recent"]) for d in os.listdir(root) for r in runs(os.path.join(root, d))
               for a in json.load(open(os.path.join(r, "state.json")))["agents"])


def main(root):
    C = {(lo, hi): {f"{a}_{m}": changes(root, f"{a}_{m}", lo, hi) for a in ("IP", "PI") for m in ("mem8", "memfull")}
         for lo, hi in ((8, 10), (8, 16))}
    T = {"M1 speed (day 8 -> 10), mem8: fall > rise, share of room": dict(zip(("diff", "p"), perm(
             C[(8, 10)]["IP_mem8"], C[(8, 10)]["PI_mem8"], "greater"))),
         "M1 amount (day 8 -> 16), mem8: fall > rise, share of room (two-sided)": dict(zip(("diff", "p"), perm(
             C[(8, 16)]["IP_mem8"], C[(8, 16)]["PI_mem8"], "two"))),
         "M2 speed asymmetry smaller with full memory (interaction)": dict(zip(("diff", "p"), interaction(C[(8, 10)])))}
    for (_, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    res = {"villages": {k: len(v) for k, v in C[(8, 16)].items()},
           "mean share of room moved": {f"{lo}->{hi}": {k: mean(v) for k, v in c.items()} for (lo, hi), c in C.items()},
           "primary": T,
           "descriptive: memfull asymmetry (speed, amount)": [asym(C[(8, 10)], "memfull"), asym(C[(8, 16)], "memfull")],
           "check: longest event list in any prompt (memfull must stay below 80)": max_recent(root)}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq1_memory_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
