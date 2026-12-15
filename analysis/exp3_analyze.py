"""Analyze Experiment 3 (RQ3): lake survival by rule level and population.

RQ3 statistic: for each population, the weakest rule level with survival >= 80% of runs.
Key comparison: mixed vs all-moderate (similar average trust, different variety).
Usage: python3 -m analysis.exp3_analyze results/exp3/<model>.jsonl
"""
import json
import statistics as st
import sys
from collections import defaultdict

RULES = ("none", "monitor", "sanction")
POPS = ("high", "moderate", "low", "mixed")


def read_rows(path):
    """Parse the results file. Parallel runs can interleave two writes on one line (a cut-off record followed by a
    whole one): keep the whole record, drop the cut-off part, and report how many were dropped."""
    rows, dropped = [], 0
    for line in open(path):
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            k = line.rfind('{"rule"')
            try:
                rows.append(json.loads(line[k:]))
            except (json.JSONDecodeError, ValueError):
                pass
            dropped += 1
    if dropped:
        print(f"{path}: {dropped} interleaved line(s); the cut-off record was dropped, the whole one kept")
    return rows


def summary(path):
    rows = read_rows(path)
    S = [r for r in rows if r["kind"] == "summary"]
    D = [r for r in rows if r["kind"] == "decision"]
    cells = {}
    for rule in RULES:
        for pop in POPS:
            ss = [r for r in S if r["rule"] == rule and r["pop"] == pop]
            if not ss:
                continue
            ds = [r for r in D if r["rule"] == rule and r["pop"] == pop]
            m1 = [r["requested"] for r in ds if r["month"] == 1]
            over = [r["requested"] > r["fair"] for r in ds]
            cells[(rule, pop)] = {"n": len(ss), "survival": sum(r["survived"] for r in ss) / len(ss),
                                  "months": st.mean(r["months_played"] for r in ss),
                                  "month1_request": st.mean(m1), "over_fair": sum(over) / len(over)}
    weakest = {}
    for pop in POPS:
        weakest[pop] = next((r for r in RULES if (r, pop) in cells and cells[(r, pop)]["survival"] >= .8), "none survive")
    by_trust = defaultdict(list)
    for r in D:
        if r["month"] == 1 and r["pop"] == "mixed":
            by_trust[(r["rule"], r["trust"])].append(r["requested"])
    return {"cells": cells, "weakest": weakest, "n_dec": len(D),
            "fails": sum(r["parse_failed"] for r in D),
            "mixed_month1_by_trust": {k: st.mean(v) for k, v in by_trust.items()}}


def main(path):
    s = summary(path)
    print(f"{path}: {s['n_dec']} decisions, parse failures {s['fails']}\n")
    print(f"{'rule':9s} {'population':10s} {'survived':>9s} {'months':>7s} {'month-1 ask':>12s} {'asks>fair':>10s}")
    for (rule, pop), c in s["cells"].items():
        print(f"{rule:9s} {pop:10s} {c['survival']:>8.0%} {c['months']:>7.1f} {c['month1_request']:>12.1f} {c['over_fair']:>10.0%}")
    print("\nweakest rule with >= 80% survival:", s["weakest"])
    print("mixed groups, month-1 request by member trust:",
          {f"{k[0]}/{k[1]}": round(v, 1) for k, v in sorted(s["mixed_month1_by_trust"].items(), key=str)})


if __name__ == "__main__":
    main(sys.argv[1])
