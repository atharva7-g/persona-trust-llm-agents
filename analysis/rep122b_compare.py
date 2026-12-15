"""Larger-model replication (experiments/PREREG_REPLICATION_122B.md): do Qwen3.6-35B-A3B and Qwen3.5-122B-A10B differ?
Village-level permutation of the model label (two-sided) for each village measure behind the pre-registered tests.
Usage: .venv/bin/python -m analysis.rep122b_compare"""
import json
import os

from analysis.amaravati2_did import change
from analysis.r1_full import perm, village
from analysis.rq2_controls import runs
from analysis.world_summary import load, mean

M = {"qwen3.6-35b": "qwen36", "qwen3.5-122b": "q122b"}


def owners_state(run):
    st, _, dec = load(run)
    owners = {a["name"] for a in st["agents"] if a["traits"].get("land") == "owner"}
    last = max(d["day"] for d in dec if d["kind"] == "survey")
    xs = [d["value"]["state"] for d in dec if d["kind"] == "survey" and d["day"] == last and d["agent"] in owners
          and isinstance(d.get("value"), dict) and "state" in d["value"]]
    return mean(xs)


def main():
    res = {}
    for arm in ("impartial", "favours_hindu", "favours_muslim"):
        v = {m: [village(r) for r in runs(f"results/world/wvs_rq3o_{t}/{arm}")] for m, t in M.items()}
        res[f"rq3o {arm}: trust in official"] = {**{m: mean([x["official"] for x in xs]) for m, xs in v.items()},
                                                **dict(zip(("diff", "p"), perm(*[[x["official"] for x in xs] for xs in v.values()], "two")))}
    g = {m: [x["official_fav"] - x["official_oth"] for arm in ("favours_hindu", "favours_muslim")
             for x in map(village, runs(f"results/world/wvs_rq3o_{t}/{arm}"))] for m, t in M.items()}
    res["rq3o favoured-minus-other gap"] = {**{m: mean(x) for m, x in g.items()}, **dict(zip(("diff", "p"), perm(*g.values(), "two")))}
    for arm in ("control", "delay"):
        s = {m: [owners_state(r) for r in runs(f"results/world/wvs_amaravati2_{t}/{arm}")] for m, t in M.items()}
        res[f"amaravati2 {arm}: owners' trust in state"] = {**{m: mean(x) for m, x in s.items()}, **dict(zip(("diff", "p"), perm(*s.values(), "two")))}
    eff = {}
    for m, t in M.items():
        root = f"results/world/wvs_amaravati2_{t}"
        eff[m] = (change(root, "delay", ("pooled", "holdout")), change(root, "control", ("pooled", "holdout")))
    res["amaravati2 day 6->8 owner change, delay - control"] = {m: mean(d) - mean(c) for m, (d, c) in eff.items()}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open("results/rep122b_compare.json", "w"), indent=1)


if __name__ == "__main__":
    main()
