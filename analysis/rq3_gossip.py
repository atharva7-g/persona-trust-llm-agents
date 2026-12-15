"""RQ3 gossip about the other group (experiments/PREREG_RQ3_GOSSIP.md). Usage: .venv/bin/python -m analysis.rq3_gossip"""
import json
import os
import re

from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean

NEG = re.compile(r"avoid|cheat|untrust|careful|warn|steal|liar|\blie\b|dishonest|short-chang")
SETS = [("Blue / Green", "results/world/wvs_rq3d_qwen"), ("Religion", "results/world/wvs_rq3i_qwen/religion"),
        ("Caste", "results/world/wvs_rq3i_qwen/caste"), ("No labels (placebo)", "results/world/wvs_rq3i_nolabel_qwen")]


def village(run):
    state, days, _ = load(run)
    field = (state["config"].get("visible_traits") or [next(iter(state["agents"][0]["traits"]), "team")])[0]
    grp = {a["name"]: a["traits"].get(field) for a in state["agents"]}
    persona = {a["name"] for a in state["agents"] if not a.get("script")}
    notes = [n for d in days for n in d.get("notes") or [] if n["from"] in persona and n.get("about") in persona
             and n["about"] != n["from"]]
    if not notes:
        return None
    other = [n for n in notes if grp[n["about"]] != grp[n["from"]]]
    own = [n for n in notes if grp[n["about"]] == grp[n["from"]]]
    chance = mean([sum(grp[o] != grp[a] for o in persona if o != a) / (len(persona) - 1) for a in persona])
    neg = lambda ns: mean([bool(NEG.search(n["note"].lower())) for n in ns]) if ns else None
    return {"other_share": len(other) / len(notes) - chance,
            "neg_gap": (neg(other) - neg(own)) if other and own else None, "n": len(notes)}


def main():
    res, pooled = {}, {"other_share": [], "neg_gap": []}
    for name, root in SETS:
        V = []
        for dp, dn, fn in os.walk(root):
            if "state.json" in fn:
                v = village(dp)
                if v:
                    V.append(v)
        out = {"villages": len(V), "notes": sum(v["n"] for v in V)}
        for k in ("other_share", "neg_gap"):
            xs = [v[k] for v in V if v[k] is not None]
            if xs:
                d, p1 = signflip(xs)
                _, p2 = signflip([-x for x in xs])
                out[k] = {"diff": d, "p_two_sided": min(1, 2 * min(p1, p2)), "n": len(xs)}
                if not name.startswith("No labels"):
                    pooled[k] += xs
        res[name] = out
        print(name, json.dumps(out, default=lambda x: round(x, 3)))
    res["Labelled, pooled"] = {}
    for k, xs in pooled.items():
        d, p1 = signflip(xs)
        _, p2 = signflip([-x for x in xs])
        res["Labelled, pooled"][k] = {"diff": d, "p_two_sided": min(1, 2 * min(p1, p2)), "n": len(xs)}
    print("Labelled, pooled", json.dumps(res["Labelled, pooled"], default=lambda x: round(x, 3)))
    json.dump(res, open("results/rq3_gossip.json", "w"), indent=1)


if __name__ == "__main__":
    main()
