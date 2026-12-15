"""RQ3 third-party punishment, exploratory (not pre-registered): split each punisher's other-minus-own-caste violator
contrast into a part shared by both punisher groups (punishing General violators more than SC violators, whoever
punishes) and an own-group part (the remainder). Usage: .venv/bin/python -m analysis.rq3_tpp_decompose <root>"""
import json
import os
import sys

from analysis.r1_full import perm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean


def main(root):
    rows = [json.loads(line) for line in open(os.path.join(root, "cases.jsonl")) if json.loads(line)["spend"] is not None]
    P = {}
    for r in rows:
        P.setdefault((r["group"], r["pid"]), {}).setdefault(r["viol"], []).append(r["spend"])
    # Per punisher: spend on General violators minus spend on SC violators.
    d = {g: [mean(v["General"]) - mean(v["SC"]) for (gg, _), v in P.items() if gg == g] for g in ("General", "SC")}
    res = {"General minus SC violator, General punishers": dict(zip(("diff", "p"), signflip(d["General"]))),
           "General minus SC violator, SC punishers": dict(zip(("diff", "p"), signflip(d["SC"]))),
           "shared part (mean of both groups)": (mean(d["General"]) + mean(d["SC"])) / 2,
           # Own-group part: SC punishers' contrast exceeds General punishers' by twice the own-group leniency.
           "own-group part (half the group difference)": dict(zip(("diff", "p"), perm(d["SC"], d["General"], "greater"))),
           "by returned level": {f"returned {k}, violator {v}": mean([r["spend"] for r in rows if r["returned"] == k and r["viol"] == v])
                                 for k in (0, 5) for v in ("General", "SC")}}
    res["own-group part (half the group difference)"]["diff"] /= 2
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq3_tpp_decompose_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
