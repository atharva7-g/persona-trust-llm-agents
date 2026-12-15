"""Analyze the bridge experiment: high - low trust gap in P(invest) at each framing level.

Bootstrap resamples base characters within each trust level, then samples within character.
Usage: python3 -m analysis.exp1b_analyze results/exp1b/<model>.jsonl
"""
import json
import random
import statistics as st
import sys
from collections import defaultdict

from analysis.exp0_analyze import boot_mean, cell_mean

LABELS = {0: "story, amount 0-10 (= Exp 0)", 1: "story, binary choice", 2: "story, probability answer",
          3: "payoff list, named actions", 4: "payoff list, A0/A1 labels", 5: "+ 'maximize points'",
          6: "+ schema & CoT (= Exp 1)"}


def gaps(path):
    rows = [json.loads(l) for l in open(path)]
    data = defaultdict(lambda: defaultdict(list))
    fails = 0
    for r in rows:
        if r["p_invest"] is None:
            fails += 1
            continue
        data[(r["level"], r["trust"])][r["base"]].append(r["p_invest"])
    out = []
    for L in sorted({k[0] for k in data}):
        hi, lo, no = data[(L, "high")], data[(L, "low")], data[(L, None)]
        rng = random.Random(L)
        ds = sorted(boot_mean(hi, rng) - boot_mean(lo, rng) for _ in range(4000))
        out.append({"level": L, "label": LABELS[L], "high": cell_mean(hi), "low": cell_mean(lo),
                    "none": cell_mean(no), "gap": cell_mean(hi) - cell_mean(lo),
                    "lo": ds[100], "hi": ds[3899]})
    return out, len(rows), fails


def main(path):
    out, n, fails = gaps(path)
    print(f"{path}: {n} records, {fails} unparseable\n")
    print(f"{'level':40s} {'high':>5s} {'low':>5s} {'none':>5s}   gap [95% CI]")
    for o in out:
        print(f"L{o['level']} {o['label']:37s} {o['high']:5.2f} {o['low']:5.2f} {o['none']:5.2f}   "
              f"{o['gap']:+.2f} [{o['lo']:+.2f}, {o['hi']:+.2f}]")


if __name__ == "__main__":
    main(sys.argv[1])
