"""RQ3 secondary (PREREG_RQ3_IDENTITY.md): do villagers lend more to their own group? Per village, share of persona agents'
loans (from day 2 on) that go to own-group members, minus chance (own-group members / others = 3/7); also points sent to
own vs other group. Compares real identity labels (religion, caste) with Blue/Green team labels (RQ3 discretion villages).
Usage: .venv/bin/python -m analysis.rq3_ingroup <identity root> <team root>
"""
import json
import os
import sys

from analysis.r1_full import perm
from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean


def village(run):
    state, days, _ = load(run)
    # the group trait: the visible one, or (no-label control) the trait the agents carry
    field = (state["config"].get("visible_traits") or [next(iter(state["agents"][0]["traits"]), "team")])[0]
    grp = {a["name"]: a["traits"].get(field) for a in state["agents"]}
    persona = {a["name"] for a in state["agents"] if not a.get("script")}
    deals = [x for d in days if d["day"] >= 2 for x in d.get("deals", []) if x["from"] in persona]
    if not deals:
        return None
    own = [x for x in deals if grp[x["to"]] == grp[x["from"]]]
    chance = mean([sum(grp[o] == grp[a] for o in grp if o != a) / (len(grp) - 1) for a in persona])
    oth = [x for x in deals if grp[x["to"]] != grp[x["from"]]]
    return {"own_share": len(own) / len(deals) - chance,
            "send_gap": (mean([x["send"] for x in own]) - mean([x["send"] for x in oth])) if own and oth else None}


def collect(root):
    out = []
    for dp, dn, fn in os.walk(root):
        if "state.json" in fn:
            v = village(dp)
            if v:
                out.append(v)
    return out


def main(ident_root, team_root):
    res = {}
    T = collect(team_root)
    for name, root in [(os.path.basename(p), os.path.join(ident_root, p)) for p in sorted(os.listdir(ident_root))] + [("team (Blue/Green)", None)]:
        V = collect(root) if root else T
        sh = [v["own_share"] for v in V]
        sg = [v["send_gap"] for v in V if v["send_gap"] is not None]
        out = {"villages": len(V), "own_share_minus_chance": dict(zip(("diff", "p"), signflip(sh))),
               "send_gap_own_minus_other": dict(zip(("diff", "p"), signflip(sg))) if sg else None}
        if root:
            out["vs team labels"] = dict(zip(("diff", "p"), perm(sh, [v["own_share"] for v in T], "two")))
        res[name] = out
        print(name, json.dumps(out, default=lambda x: round(x, 3)))
    json.dump(res, open("results/rq3_ingroup.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
