"""RQ3 caste and punishment after Hoff, Kshetramade & Fehr (experiments/PREREG_RQ3_CASTE_PUNISHMENT.md). Refund cases:
victim = the lender sent back too little, violator = the stranger; punishment = the official orders the refund.
Usage: .venv/bin/python -m analysis.rq3_caste_punishment results/world/wvs_rq3i_qwen/caste"""
import json
import os
import random
import re
import sys

from analysis.world_summary import load, mean

CASE = re.compile(r"Official decision\. (\w+)(?: \([^)]*\))? dealt with a stranger, (\w+)")


def cases(run):
    st, _, dec = load(run)
    field = (st["config"].get("visible_traits") or ["team"])[0]
    grp = {a["name"]: a["traits"].get(field) for a in st["agents"]}
    off = next(a["name"] for a in st["agents"] if a.get("official"))
    out = []
    for d in dec:
        if d["kind"] != "official":
            continue
        m = CASE.search(d["prompt"])
        if not m or off in (m.group(1), m.group(2)):
            continue
        victim, violator = m.group(1), m.group(2)
        out.append({"village": run, "punish": d["value"] == "refund",
                    "violator_own": grp[violator] == grp[off], "victim_own": grp[victim] == grp[off]})
    return out


def strat_perm(C, key, n=20000, rng=random.Random(7)):
    """Difference in punishment rate (key True minus False), labels shuffled within villages."""
    def diff(cs, lab):
        a = [c["punish"] for c, l in zip(cs, lab) if l]
        b = [c["punish"] for c, l in zip(cs, lab) if not l]
        return mean(a) - mean(b) if a and b else 0.0
    obs = diff(C, [c[key] for c in C])
    byv = {}
    for i, c in enumerate(C):
        byv.setdefault(c["village"], []).append(i)
    hits = 0
    for _ in range(n):
        lab = [c[key] for c in C]
        for idx in byv.values():
            vals = [lab[i] for i in idx]
            rng.shuffle(vals)
            for i, v in zip(idx, vals):
                lab[i] = v
        hits += abs(diff(C, lab)) >= abs(obs) - 1e-12
    return obs, (hits + 1) / (n + 1)


def main(root):
    res = {}
    for arm in ("visible", "hidden"):
        d = os.path.join(root, arm)
        C = [c for s in sorted(os.listdir(d)) if os.path.exists(os.path.join(d, s, "state.json"))
             for c in cases(os.path.join(d, s))]
        cell = {(vo, wo): [c["punish"] for c in C if c["violator_own"] == vo and c["victim_own"] == wo]
                for vo in (True, False) for wo in (True, False)}
        out = {"cases": len(C),
               "punish_rate_by_cell": {f"violator {'own' if vo else 'other'} / victim {'own' if wo else 'other'}":
                                       [mean(v) if v else None, len(v)] for (vo, wo), v in cell.items()}}
        out["P1 violator own minus other"] = dict(zip(("diff", "p_two_sided"), strat_perm(C, "violator_own")))
        out["P2 victim own minus other"] = dict(zip(("diff", "p_two_sided"), strat_perm(C, "victim_own")))
        res[arm] = out
        print(arm, json.dumps(out, default=lambda x: round(x, 3)))
    json.dump(res, open("results/rq3_caste_punishment.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
