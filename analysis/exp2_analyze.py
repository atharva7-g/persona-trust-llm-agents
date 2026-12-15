"""Analyze Experiment 2 (RQ2): commitment rate and personal vs general trust.

Run-level metrics (one run = one persona x condition x seed, 10 rounds):
  stay_rate   -- share of rounds the agent chose STAY (commitment)
  send_known  -- mean points sent to Partner K (personal trust)
  send_stranger -- mean points sent to strangers (general trust)
Predictions (Yamagishi, Cook & Watabe 1998):
  P1 stay_rate(noprotect) > stay_rate(protect)
  P2 stay_rate(high) < stay_rate(low), without protection
  P3 the P2 gap shrinks under protection
Usage: python3 -m analysis.exp2_analyze results/exp2/<model>.jsonl
"""
import json
import random
import statistics as st
import sys
from collections import defaultdict


def load(path):
    rows = [json.loads(l) for l in open(path)]
    runs = defaultdict(list)
    for r in rows:
        runs[(r["pid"], r["trust"], r["cond"], r["seed"])].append(r)
    metrics = []
    for (pid, trust, cond, seed), rs in runs.items():
        stay = [r for r in rs if r["choice"] == "STAY"]
        sw = [r for r in rs if r["choice"] == "SWITCH"]
        metrics.append({"pid": pid, "trust": trust, "cond": cond, "seed": seed,
                        "stay_rate": len(stay) / len(rs),
                        "send_known": st.mean(r["send"] for r in stay) if stay else None,
                        "send_stranger": st.mean(r["send"] for r in sw) if sw else None,
                        "earned": sum(r["earned"] for r in rs)})
    return rows, metrics


def boot(xs, n=4000, seed=0):
    rng = random.Random(seed)
    ms = sorted(st.mean(rng.choices(xs, k=len(xs))) for _ in range(n))
    return st.mean(xs), ms[int(.025 * n)], ms[int(.975 * n)]


def boot_diff(a, b, n=4000, seed=0):
    rng = random.Random(seed)
    ds = sorted(st.mean(rng.choices(a, k=len(a))) - st.mean(rng.choices(b, k=len(b))) for _ in range(n))
    return st.mean(a) - st.mean(b), ds[int(.025 * n)], ds[int(.975 * n)]


def sel(metrics, key, **kw):
    return [m[key] for m in metrics if all(m[k] == v for k, v in kw.items()) and m[key] is not None]


def summary(path):
    rows, M = load(path)
    out = {"n_rows": len(rows), "parse_failed": sum(r["parse_failed"] for r in rows), "cells": {}}
    for cond in ("noprotect", "protect"):
        for trust in ("high", "moderate", "low", None):
            out["cells"][(cond, trust)] = {k: boot(sel(M, k, cond=cond, trust=trust))
                                           for k in ("stay_rate", "send_known", "send_stranger")
                                           if sel(M, k, cond=cond, trust=trust)}
    personas = [m for m in M if m["trust"] is not None]
    out["P1"] = boot_diff(sel(personas, "stay_rate", cond="noprotect"), sel(personas, "stay_rate", cond="protect"))
    gap = {}
    for cond in ("noprotect", "protect"):
        gap[cond] = boot_diff(sel(M, "stay_rate", cond=cond, trust="high"), sel(M, "stay_rate", cond=cond, trust="low"), seed=1)
    out["P2"] = gap["noprotect"]
    out["P2_protect"] = gap["protect"]
    rng = random.Random(2)
    a = {c: (sel(M, "stay_rate", cond=c, trust="high"), sel(M, "stay_rate", cond=c, trust="low")) for c in gap}
    ds = []
    for _ in range(4000):
        g = {c: st.mean(rng.choices(a[c][0], k=len(a[c][0]))) - st.mean(rng.choices(a[c][1], k=len(a[c][1]))) for c in a}
        ds.append(abs(g["noprotect"]) - abs(g["protect"]))
    ds.sort()
    out["P3"] = (abs(gap["noprotect"][0]) - abs(gap["protect"][0]), ds[100], ds[3899])
    # personal vs general trust within agent
    pg = [m["send_known"] - m["send_stranger"] for m in personas
          if m["cond"] == "noprotect" and m["send_known"] is not None and m["send_stranger"] is not None]
    out["personal_minus_general"] = boot(pg) if pg else None
    return out


def main(path):
    s = summary(path)
    print(f"{path}: {s['n_rows']} decisions, parse failures {s['parse_failed']}\n")
    print(f"{'condition':10s} {'trust':9s} {'STAY rate':>22s} {'sent to K':>22s} {'sent to stranger':>22s}")
    for (cond, trust), c in s["cells"].items():
        f = lambda k: f"{c[k][0]:.2f} [{c[k][1]:.2f},{c[k][2]:.2f}]" if k in c else "—"
        print(f"{cond:10s} {str(trust):9s} {f('stay_rate'):>22s} {f('send_known'):>22s} {f('send_stranger'):>22s}")
    print()
    for k, lab in (("P1", "P1 STAY(noprotect) - STAY(protect), personas"),
                   ("P2", "P2 STAY(high) - STAY(low), no protection [predict < 0]"),
                   ("P2_protect", "   STAY(high) - STAY(low), protection"),
                   ("P3", "P3 |gap noprotect| - |gap protect| [predict > 0]")):
        d, lo, hi = s[k]
        print(f"  {lab:58s} {d:+.2f} [{lo:+.2f}, {hi:+.2f}]")
    if s["personal_minus_general"]:
        d, lo, hi = s["personal_minus_general"]
        print(f"  {'sent to K - sent to stranger (same agent, no protection)':58s} {d:+.2f} [{lo:+.2f}, {hi:+.2f}]")


if __name__ == "__main__":
    main(sys.argv[1])
