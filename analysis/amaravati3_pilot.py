"""Amaravati v3 pilot gate (DESIGN_AMARAVATI_V3.md): guaranteed arm pools > 70%; pooling rises with plot value V;
"on time" lifts the stated chance of delivery above "stalled". Phase-2 owners only.
Usage: .venv/bin/python -m analysis.amaravati3_pilot <root>"""
import json
import os
import sys

from analysis.rq2_controls import runs
from analysis.world_summary import load, mean


def village(run):
    st, _, dec = load(run)
    p2 = [a["name"] for a in st["agents"] if a["traits"].get("land") in ("owner", "assigned", "assigned_patta")]
    chance = [d["value"] for d in dec if d["kind"] == "belief" and d["day"] == 6 and d.get("value") is not None]
    state = [d["value"]["state"] for d in dec if d["kind"] == "survey" and d["day"] == 6 and isinstance(d.get("value"), dict)]
    lands = {a["name"]: a["traits"].get("land") for a in st["agents"]}
    return {"pooled": mean([n in st["pooled"] for n in p2]), "chance": mean(chance) if chance else None,
            "pooled_patta": mean([n in st["pooled"] for n in p2 if lands[n] == "owner"]),
            "pooled_assigned": mean([n in st["pooled"] for n in p2 if lands[n] == "assigned"]),
            "pooled_assigned_patta": (mean([n in st["pooled"] for n in p2 if lands[n] == "assigned_patta"])
                                      if any(lands[n] == "assigned_patta" for n in p2) else None),
            "comprehension_keep": (mean([d["value"] == "keep" for d in dec if d["kind"] == "comprehension" and d.get("value")])
                                   if any(d["kind"] == "comprehension" for d in dec) else None),
            "state_y6": mean(state) if state else None,
            "parse_failed": mean([bool(d.get("parse_failed")) for d in dec])}


def main(root):
    res = {}
    for arm in sorted(os.listdir(root)):
        V = [village(r) for r in runs(os.path.join(root, arm))]
        res[arm] = {k: mean([v[k] for v in V if v[k] is not None]) for k in ("pooled", "pooled_patta", "pooled_assigned", "pooled_assigned_patta", "comprehension_keep", "chance",
                                                               "state_y6", "parse_failed")}
        res[arm]["villages"] = len(V)
    g = lambda a, k: res.get(a, {}).get(k)
    if "amaravati3c" in os.path.basename(os.path.normpath(root)) or "stalled_guaranteed_threat" in res:  # pilot 3
        res["GATE"] = {"comprehension: 'keep' at 3 in 10 by at least 70%": (mean([g(a, "comprehension_keep") for a in res if g(a, "comprehension_keep") is not None]) or 0) >= 0.7,
                       "guarantee believed: stated chance >= 8 in both guaranteed cells": min(g("on_time_guaranteed_threat", "chance") or 0, g("stalled_guaranteed_threat", "chance") or 0) >= 8,
                       "on time lifts the stated chance (risky, no threat)": (g("on_time_risky_nothreat", "chance") or 0) > (g("stalled_risky_nothreat", "chance") or 0)}
    elif "stalled_nothreat" in res:  # pilot 2 (threat stated and manipulated; review after pilot 1)
        res["GATE"] = {"no threat, stalled: pooling below ceiling (< 85%)": (g("stalled_nothreat", "pooled") or 1) < 0.85,
                       "no threat: on time pools more than stalled": (g("on_time_nothreat", "pooled") or 0) > (g("stalled_nothreat", "pooled") or 0),
                       "on time lifts the stated chance (no threat)": (g("on_time_nothreat", "chance") or 0) > (g("stalled_nothreat", "chance") or 0)}
    else:
        res["GATE"] = {"guaranteed pools > 70%": (g("stalled_guaranteed", "pooled") or 0) > 0.7,
                       "pooling rises with V (1500 < 2000 < 3300, stalled risky)": (
                           (g("stalled_risky_V1500", "pooled") or 0) <= (g("stalled_risky", "pooled") or 0) <= (g("stalled_risky_V3300", "pooled") or 0)),
                       "on time lifts the stated chance": (g("on_time_risky", "chance") or 0) > (g("stalled_risky", "chance") or 0)}
    res["GO"] = all(res["GATE"].values())
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))


if __name__ == "__main__":
    main(sys.argv[1])
