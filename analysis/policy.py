"""Policy options across models (experiments/PREREG_POLICY.md; review/policy_review_2026-12-01.md).
Usage:
  .venv/bin/python -m analysis.policy pilot results/world/policy_qwen36_pilot
  .venv/bin/python -m analysis.policy model results/world/policy_qwen36            (per-model tests: gates, T1, T4)
  .venv/bin/python -m analysis.policy across results/world/policy_qwen36 results/world/policy_gemma4 ...   (T2, T3)
Persona-level, paired by persona; permutation (sign-flip) and bootstrap over personas. Aggregates only in the output."""
import json
import os
import random
import sys
from collections import defaultdict
from statistics import mean, pstdev

TRUST = ["ALLOT", "DELAY", "MON", "LAW"]
LADDER_TOP = 90000  # "none" is coded above the top step (80000)


def load(root):
    return [json.loads(l) for l in open(os.path.join(root, "cells.jsonl"))]


def rupees(v):
    return None if v is None else (LADDER_TOP if v == "none" else v)


def cellmeans(R, record, field, persona=True):
    """persona -> arm -> mean over draws of the field."""
    acc = defaultdict(lambda: defaultdict(list))
    for r in R:
        if r["record"] != record or r["persona"] != persona:
            continue
        v = rupees(r[field]) if field == "min_annuity" else r[field]
        if v is not None:
            acc[r["pid"]][r["arm"]].append(v)
    return {p: {a: mean(v) for a, v in d.items()} for p, d in acc.items()}


def diffs(M, a, b):
    return [d[a] - d[b] for d in M.values() if a in d and b in d]


def signflip(x, n=10000, seed=0, one_sided=False):
    if not x:
        return {"diff": None, "n": 0, "p": None}
    rng, obs = random.Random(seed), mean(x)
    hits = 0
    for _ in range(n):
        s = mean(v if rng.random() < 0.5 else -v for v in x)
        hits += (s >= obs) if one_sided else (abs(s) >= abs(obs))
    return {"diff": obs, "n": len(x), "p": (hits + 1) / (n + 1)}


def ci90(x, n=4000, seed=1):
    rng = random.Random(seed)
    bs = sorted(mean(rng.choices(x, k=len(x))) for _ in range(n))
    return [bs[int(0.05 * n)], bs[int(0.95 * n)]]


def holm(tests):
    order = sorted(tests, key=lambda k: tests[k]["p"])
    m, run = len(order), 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (m - i) * tests[k]["p"]))
        tests[k]["holm"] = run
    return tests


def pilot(root):
    """Pilot gates (fixed before the pilot was read): chance parsed >= 90%; recall correct >= 70%; mean chance under P0
    <= 8.5 (no ceiling); report the SD of within-persona differences (trust arm minus P0) for the sample size."""
    R = load(root)
    parsed = mean(r["chance"] is not None for r in R)
    rec = [r["recall_ok"] for r in R if r["recall_ok"] is not None]
    M = cellmeans(R, "actual", "chance")
    p0 = [d["P0"] for d in M.values() if "P0" in d]
    sds = [pstdev(diffs(M, k, "P0")) for k in TRUST if len(diffs(M, k, "P0")) > 2]
    out = {"cells": len(R), "chance parsed": parsed, "ladder parsed": mean(r["min_annuity"] is not None for r in R),
           "pool parsed": mean(r["pool"] is not None for r in R), "recall correct": mean(rec) if rec else None,
           "delay item correct": mean([r["delay_ok"] for r in R if r["delay_ok"] is not None] or [0]),
           "mean chance by arm": {a: mean([d[a] for d in M.values() if a in d]) for a in sorted({a for d in M.values() for a in d})},
           "pool share by arm": {a: mean([r["pool"] == "yes" for r in R if r["arm"] == a and r["pool"]] or [0])
                                 for a in sorted({r["arm"] for r in R})},
           "SD of within-persona differences (trust arms vs P0)": mean(sds) if sds else None}
    out["gates"] = {"parse >= 0.9": parsed >= 0.9, "recall >= 0.7": bool(rec) and mean(rec) >= 0.7,
                    "P0 chance <= 8.5": bool(p0) and mean(p0) <= 8.5}
    return out


def model(root):
    R = load(root)
    out = {"cells": len(R), "chance parsed": mean(r["chance"] is not None for r in R)}
    for rec in ("actual", "stalled", "on_time"):
        M = cellmeans(R, rec, "chance")
        out[f"mean chance by arm ({rec})"] = {a: mean([d[a] for d in M.values() if a in d])
                                             for a in sorted({a for d in M.values() for a in d})}
    M, L = cellmeans(R, "actual", "chance"), cellmeans(R, "actual", "min_annuity")
    pl, pl_r = diffs(M, "PL", "P0"), diffs(L, "PL", "P0")
    out["G1 placebo (90% CI within +-0.5 points; +-Rs 2,500)"] = {
        "chance": {"diff": mean(pl), "ci90": ci90(pl), "equivalent": -0.5 < ci90(pl)[0] and ci90(pl)[1] < 0.5},
        "rupees": {"diff": mean(pl_r), "ci90": ci90(pl_r), "equivalent": -2500 < ci90(pl_r)[0] and ci90(pl_r)[1] < 2500}}
    g2 = {k: signflip(diffs(M, k, "CT"), one_sided=True) for k in TRUST}
    out["G2 binding beats cheap talk (one-sided, any)"] = {"tests": g2, "passed": any(t["p"] < 0.05 for t in g2.values())}
    m40c = mean([r["pool"] == "yes" for r in R if r["record"] == "actual" and r["arm"] == "M40" and r["pool"]] or [0])
    p0c = mean([r["pool"] == "yes" for r in R if r["record"] == "actual" and r["arm"] == "P0" and r["pool"]] or [0])
    best = max(TRUST, key=lambda k: mean(diffs(M, k, "P0")))
    out["G3 money vs trust (report)"] = {"consent M40 minus P0": m40c - p0c, "chance M40 minus P0": mean(diffs(M, "M40", "P0")),
                                         "chance best trust option minus P0": mean(diffs(M, best, "P0")), "best": best}
    t1 = {f"{k} vs P0 (chance)": signflip(diffs(M, k, "P0")) for k in TRUST}
    t1.update({f"{k} vs CT (chance)": signflip(diffs(M, k, "CT")) for k in TRUST})
    out["T1 per model (Holm over 8)"] = holm(t1)
    out["T1 rupees (lowest annuity, trust option minus P0; descriptive)"] = {k: mean(diffs(L, k, "P0")) for k in TRUST}
    St, On = cellmeans(R, "stalled", "chance"), cellmeans(R, "on_time", "chance")
    t4 = {}
    for k in TRUST:
        x = [St[p][k] - St[p]["P0"] - (On[p][k] - On[p]["P0"]) for p in St if p in On and all(a in St[p] and a in On[p] for a in (k, "P0"))]
        t4[f"{k}: effect under stalled minus under on-time"] = signflip(x)
    out["T4 record dependence (Holm over 4)"] = holm(t4)
    out["no-persona means (actual)"] = {a: mean(v) for a, v in _np(R).items()}
    out["consent by arm (actual, descriptive)"] = {a: mean([r["pool"] == "yes" for r in R if r["record"] == "actual" and r["arm"] == a and r["pool"]] or [0])
                                                   for a in ["P0", "PL", "CT"] + TRUST + ["M40"]}
    out["recall correct"] = mean([r["recall_ok"] for r in R if r["recall_ok"] is not None] or [0])
    return out


def _np(R):
    acc = defaultdict(list)
    for r in R:
        if not r["persona"] and r["record"] == "actual" and r["chance"] is not None:
            acc[r["arm"]].append(r["chance"])
    return acc


def across(roots, n_perm=4000, n_boot=2000):
    """T2: model x option interaction on delta (same personas in every model); equivalence of pairwise differences.
    T3: bootstrap probability each model ranks each option first; probability two models pick the same best option."""
    names = [os.path.basename(r.rstrip("/")) for r in roots]
    Ms = [cellmeans(load(r), "actual", "chance") for r in roots]
    common = sorted(set.intersection(*[set(p for p, d in M.items() if all(a in d for a in TRUST + ["P0"])) for M in Ms]))
    D = {p: [[M[p][k] - M[p]["P0"] for k in TRUST] for M in Ms] for p in common}  # persona -> model -> option

    def stat(D):
        S = 0.0
        for j in range(len(TRUST)):
            col = [mean(D[p][m][j] for p in D) for m in range(len(Ms))]
            S += sum((c - mean(col)) ** 2 for c in col)
        return S
    obs, rng, hits = stat(D), random.Random(0), 0
    for _ in range(n_perm):
        Dp = {}
        for p in D:
            rows = [list(r) for r in D[p]]
            for j in range(len(TRUST)):
                col = [rows[m][j] for m in range(len(Ms))]
                rng.shuffle(col)
                for m in range(len(Ms)):
                    rows[m][j] = col[m]
            Dp[p] = rows
        hits += stat(Dp) >= obs
    out = {"models": names, "personas in common": len(common),
           "delta by model (chance, option minus P0)": {names[m]: {k: mean(D[p][m][j] for p in D) for j, k in enumerate(TRUST)}
                                                        for m in range(len(Ms))},
           "T2 model x option interaction": {"stat": obs, "p": (hits + 1) / (n_perm + 1)}}
    eq = {}
    for a in range(len(Ms)):
        for b in range(a + 1, len(Ms)):
            for j, k in enumerate(TRUST):
                x = [D[p][a][j] - D[p][b][j] for p in D]
                lo, hi = ci90(x)
                eq[f"{names[a]} vs {names[b]}: {k}"] = {"diff": mean(x), "ci90": [lo, hi], "agree (within +-0.5)": -0.5 < lo and hi < 0.5}
    out["equivalence of option effects"] = eq
    first = [defaultdict(int) for _ in Ms]
    same = defaultdict(int)
    for _ in range(n_boot):
        s = rng.choices(common, k=len(common))
        tops = []
        for m in range(len(Ms)):
            eff = [mean(D[p][m][j] for p in s) for j in range(len(TRUST))]
            t = TRUST[max(range(len(TRUST)), key=lambda j: eff[j])]
            first[m][t] += 1
            tops.append(t)
        for a in range(len(Ms)):
            for b in range(a + 1, len(Ms)):
                same[f"{names[a]} vs {names[b]}"] += tops[a] == tops[b]
    out["T3 P(option ranked first)"] = {names[m]: {k: first[m][k] / n_boot for k in TRUST} for m in range(len(Ms))}
    out["T3 P(same best option)"] = {k: v / n_boot for k, v in same.items()}
    return out


if __name__ == "__main__":
    mode, roots = sys.argv[1], sys.argv[2:]
    res = pilot(roots[0]) if mode == "pilot" else model(roots[0]) if mode == "model" else across(roots)
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    tag = "_".join(os.path.basename(r.rstrip("/")) for r in roots)
    json.dump(res, open(f"results/policy_{mode}_{tag}.json", "w"), indent=1)
