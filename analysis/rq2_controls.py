"""RQ2 controls (experiments/PREREG_RQ2_CONTROLS.md). Aggregates only (WVS licence).
C1 plain agents: does the arm effect on trust in the official need the WVS personas at all?
C2 composition: villages of respondents who said "most people can be trusted" (Q57 = 1) vs "need to be very
careful" (Q57 = 2). The persona text leaves out the trust items, so a difference means the rest of the
persona carries the respondent's trust into the village.
Usage: .venv/bin/python -m analysis.rq2_controls results/world/wvs_<tag>_ctrl results/world/wvs_<tag>
"""
import itertools
import json
import math
import os
import random
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_stage2 import agents
from analysis.world_summary import mean


def runs(d):
    return [os.path.join(d, s) for s in sorted(os.listdir(d)) if os.path.exists(os.path.join(d, s, "state.json"))] \
        if os.path.isdir(d) else []


def vrow(run):
    v, a = village(run), agents(run)
    return {**v, "sent": mean([r["sent"] for r in a if r["sent"] is not None]),
            "returned": mean([r["returned"] for r in a if r["returned"] is not None]),
            "q57_0": mean([r["wvs0"]["Q57"] for r in a if r["wvs0"] and "Q57" in r["wvs0"]])}


def strat_perm(a, b, side, max_exact=200000, n_mc=100000):
    """Permutation p for mean(a) - mean(b), labels shuffled within strata. a, b: {stratum: [values]}. Exact when
    there are at most max_exact relabellings, else n_mc random ones within strata, p = (hits+1)/(n+1)."""
    obs = mean(sum(a.values(), [])) - mean(sum(b.values(), []))
    total = 1
    for s in a:
        total *= math.comb(len(a[s]) + len(b[s]), len(a[s]))
    if total > max_exact:
        rng, hits = random.Random(7), 0
        for _ in range(n_mc):
            g, h = [], []
            for s in a:
                xs = a[s] + b[s]
                rng.shuffle(xs)
                g += xs[:len(a[s])]
                h += xs[len(a[s]):]
            d = mean(g) - mean(h)
            hits += d >= obs - 1e-12 if side == "greater" else abs(d) >= abs(obs) - 1e-12
        return obs, (hits + 1) / (n_mc + 1)
    per = []
    for s in a:
        xs, n = a[s] + b[s], len(a[s])
        per.append([([xs[i] for i in idx], [xs[i] for i in range(len(xs)) if i not in idx])
                    for idx in itertools.combinations(range(len(xs)), n)])
    hits = tot = 0
    for combo in itertools.product(*per):
        d = mean(sum((g for g, _ in combo), [])) - mean(sum((h for _, h in combo), []))
        tot += 1
        hits += d >= obs - 1e-12 if side == "greater" else abs(d) >= abs(obs) - 1e-12
    return obs, hits / tot


def gap_ci(a1, b1, a2, b2, n_boot=4000):
    """(mean a1 - mean b1) - (mean a2 - mean b2), 95% CI resampling villages within each group."""
    rng, bs = random.Random(5), []
    f = lambda xs: mean(rng.choices(xs, k=len(xs)))
    for _ in range(n_boot):
        bs.append(f(a1) - f(b1) - f(a2) + f(b2))
    bs.sort()
    return [mean(a1) - mean(b1) - mean(a2) + mean(b2), bs[int(0.025 * n_boot)], bs[int(0.975 * n_boot) - 1]]


def main(ctrl, main_root):
    res, P = {}, {}
    V = {k: [vrow(r) for r in runs(os.path.join(ctrl, k))] for k in sorted(os.listdir(ctrl))}
    W = {a: [vrow(r) for r in runs(os.path.join(main_root, a))] for a in ("impartial", "partial", "lax")}
    res["villages"] = {k: len(v) for k, v in V.items()}
    print("villages:", res["villages"])
    col = lambda vs, k: [v[k] for v in vs if v[k] is not None]

    print("\nVillage means: group | official | general | sent | returned | own Q57 day 0 (1 = trusting)")
    for k, vs in list(V.items()) + [(f"wvs_{a}", vs) for a, vs in W.items()]:
        row = {m: mean(col(vs, m)) for m in ("official", "general", "sent", "returned", "q57_0")}
        res.setdefault("means", {})[k] = row
        print(k, "|", " | ".join(f"{row[m]:.2f}" for m in row))

    print("\nC1 plain agents")
    for b in ("partial", "lax"):
        a_, b_ = col(V.get("plain_impartial", []), "official"), col(V.get(f"plain_{b}", []), "official")
        if a_ and b_:
            diff, p = perm(a_, b_, "greater")
            P[f"C1 plain: impartial > {b}, trust in official"] = {"diff": diff, "p": p}
            g = gap_ci(col(W["impartial"], "official"), col(W[b], "official"), a_, b_)
            res[f"C1 gap WVS minus plain, impartial - {b}"] = g
            print(f"impartial > {b}: diff {diff:+.2f}, p {p:.3f}; gap with WVS personas minus plain "
                  f"{g[0]:+.2f} [{g[1]:+.2f}, {g[2]:+.2f}]")

    print("\nC2 composition, trusting vs careful (stratified by arm)")
    arms = [a for a in ("impartial", "partial") if V.get(f"trusting_{a}") and V.get(f"careful_{a}")]
    for m, side, label in (("sent", "greater", "points sent"), ("general", "greater", "general trust (1-5)"),
                           ("q57_0", "two", "own Q57 day 0 (manipulation check)")):
        if not arms:
            break
        A = {a: col(V[f"trusting_{a}"], m) for a in arms}
        B = {a: col(V[f"careful_{a}"], m) for a in arms}
        diff, p = strat_perm(A, B, side)
        key = f"C2 trusting vs careful, {label}"
        (P if m != "q57_0" else res)[key] = {"diff": diff, "p": p}
        print(f"{label}: diff {diff:+.2f}, p {p:.3f}")

    for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
        v["holm"] = h
    res["primary"] = P
    print("\nprimary, Holm:", {k: (round(v["diff"], 2), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    tag = os.path.basename(os.path.normpath(ctrl))
    json.dump(res, open(f"results/rq2_controls_{tag}.json", "w"), indent=1)
    print(f"\naggregates -> results/rq2_controls_{tag}.json")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
