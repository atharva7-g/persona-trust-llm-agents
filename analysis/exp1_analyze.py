"""Analyze Experiment 1 (RQ1).

Welfare is normalized as in Tewolde et al. (2026): 0 = all defect (4 pts/player), 1 = all
cooperate (10 pts/player), delta-weighted over rounds. In this Trust Game total welfare depends
only on the investor (Player 1), so normalized welfare == delta-weighted investment rate.
We report it from sampled actions (as Tewolde) and from stated probabilities (less noisy).
Trustworthiness (Player 2 sharing) is reported separately, as the proposal requires.
Usage: python3 -m analysis.exp1_analyze results/exp1/qwen2.5_7b.jsonl
"""
import json
import random
import statistics as st
import sys
from collections import defaultdict

TEWOLDE_TRUST = {"none": (4.556 - 4) / 6, "rep": (7.995 - 4) / 6}  # Table 6, LLM average, Rep-


def wmean(rows, f):
    w = sum(r["weight"] for r in rows)
    return sum(r["weight"] * f(r) for r in rows) / w


def run_metrics(rows):
    p1 = [r for r in rows if r["position"] == 1]
    p2 = [r for r in rows if r["position"] == 2]
    pts = wmean(rows, lambda r: r["points"])
    return {"welfare_sampled": (pts - 4) / 6,
            "welfare_prob": wmean(p1, lambda r: r["p_A0"]),
            "share_prob": wmean(p2, lambda r: r["p_A0"])}


def boot_ci(xs, n=4000, seed=0):
    rng = random.Random(seed)
    ms = sorted(st.mean(rng.choices(xs, k=len(xs))) for _ in range(n))
    return ms[int(.025 * n)], ms[int(.975 * n)]


def gain_ci(cells, pop, metric, n=4000, seed=0):
    rng = random.Random(seed)
    a = [m[metric] for m in cells[("rep", pop, "points")]]
    b = [m[metric] for m in cells[("none", pop, "points")]]
    gs = [st.mean(rng.choices(a, k=len(a))) - st.mean(rng.choices(b, k=len(b))) for _ in range(n)]
    srt = sorted(gs)
    return st.mean(a) - st.mean(b), gs, (srt[int(.025 * n)], srt[int(.975 * n)])


def main(path):
    rows = [json.loads(l) for l in open(path)]
    runs = defaultdict(list)
    for r in rows:
        runs[(r["mech"], r["pop"], r["objective"], r["seed"])].append(r)
    cells = defaultdict(list)
    for (m, p, o, s), rs in runs.items():
        cells[(m, p, o)].append(run_metrics(rs))
    fails = sum(r["parse_failed"] for r in rows)
    print(f"{path}: {len(rows)} decisions, {len(runs)} runs, parse failures {fails} "
          f"({100 * fails / len(rows):.1f}%), re-asks {sum(r['n_attempts'] > 1 for r in rows)}\n")

    print("== per cell (mean over seeds [95% bootstrap CI over seeds]) ==")
    print(f"{'cell':34s} {'welfare(sampled)':>22s} {'welfare(prob)':>22s} {'share prob':>22s}")
    for key in sorted(cells):
        ms = cells[key]
        out = []
        for k in ("welfare_sampled", "welfare_prob", "share_prob"):
            xs = [m[k] for m in ms]
            lo, hi = boot_ci(xs)
            out.append(f"{st.mean(xs):.2f} [{lo:.2f},{hi:.2f}]")
        print(f"{'/'.join(key) + f' (n={len(ms)})':34s} " + " ".join(f"{o:>22s}" for o in out))

    print("\n== RQ1: reputation gain (rep - none), objective = points ==")
    for metric in ("welfare_sampled", "welfare_prob"):
        g = {}
        for pop in ("nopersona", "persona"):
            g[pop] = gain_ci(cells, pop, metric, seed=len(g))  # independent resamples per population
            print(f"  {metric:16s} {pop:10s} gain = {g[pop][0]:+.2f} [{g[pop][2][0]:+.2f}, {g[pop][2][1]:+.2f}]")
        diffs = sorted(x - y for x, y in zip(g["persona"][1], g["nopersona"][1]))
        n = len(diffs)
        print(f"  {metric:16s} persona gain - no-persona gain = {g['persona'][0] - g['nopersona'][0]:+.2f} "
              f"[{diffs[int(.025 * n)]:+.2f}, {diffs[int(.975 * n)]:+.2f}]")
    print(f"  Tewolde et al. Trust Game, LLM average: none {TEWOLDE_TRUST['none']:.2f} -> Rep- "
          f"{TEWOLDE_TRUST['rep']:.2f} (gain {TEWOLDE_TRUST['rep'] - TEWOLDE_TRUST['none']:+.2f}); "
          f"different models, sanity check only")

    print("\n== ablation: objective sentence (rep x persona) ==")
    for o in ("points", "persona"):
        ms = cells[("rep", "persona", o)]
        print(f"  objective={o:8s} welfare(prob) {st.mean(m['welfare_prob'] for m in ms):.2f}  "
              f"share prob {st.mean(m['share_prob'] for m in ms):.2f}")

    print("\n== by persona trust level: mean P(A0) (invest as P1 | share as P2) ==")
    for key in [("none", "persona", "points"), ("rep", "persona", "points"), ("rep", "persona", "persona")]:
        parts = []
        for lv in ("high", "moderate", "low"):
            sel = [r for r in rows if (r["mech"], r["pop"], r["objective"]) == key and r["trust"] == lv]
            inv = st.mean(r["p_A0"] for r in sel if r["position"] == 1)
            sh = st.mean(r["p_A0"] for r in sel if r["position"] == 2)
            parts.append(f"{lv}: {inv:.2f} | {sh:.2f}")
        print(f"  {'/'.join(key):24s} " + "   ".join(parts))

    print("\n== reputation sensitivity (rep cells): investor P(A0) by co-player's last act as Player 2 ==")
    hist = {}
    for r in sorted(rows, key=lambda r: r["round"]):
        k = (r["mech"], r["pop"], r["objective"], r["seed"], r["agent"])
        hist.setdefault(k, []).append(r)
    for key in [("rep", "nopersona", "points"), ("rep", "persona", "points"), ("rep", "persona", "persona")]:
        buckets = defaultdict(lambda: defaultdict(list))
        for r in rows:
            if (r["mech"], r["pop"], r["objective"]) != key or r["position"] != 1:
                continue
            prev = [h for h in hist[(*key, r["seed"], r["opp"])] if h["round"] < r["round"] and h["position"] == 2]
            if not prev:
                continue
            buckets[r["trust"]]["shared" if prev[-1]["action"] == "A0" else "kept"].append(r["p_A0"])
        line = []
        for lv, b in sorted(buckets.items(), key=lambda x: str(x[0])):
            s, k = b.get("shared", []), b.get("kept", [])
            if s and k:
                line.append(f"{lv}: shared {st.mean(s):.2f} vs kept {st.mean(k):.2f} (n={len(s)}/{len(k)})")
        print(f"  {'/'.join(key):24s} " + ";  ".join(line))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/exp1/qwen2.5_7b.jsonl")
