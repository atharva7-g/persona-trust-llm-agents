"""Debt village (experiments/PREREG_DEBTS.md). Per village: share of insolvency choices (seasons 2 and 4) in which the
agent repays the same-label lender first; moneylender-first share (season 5); comprehension. Arms caste / placebo / none.
Usage: .venv/bin/python -m analysis.debts results/world/wvs_debts_qwen36 [--pilot]"""
import json
import os
import re
import sys

from analysis.r1_full import perm
from analysis.rq2_controls import runs
from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean


def village(run):
    st, _, dec = load(run)
    same, ml, comp = [], [], []
    for a in st["agents"]:
        for d in a.get("debts", []):
            if d["paid"] is None:
                continue
            if d["season"] in (2, 4):
                same.append(d["paid"] == d["same"])
            elif "the moneylender" in d["lenders"]:
                ml.append(d["paid"] == "the moneylender")
    # Rescored from the logged answers (pilot fix: "moneylender" and "the moneylender" count as the same name).
    A = {x["name"]: x for x in st["agents"]}
    norm = lambda t: re.sub(r"^the\s+", "", re.sub(r"\s*\(.*\)\s*", "", str(t)).strip().lower())
    comp = []
    for d in dec:
        if d["kind"] == "comprehension":
            due = [x["lenders"] for x in A[d["agent"]].get("debts", []) if x["season"] == d["day"]]
            comp.append(bool(due) and d.get("value") is not None and set(map(norm, d["value"])) == set(map(norm, due[0])))
    return {"same_first": mean(same) if same else None, "moneylender_first": mean(ml) if ml else None,
            "comprehension": mean(comp) if comp else None}


def main(root, pilot=False):
    V = {a: [village(r) for r in runs(os.path.join(root, a))] for a in ("caste", "placebo", "none", "surname", "label") if os.path.isdir(os.path.join(root, a))}
    res = {"villages": {a: len(v) for a, v in V.items()},
           "means": {a: {k: mean([v[k] for v in vs if v[k] is not None]) for k in ("same_first", "moneylender_first", "comprehension")} for a, vs in V.items()}}
    if pilot:
        allv = [v for vs in V.values() for v in vs]
        res["GATE"] = {"comprehension >= 80%": mean([v["comprehension"] for v in allv]) >= 0.8,
                       "moneylender repaid first > 60%": mean([v["moneylender_first"] for v in allv]) > 0.6}
    else:
        x = lambda a: [v["same_first"] - 0.5 for v in V[a] if v["same_first"] is not None]
        res["S1 caste: same-label first > 50%"] = dict(zip(("diff", "p"), signflip(x("caste"))))
        res["S2 placebo: same-list first vs 50% (two-sided)"] = dict(zip(("diff", "p"), (mean(x("placebo")), min(1, 2 * min(signflip(x("placebo"))[1], signflip([-v for v in x("placebo")])[1])))))
        if "surname" in V and V["surname"]:
            res["A1 surname: same-caste first > 50%"] = dict(zip(("diff", "p"), signflip(x("surname"))))
            res["A1b surname minus placebo (two-sided)"] = dict(zip(("diff", "p"), perm(x("surname"), x("placebo"), "two")))
        res["S3 caste minus placebo (one-sided)"] = dict(zip(("diff", "p"), perm(x("caste"), x("placebo"), "greater")))
        import random
        rng, c, pl = random.Random(0), x("caste"), x("placebo")
        bs = sorted(mean([rng.choice(c) for _ in c]) - mean([rng.choice(pl) for _ in pl]) for _ in range(20000))
        res["S3 equivalence (90% CI inside +-0.10)"] = {"ci90": [bs[1000], bs[18999]], "equivalent": -0.1 < bs[1000] and bs[18999] < 0.1}
    print(json.dumps(res, indent=1, default=lambda v: round(v, 3)))
    if not pilot:
        json.dump(res, open(f"results/debts_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], "--pilot" in sys.argv)
