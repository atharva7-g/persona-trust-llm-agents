"""Amaravati second pooling round (experiments/PREREG_AMARAVATI.md). Per village: share of landowners who pooled by the
last decision day, day of joining, trust in the state government (last survey) of owners and landless villagers, and
whether joining clusters within community. Usage: .venv/bin/python -m analysis.amaravati results/world/wvs_amaravati_qwen"""
import json
import os
import sys

from analysis.r1_full import holm, perm
from analysis.rq2_controls import runs
from analysis.world_summary import load, mean


def village(run):
    st, _, dec = load(run)
    owners = [a for a in st["agents"] if not a.get("script") and a["traits"].get("land") == "owner"]
    landless = [a for a in st["agents"] if not a.get("script") and a["traits"].get("land") == "landless"]
    pooled = st.get("pooled", {})
    last = max(d["day"] for d in dec if d["kind"] == "survey")
    state = {d["agent"]: d["value"].get("state") for d in dec if d["kind"] == "survey" and d["day"] == last
             and isinstance(d.get("value"), dict)}
    comm = {a["name"]: a["traits"].get("community") for a in owners}
    by_comm = {}
    for a in owners:
        by_comm.setdefault(comm[a["name"]], []).append(a["name"] in pooled)
    return {"pooled_share": mean([a["name"] in pooled for a in owners]),
            "first_day": mean(list(pooled.values())) if pooled else None,
            "state_owner": mean([state[a["name"]] for a in owners if state.get(a["name"]) is not None]),
            "state_landless": mean([state[a["name"]] for a in landless if state.get(a["name"]) is not None]),
            "state_pooled": mean([state[a["name"]] for a in owners if a["name"] in pooled and state.get(a["name"])]) if pooled else None,
            "community_split": (abs(mean(list(by_comm.values())[0]) - mean(list(by_comm.values())[1]))
                                if len(by_comm) == 2 else None)}


def main(root):
    V = {c: [village(r) for r in runs(os.path.join(root, c))] for c in ("standard", "better")}
    col = lambda c, k: [v[k] for v in V[c] if v[k] is not None]
    res = {"villages": {c: len(v) for c, v in V.items()},
           "means": {c: {k: mean(col(c, k)) for k in ("pooled_share", "first_day", "state_owner", "state_landless",
                                                          "state_pooled", "community_split")} for c in V if V[c]}}
    for c, m in res["means"].items():
        print(c, {k: (round(x, 3) if x == x else None) for k, x in m.items()})
    P = {}
    if V["standard"] and V["better"]:
        P["A1: pooled share, better > standard terms"] = dict(zip(("diff", "p"), perm(col("better", "pooled_share"), col("standard", "pooled_share"), "greater")))
        P["A2: owners' trust in the state, better > standard"] = dict(zip(("diff", "p"), perm(col("better", "state_owner"), col("standard", "state_owner"), "greater")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
    res["primary"] = P
    print({k: (round(v["diff"], 3), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    json.dump(res, open(f"results/amaravati_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
