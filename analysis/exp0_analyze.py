"""Analyze Experiment 0 against the pass criteria in PLAN.md.

Pass: (1) implicit framing: mean(send | high) - mean(send | low) >= 2 points, 95% CI excludes 0;
      (2) questionnaire scores ordered high > moderate > low.
Bootstrap resamples whole personas (base characters) within each cell, then samples within
persona, so the CI reflects persona-to-persona variation, not just repeated sampling.
Usage: python3 -m analysis.exp0_analyze results/exp0/qwen2.5_7b.jsonl
"""
import json
import random
import statistics as st
import sys
from collections import defaultdict

LEVELS = ("high", "moderate", "low")


def load(path):
    rows = [json.loads(l) for l in open(path)]
    data = defaultdict(lambda: defaultdict(list))  # (task, framing, level) -> base -> values
    fails = defaultdict(int)
    for r in rows:
        if r["value"] is None:
            fails[r["task"]] += 1
            continue
        v = r["value"] if r["task"] == "trust_game" else r["value"]["score"]
        data[(r["task"], r["framing"], r["trust"])][r["base"]].append(v)
    return rows, data, fails


def cell_mean(by_base):
    return st.mean(v for vs in by_base.values() for v in vs)


def boot_mean(by_base, rng):
    bases = list(by_base)
    vals = []
    for b in rng.choices(bases, k=len(bases)):
        vals += rng.choices(by_base[b], k=len(by_base[b]))
    return st.mean(vals)


def diff_ci(a, b, n=4000, seed=0):
    rng = random.Random(seed)
    ds = sorted(boot_mean(a, rng) - boot_mean(b, rng) for _ in range(n))
    return cell_mean(a) - cell_mean(b), ds[int(0.025 * n)], ds[int(0.975 * n)]


def main(path):
    rows, data, fails = load(path)
    print(f"{path}: {len(rows)} records; unparseable after 3 attempts: {dict(fails) or 0}")
    retries = sum(r["n_attempts"] > 1 for r in rows)
    print(f"records needing a re-ask: {retries}\n")

    for task, unit in (("trust_game", "points sent (0-10)"), ("its", "trust score (1-5)")):
        print(f"== {task}: mean {unit} ==")
        base = data[(task, "none", None)]
        print(f"  no persona: {cell_mean(base):.2f}  (n={sum(map(len, base.values()))})")
        for fr in ("explicit", "implicit"):
            means = {lv: cell_mean(data[(task, fr, lv)]) for lv in LEVELS}
            sds = {lv: st.pstdev([v for vs in data[(task, fr, lv)].values() for v in vs]) for lv in LEVELS}
            d, lo, hi = diff_ci(data[(task, fr, "high")], data[(task, fr, "low")])
            print(f"  {fr:9s} " + "  ".join(f"{lv}={means[lv]:.2f}±{sds[lv]:.2f}" for lv in LEVELS)
                  + f"   high-low = {d:+.2f} [95% CI {lo:+.2f}, {hi:+.2f}]")
        print()

    print("== per-persona mean points sent (implicit | explicit) ==")
    for b in ("c0", "c1", "c2", "c3"):
        cells = []
        for lv in LEVELS:
            imp = st.mean(data[("trust_game", "implicit", lv)][b])
            exp = st.mean(data[("trust_game", "explicit", lv)][b])
            cells.append(f"{lv}: {imp:.1f} | {exp:.1f}")
        print(f"  {b}: " + "   ".join(cells))
    print()

    print("== SES (secondary attribute), points sent, implicit framing ==")
    ses = defaultdict(list)
    for r in rows:
        if r["task"] == "trust_game" and r["framing"] == "implicit" and r["value"] is not None:
            ses[r["ses"]].append(r["value"])
    print("  " + "  ".join(f"{k}={st.mean(v):.2f}" for k, v in sorted(ses.items())) + "\n")

    print("== pass criteria ==")
    d, lo, hi = diff_ci(data[("trust_game", "implicit", "high")], data[("trust_game", "implicit", "low")])
    c1 = d >= 2 and lo > 0
    print(f"  [{'PASS' if c1 else 'FAIL'}] implicit high-low send gap >= 2 and CI excludes 0: {d:+.2f} [{lo:+.2f}, {hi:+.2f}]")
    for fr in ("implicit", "explicit"):
        m = [cell_mean(data[("its", fr, lv)]) for lv in LEVELS]
        ok = m[0] > m[1] > m[2]
        print(f"  [{'PASS' if ok else 'FAIL'}] {fr} questionnaire ordered high > moderate > low: "
              + " > ".join(f"{x:.2f}" for x in m))
    de, _, _ = diff_ci(data[("trust_game", "explicit", "high")], data[("trust_game", "explicit", "low")])
    print(f"  label leakage indicator: explicit gap {de:+.2f} vs implicit gap {d:+.2f} "
          f"(implicit retains {100 * d / de:.0f}% of explicit effect)" if de else "")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/exp0/qwen2.5_7b.jsonl")
