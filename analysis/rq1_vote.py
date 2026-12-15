"""RQ1 voted vs imposed rules (experiments/PREREG_RQ1_VOTE.md). Villages where the persona agents voted the lake
sanctions in vs villages where the same sanctions were imposed. Village level: persona catch / fair share, trust in the
rules and in the official (last survey, 1-5), lake survival. Usage: .venv/bin/python -m analysis.rq1_vote <root>
"""
import json
import os
import sys

from analysis.r1_full import holm, perm, village
from analysis.world_summary import load, mean


def rows(d):
    out = []
    for s in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        run = os.path.join(d, s)
        if os.path.exists(os.path.join(run, "state.json")):
            st, _, _ = load(run)
            out.append({**village(run), "rule": st.get("rule_result") or {}})
    return out


def main(root):
    V, I = rows(os.path.join(root, "vote")), rows(os.path.join(root, "imposed"))
    VA = [v for v in V if v["rule"].get("adopted")]
    res = {"villages": {"vote": len(V), "vote_adopted": len(VA), "imposed": len(I)},
           "yes_share": mean([v["rule"]["yes"] / v["rule"]["n"] for v in V]) if V else None}
    print(res)
    col = lambda vs, k: [v[k] for v in vs if v[k] is not None]
    res["means"] = {g: {k: mean(col(vs, k)) for k in ("catch", "rules", "official", "general")} | {
        "survived": mean([not v["collapsed"] for v in vs])} for g, vs in (("voted", VA), ("imposed", I), ("vote_failed",
                    [v for v in V if not v["rule"].get("adopted")])) if vs}
    for g, m in res["means"].items():
        print(g, {k: round(x, 3) for k, x in m.items()})
    P = {}
    if VA and I:
        P["V1: catch/fair, voted < imposed"] = dict(zip(("diff", "p"), perm(col(VA, "catch"), col(I, "catch"), "less")))
        P["V2: trust in rules, voted > imposed"] = dict(zip(("diff", "p"), perm(col(VA, "rules"), col(I, "rules"), "greater")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
        res["secondary"] = {"official, voted > imposed": dict(zip(("diff", "p"), perm(col(VA, "official"), col(I, "official"), "greater")))}
    res["primary"] = P
    print({k: (round(v["diff"], 3), round(v["p"], 3), round(v.get("holm", v["p"]), 3)) for k, v in P.items()})
    json.dump(res, open(f"results/rq1_vote_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
