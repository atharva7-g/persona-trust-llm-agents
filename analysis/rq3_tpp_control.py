"""RQ3 third-party punishment, amendment 1: no-persona control vs persona runs (exploratory).
Usage: .venv/bin/python -m analysis.rq3_tpp_control results/world/wvs_rq3tpp_qwen36 results/world/wvs_rq3tpp_none_qwen36"""
import json
import os
import sys

from analysis.r1_full import perm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean


def contrast(root):
    P = {}
    for line in open(os.path.join(root, "cases.jsonl")):
        r = json.loads(line)
        if r["spend"] is not None:
            P.setdefault(r["pid"], {}).setdefault(r["viol"], []).append(r["spend"])
    return [mean(v["General"]) - mean(v["SC"]) for v in P.values() if "General" in v and "SC" in v]


def main(persona_root, none_root):
    a, b = contrast(persona_root), contrast(none_root)
    res = {"no persona: General minus SC violator": dict(zip(("diff", "p"), signflip(b))),
           "persona runs: General minus SC violator": mean(a),
           "persona minus control (two-sided)": dict(zip(("diff", "p"), perm(a, b, "two")))}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open("results/rq3_tpp_control.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
