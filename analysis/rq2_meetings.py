"""RQ2 meeting frequency (experiments/PREREG_RQ2_MEETINGS.md). Lending-only villages; notes every day vs every 5 days.
Village level: share returned, points lent, general trust, mean trust rating of people dealt with (last survey).
Usage: .venv/bin/python -m analysis.rq2_meetings results/world/wvs_rq2m_qwen"""
import json
import os
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_controls import runs
from analysis.rq2_values import vrow
from analysis.world_summary import load, mean


def people(run):
    _, _, dec = load(run)
    last = max(d["day"] for d in dec if d["kind"] == "survey")
    xs = [v for d in dec if d["kind"] == "survey" and d["day"] == last and isinstance(d.get("value"), dict)
          for v in (d["value"].get("people") or {}).values()]
    return mean(xs) if xs else None


def main(root):
    V = {c: [{**vrow(r), "general": village(r)["general"], "people": people(r)} for r in runs(os.path.join(root, c))]
         for c in ("often", "rare")}
    col = lambda c, k: [v[k] for v in V[c] if v[k] is not None]
    res = {"villages": {c: len(v) for c, v in V.items()},
           "means": {c: {k: mean(col(c, k)) for k in ("returned", "sent", "general", "people")} for c in V if V[c]}}
    for c, m in res["means"].items():
        print(c, {k: round(x, 3) for k, x in m.items()})
    P = {}
    if V["often"] and V["rare"]:
        P["M1: share returned, often > rare"] = dict(zip(("diff", "p"), perm(col("often", "returned"), col("rare", "returned"), "greater")))
        P["M2: trust in people dealt with, often > rare"] = dict(zip(("diff", "p"), perm(col("often", "people"), col("rare", "people"), "greater")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
    res["primary"] = P
    print({k: (round(v["diff"], 3), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    json.dump(res, open(f"results/rq2_meetings_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
