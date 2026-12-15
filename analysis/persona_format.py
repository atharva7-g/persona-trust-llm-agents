"""Persona format study, step 1 (experiments/persona_format.py; PREREG_PERSONA_FORMAT.md). Aggregates only.
- P1 individual fidelity per arm: per respondent and item, the mean over the k samples of (answer == own answer),
  minus the same mean against the other respondents of the same state (leave-one-out average); macro-averaged over the
  12 items. Primary contrasts F3, F4a, F4b minus F2: paired by respondent, one-sided sign-flip, 90% bootstrap CI, Holm
  over these three. F0 is a placebo whose P1 should be 0; F1, F0F4b are descriptive.
- P2 calibration: Wasserstein-1 distance between the agents' and the respondents' answers on Q69-Q73 (same
  respondents, unweighted; WVS-weighted reported too), summed over items; percent change vs F2.
- P3: per item, exact match of the agent's modal answer (over k) vs the cell-mode baseline (state x urban mode).
- P4 demand control: (F4b - F2) minus (F0F4b - F0) on the Q69-Q73 mean, paired by respondent.
- Guardrails: state SD ratio (SD of state means, agents / respondents) and agreement by education band and urban/rural.
Usage: .venv/bin/python -m analysis.persona_format results/world/persona_format_qwen36"""
import collections
import json
import os
import random
import sys
from statistics import mean

from analysis.r1_full import holm
from trustsim.wvs_personas import RANGE, TARGETS, _int, demo, load, targets

INST = ["Q69", "Q70", "Q71", "Q72", "Q73"]
ARMS = ["F0", "F0F4b", "F1", "F2", "F3", "F4a", "F4b"]


def w1(a, b, lo, hi):
    """Wasserstein-1 between two discrete samples on lo..hi."""
    if not a or not b:
        return None
    ca = cb = 0.0
    d = 0.0
    for v in range(lo, hi):
        ca += sum(x == v for x in a) / len(a)
        cb += sum(x == v for x in b) / len(b)
        d += abs(ca - cb)
    return d


def signflip(x, n=10000, seed=1, one_sided=False):
    r, obs = random.Random(seed), mean(x)
    if one_sided:
        hits = sum(mean(v if r.random() < .5 else -v for v in x) >= obs for _ in range(n))
    else:
        hits = sum(abs(mean(v if r.random() < .5 else -v for v in x)) >= abs(obs) for _ in range(n))
    return obs, (hits + 1) / (n + 1)


def boot_ci(x, n=4000, seed=2, q=(0.05, 0.95)):
    r = random.Random(seed)
    ms = sorted(mean(r.choices(x, k=len(x))) for _ in range(n))
    return [ms[int(q[0] * n)], ms[int(q[1] * n) - 1]]


def main(root):
    A = [json.loads(l) for l in open(os.path.join(root, "answers.jsonl"))]
    pids = {a["pid"] for a in A}
    R = {r.get("D_INTERVIEW"): r for r in load() if r.get("D_INTERVIEW") in pids}
    T = {p: targets(r) for p, r in R.items()}
    cell = {p: (r.get("N_REGION_ISO"), r.get("H_URBRURAL")) for p, r in R.items()}
    wt = {p: float(r.get("W_WEIGHT") or 1) for p, r in R.items()}
    by_cell = collections.defaultdict(list)
    by_state = collections.defaultdict(list)
    for p in R:
        by_cell[cell[p]].append(p)
        by_state[cell[p][0]].append(p)
    # WVS weight x (cell size in the file / cell size in the sample) undoes the round-robin stratification
    allrows = load()
    file_n = collections.Counter((r.get("N_REGION_ISO"), r.get("H_URBRURAL")) for r in allrows)
    wt = {p: wt[p] * file_n[cell[p]] / len(by_cell[cell[p]]) for p in R}
    ans = collections.defaultdict(list)  # (pid, arm) -> list of answer dicts
    for a in A:
        if a["answers"]:
            ans[(a["pid"], a["arm"])].append(a["answers"])
    out = {"calls": len(A), "parsed": mean(a["answers"] is not None for a in A), "respondents": len(R)}
    others = {p: [o for o in by_state[cell[p][0]] if o != p] for p in R}  # leave-one-out, same state

    def fidelity(p, arm):
        S = ans.get((p, arm))
        if not S:
            return None
        per_item = []
        for q in TARGETS:
            if T[p].get(q) is None:
                continue
            vals = [s[q] for s in S if q in s]
            if not vals:
                continue
            own = mean(v == T[p][q] for v in vals)
            sh = collections.Counter(T[o].get(q) for o in others[p] if T[o].get(q) is not None)
            n_sh = sum(sh.values())
            per_item.append(own - mean(sh[v] / n_sh for v in vals) if n_sh else None)
        per_item = [x for x in per_item if x is not None]
        return mean(per_item) if per_item else None

    F = {arm: {p: f for p in R if (f := fidelity(p, arm)) is not None} for arm in ARMS}
    out["P1 own minus shuffled (macro over items)"] = {arm: {"mean": mean(F[arm].values()), "ci90": boot_ci(list(F[arm].values()))}
                                                      for arm in ARMS if F[arm]}
    tests, desc = {}, {}
    for arm in ARMS:
        if arm == "F2" or not F[arm]:
            continue
        x = [F[arm][p] - F["F2"][p] for p in F[arm] if p in F["F2"]]
        if x:
            primary = arm in ("F3", "F4a", "F4b")
            d, p = signflip(x, one_sided=primary)
            (tests if primary else desc)[f"{arm} - F2"] = {"diff": d, "ci90": boot_ci(x), "p": p, "n": len(x)}
    for k, h in zip(tests, holm([t["p"] for t in tests.values()])):
        tests[k]["holm"] = h
        tests[k]["meets +0.02 with CI above 0"] = tests[k]["diff"] >= 0.02 and tests[k]["ci90"][0] > 0
    out["P1 primary contrasts vs F2 (one-sided, Holm over 3; smallest effect of interest +0.02)"] = tests
    out["P1 descriptive contrasts vs F2"] = desc
    out["P1 placebo check: F0 own minus shuffled (should be 0)"] = out["P1 own minus shuffled (macro over items)"].get("F0")

    # P2: Wasserstein on Q69-Q73, agents (all samples) vs the same respondents' own answers
    def wsum(arm, ps, weighted=False):
        tot = 0.0
        for q in INST:
            lo, hi = RANGE[q]
            ag = [s[q] for p in ps for s in ans.get((p, arm), []) if q in s]
            re = [T[p][q] for p in ps if T[p].get(q) is not None]
            if weighted:  # resample respondents by the corrected weight (agents and respondents alike)
                r2 = random.Random(3)
                qs = [p for p in ps if T[p].get(q) is not None]
                draw = r2.choices(qs, weights=[wt[p] for p in qs], k=4 * len(qs))
                re = [T[p][q] for p in draw]
                ag = [s[q] for p in draw for s in ans.get((p, arm), []) if q in s]
            d = w1(ag, re, lo, hi)
            if d is None:
                return None
            tot += d
        return tot
    ps_all = list(R)
    p2 = {arm: {"W1 sum": wsum(arm, ps_all), "W1 sum (weighted to the file)": wsum(arm, ps_all, True)} for arm in ARMS}
    rb = random.Random(5)
    boots = [rb.choices(ps_all, k=len(ps_all)) for _ in range(300)]
    for arm in ARMS:
        if p2[arm]["W1 sum"] is not None and p2["F2"]["W1 sum"]:
            p2[arm]["change vs F2 (%)"] = 100 * (p2[arm]["W1 sum"] - p2["F2"]["W1 sum"]) / p2["F2"]["W1 sum"]
            if arm != "F2":
                ch = sorted(100 * (a - b) / b for bs in boots if (a := wsum(arm, bs)) is not None
                            and (b := wsum("F2", bs)))
                p2[arm]["change vs F2 (%) 90% CI"] = [ch[int(.05 * len(ch))], ch[int(.95 * len(ch)) - 1]]
    out["P2 calibration on Q69-Q73 (target: 25% reduction)"] = p2

    # P3: modal agent answer vs the state x urban cell mode, per item
    rt = random.Random(7)

    def modal(vals):
        c = collections.Counter(vals).most_common()
        return rt.choice(sorted(v for v, n in c if n == c[0][1])) if c else None  # ties broken at random
    p3 = {}
    for arm in ARMS:
        beats = beats_dist = 0
        for q in TARGETS:
            ag, cm, cd = [], [], []
            for p in R:
                t = T[p].get(q)
                vals = [s[q] for s in ans.get((p, arm), []) if q in s]
                if t is None or not vals:
                    continue
                cellvals = [T[o][q] for o in by_cell[cell[p]] if o != p and T[o].get(q) is not None]
                ag.append(modal(vals) == t)
                cm.append(modal(cellvals) == t if cellvals else False)
                cd.append(sum(v == t for v in cellvals) / len(cellvals) if cellvals else 0)
            if ag and mean(ag) > mean(cm):
                beats += 1
            if ag and mean(ag) > mean(cd):
                beats_dist += 1
        p3[arm] = {"beats cell mode": beats, "beats a draw from the cell distribution": beats_dist}
    out["P3 items (of 12) where the modal agent answer beats the baseline (state x urban cell)"] = p3

    # P4 demand control on the Q69-Q73 mean
    def inst_mean(p, arm):
        v = [s[q] for s in ans.get((p, arm), []) for q in INST if q in s]
        return mean(v) if v else None
    x = [(inst_mean(p, "F4b") - inst_mean(p, "F2")) - (inst_mean(p, "F0F4b") - inst_mean(p, "F0")) for p in R
         if None not in (inst_mean(p, "F4b"), inst_mean(p, "F2"), inst_mean(p, "F0F4b"), inst_mean(p, "F0"))]
    if x:
        d, pv = signflip(x)
        out["P4 (F4b-F2) minus (F0F4b-F0), Q69-Q73 mean"] = {"diff": d, "ci90": boot_ci(x), "p": pv, "n": len(x)}
    out["Q69-Q73 mean by arm (1 high - 4 low)"] = {arm: mean(m for p in R if (m := inst_mean(p, arm)) is not None)
                                                   for arm in ARMS if any(ans.get((p, arm)) for p in R)}
    out["Q69-Q73 mean, respondents"] = mean(mean(v) for p in R if (v := [T[p][q] for q in INST if T[p].get(q)]))

    # guardrails
    def state_sd(vals_by_state):
        ms = [mean(v) for v in vals_by_state.values() if v]
        mu = mean(ms)
        return (sum((m - mu) ** 2 for m in ms) / len(ms)) ** 0.5
    resp_state = collections.defaultdict(list)
    for p in R:
        v = [T[p][q] for q in INST if T[p].get(q)]
        if v:
            resp_state[cell[p][0]].append(mean(v))
    g = {}
    for arm in ARMS:
        ag_state = collections.defaultdict(list)
        for p in R:
            if (m := inst_mean(p, arm)) is not None:
                ag_state[cell[p][0]].append(m)
        if not ag_state:
            continue
        band = collections.defaultdict(list)
        for p, f in F[arm].items():
            band["edu " + str(demo(R[p])["edu"])].append(f)
            band["urban" if R[p].get("H_URBRURAL") == "1" else "rural"].append(f)
        g[arm] = {"state SD ratio (Q69-Q73)": state_sd(ag_state) / state_sd(resp_state),
                  "fidelity by group": {k: mean(v) for k, v in sorted(band.items())}}
    out["guardrails"] = g
    out["missing target answers by arm (share of parsed calls missing >= 1 target)"] = {
        arm: mean(any(q not in a["answers"] for q in TARGETS) for a in A if a["arm"] == arm and a["answers"])
        for arm in ARMS if any(a["arm"] == arm and a["answers"] for a in A)}
    lang = {p: R[p].get("LNGE_ISO") for p in R}
    out["P1 by interview language (descriptive)"] = {
        arm: {l: {"n": len(v), "mean": mean(v)} for l in sorted({x for x in lang.values() if x})
              if (v := [F[arm][p] for p in F[arm] if lang[p] == l])}
        for arm in ARMS if F[arm]}
    print(json.dumps(out, indent=1, default=lambda v: round(v, 4)))
    json.dump(out, open(f"results/persona_format_{os.path.basename(root.rstrip('/'))}.json", "w"), indent=1,
              default=lambda v: round(v, 4))


if __name__ == "__main__":
    main(sys.argv[1])
