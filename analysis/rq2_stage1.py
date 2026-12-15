"""RQ2 stage 1 analysis (experiments/PREREG_RQ2_STAGE1.md). Aggregates only on screen (WVS licence).
Per item: exact agreement with the respondent's own answer for the agents (full, masked, none) and for two
non-LLM baselines, both 5-fold cross-validated:
  modal: the weighted most common answer in the training folds;
  cells: the weighted most common answer among training respondents with the same demographic cell
         (sex, age band, urban, state, education band, job, income band), backing off to fewer fields
         when a cell has fewer than 5 people.
Also: weighted share trusting (agents vs respondents), state spread (flattening), agents' test-retest, probe.
Usage: .venv/bin/python -m analysis.rq2_stage1 <backend> <model tag>
"""
import glob
import json
import math
import random
import sys
from collections import defaultdict

from trustsim.wvs_personas import TARGETS

BACKOFF = [("sex", "age", "urban", "state", "edu", "job", "income"), ("sex", "age", "urban", "state", "edu"),
           ("sex", "age", "state"), ("state",), ()]
TRUSTING = {q: (lambda v: v == 1) if q == "Q57" else (lambda v: v <= 2) for q in TARGETS}
WVS7 = {"Q57": 17, "Q58": 96, "Q59": 80, "Q60": 76, "Q61": 34, "Q62": 57, "Q63": 37,
        "Q69": 67, "Q70": 75, "Q71": 65, "Q72": 42, "Q73": 74}  # weighted percent, analysis/wvs_india.py


def load(pattern):
    fs = sorted(glob.glob(pattern))
    return [json.loads(l) for l in open(fs[-1])] if fs else []


def wmode(rows, q):
    c = defaultdict(float)
    for r in rows:
        if r["targets"][q] is not None:
            c[r["targets"][q]] += r["weight"]
    return max(c, key=c.get) if c else None


def baselines(rows):
    """Cross-validated modal and demographic-cell predictions, keyed by respondent id."""
    ids = [r["id"] for r in rows]
    fold = {i: k % 5 for k, i in enumerate(random.Random(0).sample(ids, len(ids)))}
    modal, cells = {}, {}
    for f in range(5):
        train = [r for r in rows if fold[r["id"]] != f]
        test = [r for r in rows if fold[r["id"]] == f]
        idx = [defaultdict(list) for _ in BACKOFF]
        for r in train:
            for b, keys in enumerate(BACKOFF):
                idx[b][tuple(r["demo"][k] for k in keys)].append(r)
        mod = {q: wmode(train, q) for q in TARGETS}
        for r in test:
            modal[r["id"]] = mod
            pred = {}
            for q in TARGETS:
                for b, keys in enumerate(BACKOFF):
                    grp = idx[b].get(tuple(r["demo"][k] for k in keys), [])
                    if len(grp) >= 5 or not keys:
                        pred[q] = wmode(grp, q)
                        break
            cells[r["id"]] = pred
    return modal, cells


def exact(pairs, q):
    xs = [(a[q], t[q]) for a, t in pairs if a and a.get(q) is not None and t.get(q) is not None]
    return sum(a == t for a, t in xs) / len(xs) if xs else float("nan")


def rho_ci(rows, q, n_boot=1000):
    """Spearman correlation of agent and respondent answers, with a 95% bootstrap CI over respondents."""
    from analysis.world_summary import ranks
    xs = [(r["agent"][q], r["targets"][q]) for r in rows if r["agent"] and r["agent"].get(q) is not None
          and r["targets"].get(q) is not None]

    def rho(ps):
        a, b = ranks([x for x, _ in ps]), ranks([y for _, y in ps])
        ma, mb = sum(a) / len(a), sum(b) / len(b)
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
        return num / den if den else 0.0
    if len(xs) < 10:
        return float("nan"), float("nan"), float("nan")
    rng = random.Random(1)
    bs = sorted(rho(rng.choices(xs, k=len(xs))) for _ in range(n_boot))
    return rho(xs), bs[int(0.025 * n_boot)], bs[int(0.975 * n_boot) - 1]


def wshare(rows, get, q):
    num = den = 0.0
    for r in rows:
        v = (get(r) or {}).get(q)
        if v is not None:
            den += r["weight"]
            num += r["weight"] * TRUSTING[q](v)
    return 100 * num / den if den else float("nan")


def sd(xs):
    xs = [x for x in xs if not math.isnan(x)]
    m = sum(xs) / len(xs)
    return (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5


def main(backend, tag):
    C = {c: load(f"data/wvs/rq2s1_{c}_r0_{backend}_{tag}_n*.jsonl") for c in ("full", "masked", "none")}
    rep = load(f"data/wvs/rq2s1_full_r1_{backend}_{tag}_n*.jsonl")
    full = C["full"]
    if not full:
        raise SystemExit("no full-condition results")
    # Baselines are trained and cross-validated on every respondent, then scored on the agents' sample.
    modal, cells = baselines([json.loads(l) for l in open("data/wvs/personas_india.jsonl")])
    for c, rows in C.items():
        if rows:
            print(f"{c}: {len(rows)} respondents, {sum(r['agent'] is None for r in rows)} unparsed")
    print("\nitem | exact agreement: full / masked / none / modal / cells | % trusting: respondents (WVS) / full / masked / none")
    res = {}
    for q in TARGETS:
        ag = {c: exact([(r["agent"], r["targets"]) for r in rows], q) for c, rows in C.items() if rows}
        ag["modal"] = exact([(modal[r["id"]], r["targets"]) for r in full], q)
        ag["cells"] = exact([(cells[r["id"]], r["targets"]) for r in full], q)
        sh = {c: wshare(rows, lambda r: r["agent"], q) for c, rows in C.items() if rows}
        sh["respondents"] = wshare(full, lambda r: r["targets"], q)
        res[q] = {"exact": ag, "share": sh}
        f = lambda d, k: f"{d[k]:.2f}" if k in d else "-"
        g = lambda d, k: f"{d[k]:.0f}" if k in d else "-"
        print(f"{q} | {f(ag,'full')} / {f(ag,'masked')} / {f(ag,'none')} / {f(ag,'modal')} / {f(ag,'cells')} | "
              f"{g(sh,'respondents')} ({WVS7[q]}) / {g(sh,'full')} / {g(sh,'masked')} / {g(sh,'none')}")
    print("\nS1: exact agreement, full agents minus cells baseline [95% paired bootstrap CI over respondents]")
    rng, n_beat = random.Random(2), 0
    for q in TARGETS:
        d = [(r["agent"][q] == r["targets"][q]) - (cells[r["id"]][q] == r["targets"][q]) for r in full
             if r["agent"] and r["targets"][q] is not None]
        bs = sorted(sum(rng.choices(d, k=len(d))) / len(d) for _ in range(1000))
        res[q]["full_minus_cells"] = [sum(d) / len(d), bs[25], bs[974]]
        n_beat += bs[25] > 0
        print(f"{q} | {sum(d)/len(d):+.3f} [{bs[25]:+.3f}, {bs[974]:+.3f}]")
    print(f"items where agents beat the cells baseline (CI above 0): {n_beat} of {len(TARGETS)}")
    from analysis.world_summary import ranks
    a, b = ranks([res[q]["share"]["full"] for q in TARGETS]), ranks([res[q]["share"]["respondents"] for q in TARGETS])
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    rank_rho = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (
        sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    res["S2_rank_rho"] = rank_rho
    print(f"S2: rank order of the 12 items' % trusting, full agents vs respondents: Spearman {rank_rho:+.2f}")
    print("\nSpearman rho, agent (full) vs respondent answer [95% bootstrap CI]")
    for q in TARGETS:
        r0, lo, hi = rho_ci(full, q)
        res[q]["rho"] = [r0, lo, hi]
        print(f"{q} | {r0:+.2f} [{lo:+.2f}, {hi:+.2f}]")
    print("\nstate spread (SD across the 8 states of % trusting): respondents / full / masked")
    states = sorted({r["demo"]["state"] for r in full})
    for q in ("Q57", "Q61", "Q69", "Q70", "Q71"):
        sp = {}
        for name, rows, get in (("respondents", full, lambda r: r["targets"]), ("full", full, lambda r: r["agent"]),
                                ("masked", C["masked"], lambda r: r["agent"])):
            if rows:
                sp[name] = sd([wshare([r for r in rows if r["demo"]["state"] == s], get, q) for s in states])
        res[q]["state_sd"] = sp
        print(f"{q} | " + " / ".join(f"{sp[k]:.1f}" for k in ("respondents", "full", "masked") if k in sp))
    if rep:
        first = {r["id"]: r["agent"] for r in full}
        pairs = [(first.get(r["id"]), r["agent"]) for r in rep]
        tr = {q: exact(pairs, q) for q in TARGETS}
        res["retest"] = tr
        print(f"\nagent test-retest ({len(rep)} respondents), exact agreement with its own first answer:",
              {q: round(v, 2) for q, v in tr.items()})
    pf = sorted(glob.glob(f"data/wvs/rq2_probe_{backend}_{tag}.json"))
    if pf:
        pr = json.load(open(pf[-1]))
        res["probe"] = pr
        print("\nprobe: model's estimate vs WVS-7 (% trusting):",
              {q: (round(pr[q]), WVS7[q]) for q in TARGETS if q in pr})
    json.dump(res, open(f"results/rq2_stage1_{backend}_{tag}.json", "w"), indent=1)
    print(f"\naggregates -> results/rq2_stage1_{backend}_{tag}.json")


if __name__ == "__main__":
    main(*sys.argv[1:3])
