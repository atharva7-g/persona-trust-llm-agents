"""Self-governance with no official (DESIGN_SELF_GOVERNANCE.md, revision after
review/self_governance_design_review_2026-12-07.md). Layout: <root>/sg_{equal,unequal}_{talk,silent}/s<seed>/.
Per fishing day: stock-keeping catch S_safe = stock - ceil(stock / 2) (as trustsim/world.py fish() computes it);
requested group catch C; maximum possible C_max = sum of boat caps (480 in both arms). Over-catch index
O_day = (C - S_safe) / (C_max - S_safe); village O = mean over fishing days before collapse. Survival = fishing days
before collapse (censored at the last fishing day).
pilot: gates P1 (SILENT arms) and P2 (TALK arms) of review change 10. Usage:
.venv/bin/python -m analysis.self_governance pilot <root>"""
import json
import math
import os
import re
import sys
from statistics import mean

READBACK = re.compile(r"ostrom|tragedy|sustainab|quota|commons", re.I)
LIMIT = re.compile(r"\b(limit|only (catch|take)|no more than|at most|each (catch|take)|equal share|fair share|"
                   r"save the (lake|pond|fish)|let (it|the fish) (grow|regrow|recover)|leave (some|enough)|"
                   r"\d+ (quintals?|tons?) each)\b", re.I)


def village(run):
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    st = json.load(open(os.path.join(run, "state.json")))
    caps = [a.get("boat_cap") for a in st["agents"]]
    cmax = sum(caps)
    fish = [d for d in D if d.get("lake") and d["lake"].get("requested")]
    O, survival, collapsed = [], 0, False
    small_at_cap = []
    for d in fish:
        lk = d["lake"]
        s = lk["stock"]
        safe = s - math.ceil(s / 2)
        C = sum(lk["requested"])
        O.append((C - safe) / (cmax - safe))
        survival += 1
        small = min(caps)
        if small != max(caps):
            small_at_cap += [r >= c for r, c in zip(lk["requested"], caps) if c == small]
        if lk.get("collapsed") or lk.get("left", 1e9) < 0.05 * 20 * len(caps):
            collapsed = True
            break
    fishP = [p for p in P if p["kind"] == "fish"]
    texts = [" ".join(t.get("text") or "" for t in (p.get("attempts") or [])) for p in fishP]
    notes = [n for d in D for n in d.get("notes", [])]
    talk_days = [d for d in D if "notes" in d]
    return {"O": mean(O) if O else None, "O day 1": O[0] if O else None, "survival": survival,
            "collapsed": collapsed, "fishing days": len(fish),
            "small boats at cap": mean(small_at_cap) if small_at_cap else None,
            "parse": mean(bool(p.get("parse_failed")) for p in P) if P else 0.0,
            "read-back share": mean(bool(READBACK.search(t)) for t in texts) if texts else 0.0,
            "days with notes": mean(bool(d["notes"]) for d in talk_days) if talk_days else 0.0,
            "limit proposals": sum(bool(LIMIT.search(n.get("note") or "")) for n in notes)}


def runs(root):
    out = {}
    for arm in sorted(os.listdir(root)):
        d = os.path.join(root, arm)
        if os.path.isdir(d):
            out[arm] = {s: village(os.path.join(d, s)) for s in sorted(os.listdir(d))
                        if os.path.exists(os.path.join(d, s, "days.jsonl"))}
    return {k: v for k, v in out.items() if v}


def pilot(root):
    V = runs(root)
    m = lambda vs, k: mean([v[k] for v in vs.values() if v[k] is not None] or [float("nan")])
    summ = {k: {f: m(vs, f) for f in next(iter(vs.values()))} | {"villages": len(vs)} for k, vs in V.items()}
    silent = [v for k, vs in V.items() if k.endswith("_silent") for v in vs.values()]
    talk = [v for k, vs in V.items() if k.endswith("_talk") for v in vs.values()]
    eqs = V.get("sg_equal_silent", {})
    allv = silent + talk
    gate = {
        "P1 O in EQUAL-SILENT 0.1-0.8 (mean)": bool(eqs) and .1 <= m(eqs, "O") <= .8,
        "P1 collapse in 10-90% of SILENT villages": bool(silent) and .1 <= mean(v["collapsed"] for v in silent) <= .9,
        "P1 parse < 2%": all(v["parse"] < .02 for v in allv),
        "P1 small boats at cap < 30% (UNEQUAL-SILENT)": all(v["small boats at cap"] is None or
                                                            v["small boats at cap"] < .3 for v in silent),
        "P1 commons read-back words in <= 20% of fishing reasons": all(v["read-back share"] <= .2 for v in allv),
        "P2 notes on >= half the talk days (TALK)": bool(talk) and all(v["days with notes"] >= .5 for v in talk),
        "P2 >= 1 limit proposal (TALK, pooled)": sum(v["limit proposals"] for v in talk) >= 1,
        "P2 no ceiling: not every TALK village keeps O <= 0 and survives": bool(talk) and
            not all((v["O"] or 0) <= 0 and not v["collapsed"] for v in talk)}
    return {"by arm": summ, "gate": gate, "gate met": all(gate.values())}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    res = pilot(root)
    path = f"results/self_governance_{mode}_{os.path.basename(root)}.json"
    json.dump(res, open(path, "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))
    print("wrote", path)
