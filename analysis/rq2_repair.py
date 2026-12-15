"""RQ2 trust repair (experiments/PREREG_RQ2_CONTROLS.md, amendment 1, part B). Villages of WVS agents for 16 days;
the official is replaced at the start of day 9 in PI (partial -> impartial) and IP (impartial -> partial); II and
PP keep the same official. Measure: village mean trust in the official (1-5) on each survey day (persona agents).
Aggregates only (WVS licence).
Usage: .venv/bin/python -m analysis.rq2_repair results/world/wvs_<tag>_repair
"""
import json
import os
import sys

from analysis.r1_full import holm, perm
from analysis.world_summary import load, mean

ARMS = ["II", "PP", "PI", "IP"]


def trajectory(run):
    _, _, dec = load(run)
    by = {}
    for d in dec:
        if d["kind"] == "survey" and isinstance(d.get("value"), dict) and d["value"].get("official") is not None:
            by.setdefault(d["day"], []).append(d["value"]["official"])
    return {day: mean(v) for day, v in sorted(by.items())}


def main(root):
    T = {a: [trajectory(os.path.join(root, a, s)) for s in sorted(os.listdir(os.path.join(root, a)))
             if os.path.exists(os.path.join(root, a, s, "state.json"))]
         for a in ARMS if os.path.isdir(os.path.join(root, a))}
    res = {"villages": {a: len(v) for a, v in T.items()}, "trajectory": {}}
    print("villages:", res["villages"])
    days = sorted({d for ts in T.values() for t in ts for d in t})
    print("\nTrust in the official by survey day (village means): arm | " + " | ".join(map(str, days)))
    for a, ts in T.items():
        res["trajectory"][a] = {d: mean([t[d] for t in ts if d in t]) for d in days}
        print(a, "|", " | ".join(f"{res['trajectory'][a][d]:.2f}" for d in days))
    at = lambda a, d: [t[d] for t in T.get(a, []) if d in t]
    ch = lambda a: [t[16] - t[8] for t in T.get(a, []) if 16 in t and 8 in t]
    P = {}
    if at("PI", 16) and at("PP", 16):
        P["R1 repair: PI > PP on day 16"] = dict(zip(("diff", "p"), perm(at("PI", 16), at("PP", 16), "greater")))
    if at("PI", 16) and at("II", 16):
        P["R2 incomplete repair: PI < II on day 16"] = dict(zip(("diff", "p"), perm(at("PI", 16), at("II", 16), "less")))
    if ch("IP") and ch("PI"):
        # Slovic (1993): trust falls faster than it rises. Fall after IP (day 8 -> 16) vs rise after PI.
        P["R3 asymmetry: fall after IP > rise after PI (day 8 -> 16)"] = dict(
            zip(("diff", "p"), perm([-x for x in ch("IP")], ch("PI"), "greater")))
    for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
        v["holm"] = h
    res["primary"] = P
    res["change_8_16"] = {a: mean(ch(a)) for a in T}
    print("\nchange day 8 -> 16:", {a: round(v, 2) for a, v in res["change_8_16"].items()})
    print("primary, Holm:", {k: (round(v["diff"], 2), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    tag = os.path.basename(os.path.normpath(root))
    json.dump(res, open(f"results/rq2_repair_{tag}.json", "w"), indent=1)
    print(f"\naggregates -> results/rq2_repair_{tag}.json")


if __name__ == "__main__":
    main(sys.argv[1])
