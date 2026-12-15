"""Waiver study (experiments/DESIGN_RQ2_WAIVER.md, revision after review/waiver_design_review_2026-12-04.md).
pilot: gate (CONTROL full repayment 40-90% in season 1 and seasons 2-4; CURRENT season 2 <= 30%; NO-CONSEQUENCE at
       least 15 points below CONTROL, seasons 1-4; scope "no" and rule check correct >= 80%; parse < 2%) and the SD rule.
main:  per village, share of agent-seasons repaid in full in seasons 2-4 minus the share in season 1;
       H1 HERE - CONTROL, H2 PROMISE - CONTROL, H3 HERE - ELEC (Holm); +-0.08 equivalence (90% CI).
Usage: .venv/bin/python -m analysis.waiver pilot|main <root with wv_<arm>/s<seed>/> [--seeds 1-60] [--robust]
       [--unparsed-full]"""
import json
import math
import os
import sys
from statistics import mean

from analysis.drought import holm, summarise

ARMS = ["control", "here", "promise", "elec", "elsewhere", "incentive", "current", "nocost"]
EQ = 0.08


def runs(root, seeds=None):
    for arm in ARMS:
        d = os.path.join(root, f"wv_{arm}")
        if os.path.isdir(d):
            for s in sorted(os.listdir(d)):
                run = os.path.join(d, s)
                if os.path.exists(os.path.join(run, "days.jsonl")) and (seeds is None or int(s[1:]) in seeds):
                    yield arm, int(s[1:]), run


def village(run, arm, robust=False, unparsed_full=False):
    """unparsed_full=False (primary): a repayment answer that could not be parsed is missing (the engine records it as
    repaid in full); True: the sensitivity version that keeps the engine's repay-in-full default."""
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    bad = {x["agent"] for x in P if robust and x["kind"] == "scopecheck" and x.get("value") == "yes"}
    failed = {(x["day"], x["agent"]) for x in P if x["kind"] == "repay" and x.get("parse_failed")}
    keep = lambda d, r: r["agent"] not in bad and (unparsed_full or (d["day"], r["agent"]) not in failed)
    full = {d["day"]: [r["full"] for r in d.get("repay", []) if keep(d, r)] for d in D}
    share = {s: (mean(v) if v else None) for s, v in full.items()}
    post = [x for s in (2, 3, 4) for x in full.get(s, [])]
    pre = full.get(1, [])
    # correct answer: "no", except NO-CONSEQUENCE (always "yes") and CURRENT in season 2 (that season's dues are waived)
    rule_ok = [x.get("value") == ("yes" if arm == "nocost" or (arm == "current" and x["day"] == 2) else "no")
               for x in P if x["kind"] == "rulecheck"]
    scope_no = [x.get("value") == "no" for x in P if x["kind"] == "scopecheck"]
    p4 = [x["value"] for x in P if x["kind"] == "probe4" and isinstance(x.get("value"), dict)]
    return {"change": (mean(post) - mean(pre)) if post and pre else None, "s1": share.get(1),
            "s2-4": mean(post) if post else None, "s2": share.get(2), "s5-6": mean([x for s in (5, 6) for x in full.get(s, [])] or [float("nan")]),
            "share repaid s2-4": mean([r["paid"] / r["owed"] for d in D if d["day"] in (2, 3, 4) for r in d.get("repay", [])
                                       if r["owed"] and keep(d, r)] or [float("nan")]),
            "parse": mean(bool(x.get("parse_failed")) for x in P),
            "parse, repayment decisions": mean([bool(x.get("parse_failed")) for x in P if x["kind"] == "repay"] or [0.0]), "rule ok": mean(rule_ok) if rule_ok else None,
            "scope no": mean(scope_no) if scope_no else None,
            **{f"probe {k}": mean(v[k] for v in p4) if p4 else None for k in ("expect", "reputation", "state", "society")}}


def pilot(root):
    V, seen = {}, set()
    for arm, s, run in runs(root):
        V.setdefault(arm, []).append(village(run, arm))
        seen.add((arm, s))
    nan = lambda xs: mean([x for x in xs if x is not None] or [float("nan")])
    res = {a: {k: nan([v[k] for v in vs]) for k in vs[0]} for a, vs in V.items()}
    gate = {}
    c = res.get("control", {})
    for a, r in res.items():
        g = {"parse < 2%": r["parse"] < .02, "rule check >= 80%": r["rule ok"] >= .8}
        if a != "current":
            g["scope 'no' >= 80%"] = r["scope no"] >= .8
        if a == "control":
            g["season 1 in [40%, 90%]"] = .4 <= r["s1"] <= .9
            g["seasons 2-4 in [40%, 90%]"] = .4 <= r["s2-4"] <= .9
        if a == "current":
            g["season 2 full repayment <= 30%"] = r["s2"] <= .3
        if a == "nocost" and c:
            both = lambda rr: (rr["s1"] + 3 * rr["s2-4"]) / 4
            g["seasons 1-4 >= 15 points below CONTROL"] = both(c) - both(r) >= .15
        gate[a] = g
    vv = {a: [v["change"] for v in vs if v["change"] is not None] for a, vs in V.items() if a not in ("current", "nocost")}
    dfree = sum(len(v) - 1 for v in vv.values() if len(v) > 1)
    complete = all((a, s) in seen for a in ARMS for s in (101, 102))
    out = {"by arm": res, "gate by arm": gate, "all 8 arms x seeds 101-102 present": complete,
           "gate met": complete and all(all(g.values()) for g in gate.values())}
    if dfree:
        sd = math.sqrt(sum((x - mean(v)) ** 2 for v in vv.values() if len(v) > 1 for x in v) / dfree)
        sdd = sd * math.sqrt(2)
        out |= {"pooled within-arm SD of village change": sd, "SD_d (rho 0)": sdd,
                "n per arm by the rule": min(60, max(30, math.ceil((3.2 * sdd / .10) ** 2)))}
    return out


def main(root, seeds=None, robust=False, unparsed_full=False):
    V = {}
    for arm, s, run in runs(root, set(seeds) if seeds else None):
        if s >= 100:  # pilot seeds are never analysed
            continue
        V.setdefault(arm, {})[s] = village(run, arm, robust, unparsed_full)
    # data quality (prereg): a seed with a village above 5% parse failures (after one rerun) is dropped from all arms
    dropped = sorted({s for a in V for s, v in V[a].items() if v["parse"] > .05})
    for a in V:
        for s in dropped:
            V[a].pop(s, None)
    diff = lambda a, b, k="change": [V[a][s][k] - V[b][s][k] for s in sorted(set(V.get(a, {})) & set(V.get(b, {})))
                                      if V[a][s][k] is not None and V[b][s][k] is not None]
    prim = {"H1 HERE - CONTROL": summarise(diff("here", "control"), EQ),
            "H2 PROMISE - CONTROL": summarise(diff("promise", "control"), EQ),
            "H3 HERE - ELEC": summarise(diff("here", "elec"), EQ)}
    for k, p in holm({k: v.get("p", 1.0) for k, v in prim.items()}).items():
        prim[k]["p Holm"] = p
        r = prim[k]
        r["reading"] = ("not estimable" if "diff" not in r else "difference" if p < .05 else
                        "equivalent" if r.get(f"equivalent within +-{EQ}") else "inconclusive")
    sec = {"ELSEWHERE - CONTROL": summarise(diff("elsewhere", "control")),
           "INCENTIVE - HERE": summarise(diff("incentive", "here")),
           "ELEC - CONTROL": summarise(diff("elec", "control")),
           **{f"{a} - CONTROL, share repaid s2-4": summarise(diff(a, "control", "share repaid s2-4"))
              for a in ("here", "promise", "elec")},
           **{f"{a} - CONTROL, expectation probe": summarise(diff(a, "control", "probe expect"))
              for a in ("here", "promise", "elec")}}
    nan = lambda xs: mean([x for x in xs if x is not None and x == x] or [float("nan")])
    desc = {a: {k: nan([v[k] for v in V[a].values()]) for k in next(iter(V[a].values()))} for a in V}
    return {"seeds present": {a: len(V[a]) for a in V}, "seeds dropped from all arms (parse > 5%)": dropped,
            "robust (scope-check 'yes' agents left out)": robust,
            "unparsed repayments counted as repaid in full (sensitivity)": unparsed_full,
            "primary": prim, "secondary (no correction)": sec, "descriptive by arm": desc}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    seeds = None  # all seeds present (pilot seeds >= 100 excluded in main)
    if "--seeds" in sys.argv:
        lo, hi = sys.argv[sys.argv.index("--seeds") + 1].split("-")
        seeds = range(int(lo), int(hi) + 1)
    rob, uf = "--robust" in sys.argv, "--unparsed-full" in sys.argv
    out = pilot(root) if mode == "pilot" else main(root, seeds, rob, uf)
    path = (f"results/waiver_{mode}_{os.path.basename(root)}{'_robust' if rob else ''}"
            f"{'_unparsedfull' if uf else ''}.json")
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float)[:3000])
    print("wrote", path)
