"""Institutions x model x persona at the lake (experiments/DESIGN_INSTITUTIONS.md, review/institutions_review_2026-12-01.md).
Village-level outcomes from days.jsonl / decisions.jsonl: harvest efficiency (days 1-9 and day 10), collapse and its day,
cases per village (sanctions + let-offs; manipulation check), mean trust in the sarpanch, parse failures.
Usage:
  .venv/bin/python -m analysis.institutions pilot <root>     root/<arm>[_nopersona]/s<seed>/  (pilot gate)
  .venv/bin/python -m analysis.institutions summary <root>"""
import json
import os
import sys
from collections import defaultdict
from statistics import mean


def village(run):
    cfg = json.load(open(os.path.join(run, "config.json")))
    days = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    dec = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    # sustained-yield benchmark at the start stock (review P4: recompute for the pilot's start stock): everyone at the
    # announced share keeps the lake at its start level and catches half of it each day
    cap = cfg["cap_per_agent"] * cfg["n_agents"]
    msy = cap * cfg.get("start_frac", 1.0) / 2
    caught = {d["day"]: sum((d.get("lake") or {}).get("caught") or []) for d in days}
    collapse = next((d["day"] for d in days if (d.get("lake") or {}).get("collapsed")), None)
    cases = sum(len((d.get("lake") or {}).get("sanctions") or []) + len((d.get("lake") or {}).get("let_off") or []) for d in days)
    trust = [x["value"]["official"] for x in dec if x["kind"] == "survey" and isinstance(x.get("value"), dict)
             and isinstance(x["value"].get("official"), int)]
    asked = [x for x in dec if x["kind"] in ("fish", "survey", "talk")]
    return {"eff_1_9": sum(caught.get(k, 0) for k in range(1, 10)) / (9 * msy), "eff_10": caught.get(10, 0) / msy,
            "collapsed": collapse is not None, "collapse_day": collapse, "cases": cases,
            "collapsed_1_9": collapse is not None and collapse < cfg["days"],
            "trust_sarpanch": mean(trust) if trust else None,
            "parse_fail": mean(x.get("parse_failed", False) for x in asked) if asked else 0, "cap": cap}


def load(root):
    out = defaultdict(list)
    for cell in sorted(os.listdir(root)):
        p = os.path.join(root, cell)
        if not os.path.isdir(p):
            continue
        for s in sorted(os.listdir(p)):
            r = os.path.join(p, s)
            if os.path.exists(os.path.join(r, "days.jsonl")):
                out[cell].append(village(r))
    return out


def summary(root):
    res = {}
    for cell, V in load(root).items():
        res[cell] = {"villages": len(V), "efficiency days 1-9": mean(v["eff_1_9"] for v in V),
                     "collapse share": mean(v["collapsed"] for v in V), "cases per village": mean(v["cases"] for v in V),
                     "trust in sarpanch": mean([v["trust_sarpanch"] for v in V if v["trust_sarpanch"] is not None] or [0]),
                     "parse failures": mean(v["parse_fail"] for v in V)}
    return res


def pilot(root):
    """Pilot gate (review section 4): A0 collapse share 30-70%; at least 70% of A3 villages with one or more case;
    parse failures under 2%. Collapse is counted before the last day (days 1-9, the review's primary window); the first
    pilot (2026-12-02) counted day-10 end-game collapses too, which hid that no lake collapsed on days 1-9."""
    S, V = summary(root), load(root)
    a0 = [c for c in S if c.startswith("inst_A0")]
    a3 = [c for c in S if c.startswith("inst_A3")]
    out = {"cells": S}
    if a0 and a3:
        col = mean(v["collapsed_1_9"] for c in a0 for v in V[c])
        out["A0 collapse share incl. day 10 (end game, reported)"] = mean(v["collapsed"] for c in a0 for v in V[c])
        case = mean(v["cases"] >= 1 for c in a3 for v in V[c])
        pf = mean(v["parse_fail"] for c in S for v in V[c])
        out["gates"] = {"A0 collapse days 1-9, 0.3-0.7": [col, 0.3 <= col <= 0.7], "A3 villages with a case >= 0.7": [case, case >= 0.7],
                        "parse failures < 0.02": [pf, pf < 0.02]}
    return out


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2]
    res = pilot(root) if mode == "pilot" else summary(root)
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
