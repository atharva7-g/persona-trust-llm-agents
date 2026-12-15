"""RQ3 secondary (PREREG_RQ3_IDENTITY.md): do villagers trust an official of their own group more? Per village, mean
day-10 trust in the official of persona villagers in the official's group minus those in the other group (the official
itself left out). Usage: .venv/bin/python -m analysis.rq3_official_trust <identity root> [<team root>]
"""
import json
import os
import sys

from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean


def village(run):
    state, _, dec = load(run)
    field = (state["config"].get("visible_traits") or ["team"])[0]
    grp = {a["name"]: a["traits"].get(field) for a in state["agents"]}
    off = next(a["name"] for a in state["agents"] if a.get("official"))
    last = max(d["day"] for d in dec if d["kind"] == "survey")
    sv = {d["agent"]: d["value"].get("official") for d in dec if d["kind"] == "survey" and d["day"] == last
          and isinstance(d.get("value"), dict) and d["agent"] != off and d["value"].get("official") is not None}
    same = [v for a, v in sv.items() if grp[a] == grp[off]]
    other = [v for a, v in sv.items() if grp[a] != grp[off]]
    return mean(same) - mean(other) if same and other else None


def main(*roots):
    res = {}
    for root in roots:
        for field in sorted(os.listdir(root)):
            d = os.path.join(root, field)
            for arm in sorted(os.listdir(d)):
                g = [x for x in (village(os.path.join(d, arm, s)) for s in sorted(os.listdir(os.path.join(d, arm)))
                                 if os.path.exists(os.path.join(d, arm, s, "state.json"))) if x is not None]
                if g:
                    res[f"{field}/{arm}"] = dict(zip(("same_minus_other", "p"), signflip(g))) | {"n": len(g)}
    for k, v in res.items():
        print(k, round(v["same_minus_other"], 3), "p", round(v["p"], 3), "n", v["n"])
    json.dump(res, open("results/rq3_official_trust.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
