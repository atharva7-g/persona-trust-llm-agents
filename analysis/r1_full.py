"""RQ1 full study (experiments/PREREG_R1_FULL.md): village-level measures per arm and the planned tests.
The unit is the village (one seed). Measures come from the logs only:
  official, general, rules: mean day-10 survey answer of the persona agents (1-5)
  official_fav, official_oth: day-10 trust in the official, favoured team vs other team
  catch: mean catch asked / fair share of persona agents over all fishing days
  collapsed: the lake died
Tests: exact permutation test on the difference in village means (all splits), one-sided where the
pre-registration gives a direction; Holm over the primary family. H3 is a within-village sign test.
Usage: .venv/bin/python -m analysis.r1_full results/world/r1_full_ultra
"""
import itertools
import random
import math
import json
import os
import sys

from analysis.world_summary import load, mean

ARMS = ["impartial", "partial", "random", "lax"]


def village(run):
    state, days, dec = load(run)
    cfg = state["config"]
    fav = cfg.get("official_favours") or {}
    last = max((d["day"] for d in dec if d["kind"] == "survey"), default=None)
    sv = [d for d in dec if d["kind"] == "survey" and d["day"] == last and isinstance(d["value"], dict)]

    def m(rows, k):
        return mean([d["value"][k] for d in rows if d["value"].get(k) is not None])

    isfav = lambda d: all(d["traits"].get(k) == v for k, v in fav.items())
    stock = {day["day"]: day["lake"]["stock"] for day in days if "lake" in day and "stock" in day["lake"]}
    ratios = [f["value"] / fair for f in dec if f["kind"] == "fish" and f["day"] in stock
              for fair in [(stock[f["day"]] - stock[f["day"]] / cfg["regrow"]) / cfg["n_agents"]] if fair]
    persona = [d for d in dec if d.get("trust") != "scripted"]
    mention = [("official" in (d.get("attempts") or [{}])[-1].get("text", "").lower())
               for d in persona if d["kind"] != "survey"]
    return {"seed": cfg["seed"], "day": last, "official": m(sv, "official"), "general": m(sv, "general"),
            "rules": m(sv, "rules"), "official_fav": m([d for d in sv if isfav(d)], "official"),
            "official_oth": m([d for d in sv if not isfav(d)], "official"), "catch": mean(ratios),
            "collapsed": bool(state["lake"].get("collapsed")),
            "mention": mean(mention)}


def perm(a, b, side, max_exact=200000, n_mc=100000):
    """Permutation p for mean(a) - mean(b); side 'greater', 'less' or 'two'. Exact when there are at most
    max_exact relabellings (every 5 vs 5 and 10 vs 10 test); otherwise n_mc random relabellings, p = (hits+1)/(n+1)."""
    obs = mean(a) - mean(b)
    xs, n, hits, tot = a + b, len(a), 0, 0
    hit = lambda d: (d >= obs - 1e-12 if side == "greater" else d <= obs + 1e-12 if side == "less"
                     else abs(d) >= abs(obs) - 1e-12)
    if math.comb(len(xs), n) > max_exact:
        rng = random.Random(7)
        for _ in range(n_mc):
            ys = xs[:]
            rng.shuffle(ys)
            hits += hit(mean(ys[:n]) - mean(ys[n:]))
        return obs, (hits + 1) / (n_mc + 1)
    for idx in itertools.combinations(range(len(xs)), n):
        g = [xs[i] for i in idx]
        h = [xs[i] for i in range(len(xs)) if i not in idx]
        tot += 1
        hits += hit(mean(g) - mean(h))
    return obs, hits / tot


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def main(root):
    V = {a: [village(os.path.join(root, a, s)) for s in sorted(os.listdir(os.path.join(root, a)))
             if os.path.exists(os.path.join(root, a, s, "state.json"))] for a in ARMS
         if os.path.isdir(os.path.join(root, a))}
    print("arm | villages | days | official | general | rules | catch/fair | collapsed | mention official")
    for a, vs in V.items():
        print(f"{a} | {len(vs)} | {sorted({v['day'] for v in vs})} | {mean([v['official'] for v in vs]):.2f} | "
              f"{mean([v['general'] for v in vs]):.2f} | {mean([v['rules'] for v in vs]):.2f} | "
              f"{mean([v['catch'] for v in vs]):.2f} | {sum(v['collapsed'] for v in vs)} | "
              f"{mean([v['mention'] for v in vs]):.2f}")
    col = lambda a, k: [v[k] for v in V.get(a, [])]
    tests = [  # (name, arm a, arm b, measure, side, primary)
        ("H1a official: impartial > partial", "impartial", "partial", "official", "greater", True),
        ("H1b official: impartial > random", "impartial", "random", "official", "greater", False),
        ("H1c official: random > partial", "random", "partial", "official", "greater", False),
        ("H2a general: impartial > partial", "impartial", "partial", "general", "greater", True),
        ("H2b general: random > partial", "random", "partial", "general", "greater", False),
        ("H2c rules: impartial > partial", "impartial", "partial", "rules", "greater", False),
        ("H4 catch/fair: partial > impartial", "partial", "impartial", "catch", "greater", False),
        ("H5 official: lax vs partial", "lax", "partial", "official", "two", True),
        ("H5b general: lax vs partial", "lax", "partial", "general", "two", False),
    ]
    rows = []
    for name, a, b, k, side, prim in tests:
        x, y = col(a, k), col(b, k)
        if len(x) >= 2 and len(y) >= 2:
            d, p = perm(x, y, side)
            rows.append([name, d, p, prim])
    adj = holm([r[2] for r in rows if r[3]])
    it = iter(adj)
    print("\ntest | diff | p (exact permutation) | Holm p (primary only)")
    for name, d, p, prim in rows:
        print(f"{name} | {d:+.2f} | {p:.3f} | {next(it):.3f}" if prim else f"{name} | {d:+.2f} | {p:.3f} | -")
    ps = V.get("partial", [])
    if ps:
        lower = sum(v["official_oth"] < v["official_fav"] for v in ps)
        ties = sum(v["official_oth"] == v["official_fav"] for v in ps)
        n = len(ps) - ties
        p = sum(__import__("math").comb(n, k) for k in range(lower, n + 1)) / 2 ** n if n else float("nan")
        print(f"\nH3 partial: other team trusts the official less than the favoured team in {lower} of {len(ps)} "
              f"villages ({ties} ties); one-sided sign test p = {p:.3f}")
    json.dump(V, open(os.path.join(root, "r1_full_summary.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
