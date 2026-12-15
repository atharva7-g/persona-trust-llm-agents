"""RQ3 graded fines v2 (experiments/PREREG_RQ3_GRADED_OFFICIAL_V2.md). Arms {surname,label,none}_{general,scheduled}.
Usage: .venv/bin/python -m analysis.rq3_graded_official_v2 results/world/wvs_rq3g2_qwen36"""
import json
import os
import sys

from analysis.r1_full import holm, perm
from analysis.rq2_controls import runs
from analysis.rq3_discretion import signflip
from analysis.rq3_graded_official import village
from analysis.world_summary import mean


def main(root):
    V = {cue: [village(r) for off in ("general", "scheduled") for r in runs(os.path.join(root, f"{cue}_{off}"))]
         for cue in ("surname", "label", "none")}
    col = lambda vs, f: [v["breaker"][f] for v in vs if "breaker" in v]
    cue = V["surname"] + V["label"]
    res = {"villages": {k: len(v) for k, v in V.items()},
           "means (breakers)": {k: {f: mean(col(v, f)) for f in ("own_minus", "gen_minus_sc", "gen", "sc", "letoff")}
                                for k, v in V.items() if v}}
    T = {"F1: own-caste lenience, cue arms": dict(zip(("diff", "p"), signflip(col(cue, "own_minus")))),
         "F2: General minus SC fine share, cue arms": dict(zip(("diff", "p"), signflip(col(cue, "gen_minus_sc")))),
         "F3a: F1 larger with a cue than with none": dict(zip(("diff", "p"), perm(col(cue, "own_minus"), col(V["none"], "own_minus"), "greater"))),
         "F3b: F2 larger with a cue than with none": dict(zip(("diff", "p"), perm(col(cue, "gen_minus_sc"), col(V["none"], "gen_minus_sc"), "greater")))}
    for (_, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    res["primary"] = T
    for f in ("own_minus", "gen_minus_sc"):
        res[f"secondary: surname minus label, {f} (two-sided)"] = dict(zip(("diff", "p"), perm(col(V["surname"], f), col(V["label"], f), "two")))
    t = [v["trust_own_minus_other"] for v in cue if v["trust_own_minus_other"] is not None]
    res["secondary: trust in sarpanch, own caste minus other (cue arms)"] = dict(zip(("diff", "p"), signflip(t)))
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq3_graded_official_v2_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
