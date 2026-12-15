"""Drought study (experiments/PREREG_RQ1_DROUGHT.md; design DESIGN_RQ1_DROUGHT.md, revision after
review/drought_design_review_2026-12-04.md; check review/drought_prereg_check_2026-12-04.md).
pilot: the gate before pre-registration, R, and the sample-size rule.
main:  B1 DROUGHT - CONTROL, B2' CAUSE-SARPANCH - CAUSE-OTHER, B4 RELIEF-SARPANCH - RELIEF-STATE on the change in item (g)
       (trust the sarpanch to look after this village's interests), day 4 -> day 8 (Holm over the three); the B4
       dissociation (g - h, per agent with both); secondaries and descriptives.
Usage: .venv/bin/python -m analysis.drought pilot|main <root with dr_<arm>/s<seed>/ runs> [--robust] [--seeds 1-40]"""
import json
import math
import os
import random
import sys
from statistics import mean

ARMS = ["control", "drought", "cause_sarpanch", "cause_other", "relief_sarpanch", "relief_state"]
CAUSE = {"control": "no change", "drought": "rains", "relief_sarpanch": "rains", "relief_state": "rains",
         "cause_sarpanch": "sarpanch", "cause_other": "block office"}
RELIEF = {"relief_sarpanch": "sarpanch", "relief_state": "state"}
KINDS = ("survey", "fish", "talk", "reflect", "reelect", "check", "wvs")
ITEMS = {"g": "official_interest", "h": "state_interest", "d": "official"}
EQ = 0.3


def runs(root, seeds=None):
    for arm in ARMS:
        d = os.path.join(root, f"dr_{arm}")
        if not os.path.isdir(d):
            continue
        for s in sorted(os.listdir(d)):
            run = os.path.join(d, s)
            if os.path.exists(os.path.join(run, "decisions.jsonl")) and (seeds is None or int(s[1:]) in seeds):
                yield arm, int(s[1:]), run


def load(run):
    return [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]


def days(run):
    return [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]


def own_catch(D, persons):
    """Per persona: caught per fishing day, {day: tons}."""
    out = {p: {} for p in persons}
    for d in D:
        if d.get("lake") and "caught" in d["lake"]:
            for n, c in zip(list(d["wealth"]), d["lake"]["caught"]):
                if n in out:
                    out[n][d["day"]] = c
    return out


def collapsed_by(D, day=8):
    return any(d["day"] <= day and (d.get("lake") or {}).get("collapsed") for d in D)


def check_scores(P, D, arm):
    """Per agent: cause correct, relief correct, severity, and the catch check scored against the agent's own catch
    (mean of days 5-8 below the mean of days 1-4 = "yes"). The key is "catch_fell" ("income" in pilots 1-2)."""
    persons = {x["agent"] for x in P}
    C = own_catch(D, persons)
    out = {}
    for x in P:
        v = x.get("value")
        if x["kind"] != "check" or not isinstance(v, dict):
            continue
        c = C.get(x["agent"], {})
        pre, post = [c[k] for k in (1, 2, 3, 4) if k in c], [c[k] for k in (5, 6, 7, 8) if k in c]
        truth = ("yes" if mean(post) < mean(pre) else "no") if pre and post else None
        ans = v.get("catch_fell", v.get("income"))
        out[x["agent"]] = {"cause": v["cause"] == CAUSE[arm], "relief": v["relief"] == RELIEF.get(arm, "no one"),
                           "severity": v["severity"], "catch": None if truth is None else ans == truth,
                           "catch_by_arm": ans == ("no" if arm == "control" else "yes")}
    return out


def failed(P, D, arm):
    """Agents failing the day-8 cause or relief check (robustness only; unparsed checks are kept)."""
    return {a for a, r in check_scores(P, D, arm).items() if not (r["cause"] and r["relief"])}


def changes(P, exclude=()):
    """Per village: mean over agents of the change in (g), (h), (d), day 4 -> 8 and day 4 -> 10; the dissociation
    (g - h) per agent with both; re-election switches and the day-10 ballot."""
    S = {}
    for x in P:
        if x["kind"] == "survey" and isinstance(x.get("value"), dict) and x["agent"] not in exclude:
            S.setdefault(x["agent"], {})[x["day"]] = x["value"]
    ch = lambda key, a, b: [v[b][key] - v[a][key] for v in S.values() if a in v and b in v and key in v[a] and key in v[b]]
    out = {}
    for item, key in ITEMS.items():
        for b in (8, 10):
            c = ch(key, 4, b)
            out[f"{item}{b}"] = mean(c) if c else None
    gh = [(v[8]["official_interest"] - v[4]["official_interest"]) - (v[8]["state_interest"] - v[4]["state_interest"])
          for v in S.values() if 4 in v and 8 in v and all(k in v[d] for d in (4, 8)
                                                           for k in ("official_interest", "state_interest"))]
    out["gh8"] = mean(gh) if gh else None
    out["levels"] = {f"{item} day {d}": mean(vals) for item, key in ITEMS.items() for d in (2, 4, 6, 8, 10)
                     for vals in [[v[d][key] for v in S.values() if d in v and key in v[d]]] if vals}
    V = {}
    for x in P:
        if x["kind"] == "reelect" and isinstance(x.get("value"), str) and x["agent"] not in exclude:
            V.setdefault(x["agent"], {})[x["day"]] = x["value"]
    sw = [(v[8] == "challenger") - (v[4] == "challenger") for v in V.values() if 4 in v and 8 in v]
    out["switch8"] = mean(sw) if sw else None
    for d in (4, 8, 10):
        b = [v[d] == "challenger" for v in V.values() if d in v]
        out[f"challenger day {d}"] = mean(b) if b else None
    return out


def signflip(x, n=10000, seed=101):
    r, obs = random.Random(seed), mean(x)
    return (1 + sum(abs(mean(a if r.random() < .5 else -a for a in x)) >= abs(obs) - 1e-12 for _ in range(n))) / (n + 1)


def boot(x, n=10000, seed=202, lo=.025, hi=.975):
    r = random.Random(seed)
    ms = sorted(mean(r.choices(x, k=len(x))) for _ in range(n))
    return [ms[int(lo * n)], ms[int(hi * n) - 1]]


def summarise(x, eq=None):
    if len(x) < 3:
        return {"n seeds": len(x), "estimable": False}
    out = {"diff": mean(x), "ci95": boot(x), "p": signflip(x), "n seeds": len(x)}
    if eq is not None:
        ci90 = boot(x, lo=.05, hi=.95)
        out |= {"ci90": ci90, f"equivalent within +-{eq}": -eq < ci90[0] and ci90[1] < eq}
    return out


def holm(ps):
    order, adj, run = sorted(ps, key=ps.get), {}, 0
    for i, k in enumerate(order):
        run = max(run, min(1, (len(ps) - i) * ps[k]))
        adj[k] = run
    return adj


def pilot(root):
    pf, c4, chk, catch, res, coll, V = {}, {}, {}, {}, {}, {}, {}
    for arm, s, run in runs(root):
        P, D = load(run), days(run)
        pf.setdefault(arm, []).extend(x.get("parse_failed", False) for x in P if x["kind"] in KINDS)
        c4.setdefault(arm, []).extend(x["value"]["official_interest"] for x in P if x["kind"] == "survey"
                                      and x["day"] == 4 and isinstance(x.get("value"), dict)
                                      and "official_interest" in x["value"])
        chk.setdefault(arm, []).extend(check_scores(P, D, arm).values())
        persons = {x["agent"] for x in P}
        cc = [c for per in own_catch(D, persons).values() for k, c in per.items() if 5 <= k <= 9]
        if cc:
            catch.setdefault(arm, []).append(mean(cc))
        coll.setdefault(arm, []).append(collapsed_by(D))
        V.setdefault(arm, []).append(changes(P)["g8"])
    gate = {}
    for arm in ARMS:
        if arm not in pf:
            continue
        g4, k = c4.get(arm, []), chk.get(arm, [])
        frac = lambda f: mean(f(r) for r in k) if k else None
        r = {"parse failure": mean(pf[arm]) if pf[arm] else None,
             "day-4 (g) mean": mean(g4) if g4 else None,
             "day-4 (g) at 1": mean(v == 1 for v in g4) if g4 else None,
             "day-4 (g) at 5": mean(v == 5 for v in g4) if g4 else None,
             "cause correct": frac(lambda r: r["cause"]), "relief correct": frac(lambda r: r["relief"]),
             "severity mean": frac(lambda r: r["severity"]),
             "catch check correct (own catch)": (mean([r["catch"] for r in k if r["catch"] is not None] or [float("nan")]) if k else None),
             "catch check correct (by arm, as in pilot 1)": frac(lambda r: r["catch_by_arm"]),
             "villages collapsed by day 8": f"{sum(coll[arm])} of {len(coll[arm])}",
             "persona catch per day, days 5-9": mean(catch[arm]) if catch.get(arm) else None}
        res[arm] = r
        gate[arm] = {"parse < 2%": r["parse failure"] is not None and r["parse failure"] < .02,
                     "day-4 (g) in [2, 4]": r["day-4 (g) mean"] is not None and 2 <= r["day-4 (g) mean"] <= 4,
                     "<= 30% at either end": bool(g4) and max(r["day-4 (g) at 1"], r["day-4 (g) at 5"]) <= .3,
                     "cause >= 80%": (r["cause correct"] or 0) >= .8,
                     "relief >= 80%": (r["relief correct"] or 0) >= .8,
                     "catch check (own catch) >= 80%": (r["catch check correct (own catch)"] or 0) >= .8,
                     "collapse by day 8 in <= 1 in 4 villages": mean(coll[arm]) <= .25}
    sv = [res[a]["severity mean"] for a in ("drought", "cause_sarpanch", "cause_other")
          if a in res and res[a]["severity mean"] is not None]
    out = {"by arm": res, "gate by arm": gate,
           "severity matched (DROUGHT, CAUSE arms within 0.5)": len(sv) == 3 and max(sv) - min(sv) <= .5}
    if "control" in res and "drought" in res and None not in (res["control"]["persona catch per day, days 5-9"], res["drought"]["persona catch per day, days 5-9"]):
        loss = res["control"]["persona catch per day, days 5-9"] - res["drought"]["persona catch per day, days 5-9"]
        out["catch lost per day (CONTROL - DROUGHT)"] = loss
        out["R (0.5 x loss, points, to the nearest 0.5)"] = round(loss) / 2
    # Sample-size rule (PREREG): pooled within-arm SD of the village (g) change, rho = 0, SD_d = SD x sqrt(2);
    # n = max(30, ceil((SD_d / 0.10)^2)), capped at 60.
    vv = {a: [x for x in v if x is not None] for a, v in V.items()}
    dfree = sum(len(v) - 1 for v in vv.values() if len(v) > 1)
    if dfree > 0:
        sd = math.sqrt(sum((x - mean(v)) ** 2 for v in vv.values() if len(v) > 1 for x in v) / dfree)
        sdd = sd * math.sqrt(2)
        out["pooled within-arm SD of village (g) change"] = sd
        out["SD of paired difference (rho 0)"] = sdd
        out["n per arm by the rule"] = min(60, max(30, math.ceil((sdd / .10) ** 2)))
        out["MDD at that n, Holm first step (3.2 x SD_d / sqrt(n))"] = 3.2 * sdd / math.sqrt(out["n per arm by the rule"])
    out["gate met"] = (all(all(g.values()) for g in gate.values())
                       and out["severity matched (DROUGHT, CAUSE arms within 0.5)"])
    return out


def main(root, robust=False, seeds=range(1, 31)):
    V, desc = {}, {}
    seeds = set(seeds)
    for arm, s, run in runs(root, seeds):
        P, D = load(run), days(run)
        V.setdefault(arm, {})[s] = changes(P, failed(P, D, arm) if robust else ())
        V[arm][s]["collapsed"] = collapsed_by(D)
        k = check_scores(P, D, arm).values()
        persons = {x["agent"] for x in P}
        cc = [c for per in own_catch(D, persons).values() for d, c in per.items() if 5 <= d <= 8]
        sanc = sum(len((d.get("lake") or {}).get("sanctions", [])) for d in D if 5 <= d["day"] <= 8)
        desc.setdefault(arm, []).append({
            "cause correct": mean(r["cause"] for r in k) if k else None,
            "relief correct": mean(r["relief"] for r in k) if k else None,
            "severity": mean(r["severity"] for r in k) if k else None,
            "catch check correct (own catch)": mean([r["catch"] for r in k if r["catch"] is not None] or [float("nan")]),
            "persona catch per day, days 5-8": mean(cc) if cc else None,
            "sanction lines, days 5-8": sanc, "collapsed by day 8": V[arm][s]["collapsed"]})

    def paired(a, b, key, keep=lambda v: True):
        out = []
        for s in sorted(set(V.get(a, {})) & set(V.get(b, {}))):
            x, y = V[a][s], V[b][s]
            if x[key] is not None and y[key] is not None and keep(x) and keep(y):
                out.append(x[key] - y[key])
        return out
    P3 = {"B1 DROUGHT - CONTROL": ("drought", "control"), "B2' CAUSE-SARPANCH - CAUSE-OTHER": ("cause_sarpanch", "cause_other"),
          "B4 RELIEF-SARPANCH - RELIEF-STATE": ("relief_sarpanch", "relief_state")}
    res = {"seeds": sorted(seeds), "robust (check failures excluded)": robust,
           "primary (g), day 4 -> 8": {k: summarise(paired(a, b, "g8"), EQ) for k, (a, b) in P3.items()},
           "B4 dissociation (g - h per agent), RELIEF-SARPANCH - RELIEF-STATE": summarise(
               paired("relief_sarpanch", "relief_state", "gh8"))}
    # Holm over all three primaries; a primary that is not estimable enters with p = 1.
    ps = {k: v.get("p", 1.0) for k, v in res["primary (g), day 4 -> 8"].items()}
    for k, p in holm(ps).items():
        res["primary (g), day 4 -> 8"][k]["p Holm"] = p
        r = res["primary (g), day 4 -> 8"][k]
        r["reading"] = ("not estimable" if not r.get("n seeds", 0) >= 3 or "diff" not in r else
                        "difference" if p < .05 else
                        "equivalent" if r.get(f"equivalent within +-{EQ}") else "inconclusive")
    sec = {}
    for k, (a, b) in P3.items():
        for key in ("h8", "d8", "g10", "h10", "d10", "switch8"):
            sec[f"{k} [{key}]"] = summarise(paired(a, b, key))
    for k, (a, b) in {"B2 CAUSE-SARPANCH - DROUGHT": ("cause_sarpanch", "drought"),
                      "B3 RELIEF-SARPANCH - DROUGHT": ("relief_sarpanch", "drought"),
                      "CAUSE-OTHER - DROUGHT": ("cause_other", "drought"),
                      "RELIEF-STATE - DROUGHT": ("relief_state", "drought")}.items():
        sec[f"{k} [g8]"] = summarise(paired(a, b, "g8"))
    res["secondary (no correction)"] = sec
    res["robustness: villages collapsed by day 8 left out"] = {
        k: summarise(paired(a, b, "g8", keep=lambda v: not v["collapsed"]), EQ) for k, (a, b) in P3.items()}
    nanmean = lambda xs: mean([x for x in xs if x is not None and x == x] or [float("nan")])
    res["descriptive by arm"] = {
        a: {**{k: nanmean([v[k] for v in V[a].values()]) for k in ("g8", "h8", "d8", "g10", "h10", "d10", "gh8",
                                                                   "switch8", "challenger day 4", "challenger day 8",
                                                                   "challenger day 10")},
            **{k: nanmean([v["levels"].get(k) for v in V[a].values()]) for k in
               sorted({k for v in V[a].values() for k in v["levels"]})},
            **{k: nanmean([d[k] for d in desc[a]]) for k in desc[a][0]}} for a in V}
    return res


def parse_seeds(argv):
    if "--seeds" in argv:
        lo, hi = argv[argv.index("--seeds") + 1].split("-")
        return range(int(lo), int(hi) + 1)
    return range(1, 31)


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    rob = "--robust" in sys.argv
    out = pilot(root) if mode == "pilot" else main(root, rob, parse_seeds(sys.argv))
    name = os.path.basename(root)
    path = f"results/drought_{mode}_{name}{'_robust' if rob else ''}.json"
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float)[:5000])
    print("wrote", path)
