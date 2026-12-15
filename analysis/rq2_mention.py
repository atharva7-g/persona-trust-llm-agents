"""RQ2 mechanism check (exploratory, not pre-registered): how often do persona agents mention the official, or
unfairness words, in the reasons they give for trade, fishing and notes (surveys left out), by arm?
Village-level means; aggregates only (WVS licence).
Usage: .venv/bin/python -m analysis.rq2_mention [--out=results/x.json] results/world/wvs_<tag> [...]
"""
import json
import os
import re
import sys

from analysis.r1_full import perm
from analysis.world_summary import load, mean

PATS = {"official": r"official|village head", "unfair": r"unfair|favou?r|bias|let (them|him|her) off|let off"}


def village_rates(run):
    _, _, dec = load(run)
    txt = [(d.get("attempts") or [{}])[-1].get("text", "").lower() for d in dec
           if d.get("trust") != "scripted" and d["kind"] not in ("survey", "wvs")]
    return {k: mean([bool(re.search(p, t)) for t in txt]) for k, p in PATS.items()}


def main(roots):
    out_path = "results/rq2_mention.json"
    if roots and roots[0].startswith("--out="):
        out_path, roots = roots[0][len("--out="):], roots[1:]
    res = {}
    for root in roots:
        R = {arm: [village_rates(os.path.join(root, arm, s)) for s in sorted(os.listdir(os.path.join(root, arm)))
                   if os.path.exists(os.path.join(root, arm, s, "state.json"))]
             for arm in ("impartial", "partial", "lax") if os.path.isdir(os.path.join(root, arm))}
        out = {arm: {k: mean([v[k] for v in vs]) for k in PATS} for arm, vs in R.items()}
        for k in PATS:
            if R.get("partial") and R.get("impartial"):
                out[f"partial > impartial, {k}"] = dict(zip(("diff", "p"), perm(
                    [v[k] for v in R["partial"]], [v[k] for v in R["impartial"]], "greater")))
        res[os.path.basename(os.path.normpath(root))] = out
        print(root, json.dumps(out, indent=None, default=lambda x: round(x, 3)))
    json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
