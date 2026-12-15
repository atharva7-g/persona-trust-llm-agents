"""Amaravati v2, exploratory robustness (not pre-registered): change in trust in the state from the day-6 survey (before
the day-7 delay) to day 8, by arm and group; pooled share by arm (decided on days 2-5, before any difference between arms).
Usage: .venv/bin/python -m analysis.amaravati2_did results/world/wvs_amaravati2_qwen36"""
import glob
import os
import json
import sys

from analysis.r1_full import perm
from analysis.world_summary import mean


def change(root, arm, groups, a=6, b=8):
    out = []
    for run in sorted(glob.glob(f"{root}/{arm}/s*")):
        st = json.load(open(run + "/state.json"))
        pooled = set(st["pooled"])
        G = {x["name"]: ("landless" if x["traits"].get("land") != "owner" else "pooled" if x["name"] in pooled else "holdout")
             for x in st["agents"]}
        sv = {}
        for line in open(run + "/decisions.jsonl"):
            d = json.loads(line)
            if d["kind"] == "survey" and isinstance(d.get("value"), dict) and "state" in d["value"] and G[d["agent"]] in groups:
                sv.setdefault(d["day"], []).append(d["value"]["state"])
        if a in sv and b in sv:
            out.append(mean(sv[b]) - mean(sv[a]))
    return out


def share(root, arm):
    out = []
    for run in sorted(glob.glob(f"{root}/{arm}/s*")):
        st = json.load(open(run + "/state.json"))
        owners = [x for x in st["agents"] if x["traits"].get("land") == "owner"]
        out.append(len(st["pooled"]) / len(owners))
    return out


def main(root):
    res = {"pooled share (two-sided)": dict(zip(("diff", "p"), perm(share(root, "delay"), share(root, "control"), "two")))}
    for g in (("pooled", "holdout"), ("pooled",), ("holdout",), ("landless",)):
        c, d = change(root, "control", g), change(root, "delay", g)
        res["day 6 -> 8 change, " + "+".join(g)] = {"control": mean(c), "delay": mean(d),
                                                    **dict(zip(("diff", "p_less"), perm(d, c, "less")))}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/amaravati2_did_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
