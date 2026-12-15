"""Amaravati redesign (experiments/PREREG_AMARAVATI_V2.md).
G1 (agent level): a landowner's own day-0 confidence in government (WVS Q71; 1 = a great deal) vs pooling (Spearman,
negative = more confidence, more pooling), village-cluster bootstrap CI. G2 (village level): owners' trust in the state
on the last survey, delay < control. Secondary: pooled share by arm; join day; trust in the state of pooled / holdout /
landless; loans from pooled owners to holdouts vs to pooled owners after the window.
Usage: .venv/bin/python -m analysis.amaravati2 results/world/wvs_amaravati2_qwen"""
import json
import os
import random
import sys

from analysis.r1_full import perm
from analysis.rq2_controls import runs
from analysis.rq2_stage2 import spearman
from analysis.world_summary import load, mean


def agents_of(run):
    st, days, dec = load(run)
    P = st["config"]["pooling"]
    pooled = st.get("pooled", {})
    w0 = {d["agent"]: d["value"] for d in dec if d["kind"] == "wvs" and d["day"] == 0 and isinstance(d.get("value"), dict)}
    last = max(d["day"] for d in dec if d["kind"] == "survey")
    state = {d["agent"]: d["value"].get("state") for d in dec if d["kind"] == "survey" and d["day"] == last
             and isinstance(d.get("value"), dict)}
    out = []
    for a in st["agents"]:
        if a.get("script"):
            continue
        n, owner = a["name"], a["traits"].get("land") == "owner"
        out.append({"village": run, "name": n, "owner": owner, "pooled": n in pooled, "join_day": pooled.get(n),
                    "q71": (w0.get(n) or {}).get("Q71"), "state": state.get(n),
                    "group": "pooled" if n in pooled else "holdout" if owner else "landless"})
    after = [x for d in days if d["day"] > P["window"][1] for x in d.get("deals", [])]
    grp = {r["name"]: r["group"] for r in out}
    to_hold = [x["send"] for x in after if grp.get(x["from"]) == "pooled" and grp.get(x["to"]) == "holdout"]
    to_pool = [x["send"] for x in after if grp.get(x["from"]) == "pooled" and grp.get(x["to"]) == "pooled"]
    return out, {"pooled_share": mean([r["pooled"] for r in out if r["owner"]]),
                 "state_owner": mean([r["state"] for r in out if r["owner"] and r["state"] is not None]),
                 "loans_pooled_to_holdout": mean(to_hold) if to_hold else None,
                 "loans_pooled_to_pooled": mean(to_pool) if to_pool else None}


def boot_rho(rows, n=2000, rng=random.Random(3)):
    vs = sorted({r["village"] for r in rows})
    rho = spearman([r["q71"] for r in rows], [int(r["pooled"]) for r in rows])
    bs = []
    for _ in range(n):
        pick = [r for v in rng.choices(vs, k=len(vs)) for r in rows if r["village"] == v]
        bs.append(spearman([r["q71"] for r in pick], [int(r["pooled"]) for r in pick]))
    bs.sort()
    return [rho, bs[int(0.025 * n)], bs[int(0.975 * n) - 1]]


def main(root):
    A, V = [], {}
    for arm in ("control", "delay"):
        V[arm] = []
        for r in runs(os.path.join(root, arm)):
            ag, v = agents_of(r)
            A += [{**x, "arm": arm} for x in ag]
            V[arm].append(v)
    owners = [r for r in A if r["owner"] and r["q71"] is not None]
    res = {"villages": {k: len(v) for k, v in V.items()}, "owners": len(owners)}
    res["G1 Q71 vs pooled (Spearman, village bootstrap)"] = boot_rho(owners) if len(owners) > 5 else None
    col = lambda a, k: [v[k] for v in V[a] if v[k] is not None]
    if V["control"] and V["delay"]:
        res["G2 owners' trust in the state, delay < control"] = dict(zip(("diff", "p"), perm(col("delay", "state_owner"), col("control", "state_owner"), "less")))
    res["means"] = {a: {k: mean(col(a, k)) for k in ("pooled_share", "state_owner", "loans_pooled_to_holdout", "loans_pooled_to_pooled")} for a in V if V[a]}
    res["state_by_group"] = {a: {g: mean([r["state"] for r in A if r["arm"] == a and r["group"] == g and r["state"] is not None])
                                 for g in ("pooled", "holdout", "landless")} for a in V}
    res["join_day_mean"] = mean([r["join_day"] for r in A if r["join_day"]]) if any(r["join_day"] for r in A) else None
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3) if isinstance(x, float) else x))
    json.dump(res, open(f"results/amaravati2_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
