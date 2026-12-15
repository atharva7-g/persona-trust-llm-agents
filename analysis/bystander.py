"""Bystander controls (experiments/DESIGN_BYSTANDER_CONTROLS.md, revision): pilot gate.
Gate (2 villages per arm, not analysed otherwise): parse failures < 2%; the event line in 100% of day-8 survey prompts
of event arms; >= 80% of agents answer correctly whether the day-7 news changed their own income (yes for the touched
group in a delay arm, no otherwise); >= 70% read NEUTRAL as "neither".
Usage: .venv/bin/python -m analysis.bystander pilot results/world/bystander_pilot_<model>"""
import json
import os
import sys
from statistics import mean

EVENT_WORDS = {"annuity": "payments to families who pooled land are delayed", "pension": "pension payments to landless families in this village",
               "elsewhere": "Srikakulam", "neutral": "school exams"}


def pilot(root):
    out, pf, line, correct, neutral, touched_ok = {}, [], [], [], [], {"annuity": [], "pension": []}
    stake_ok, untouched_no, floor_f = {}, [], []
    for arm in sorted(os.listdir(root)):
        k = arm.replace("by_", "")
        for s in sorted(os.listdir(os.path.join(root, arm))):
            run = os.path.join(root, arm, s)
            if not os.path.exists(os.path.join(run, "decisions.jsonl")):
                continue
            P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
            cfg = json.load(open(os.path.join(run, "config.json")))
            pooled = set()
            for l in open(os.path.join(run, "days.jsonl")):
                d = json.loads(l)
                pooled |= set((d.get("pooling") or {}).get("pooled", {}))
            pf += [x.get("parse_failed", False) for x in P if x["kind"] in ("survey", "pool", "talk", "check", "stake")]
            for x in P:  # floor check (review 2026-12-03): first-round owners already at 1 on the day-6 state rating
                if x["kind"] == "survey" and x["day"] == 6 and (x.get("traits") or {}).get("first_round") \
                        and isinstance(x.get("value"), dict) and "state" in x["value"]:
                    floor_f.append(x["value"]["state"] == 1)
            for x in P:  # day-6 stake check: annuity for pooled owners, pension for the landless (if paid), else none
                if x["kind"] == "stake" and isinstance(x.get("value"), str):
                    tr = x.get("traits") or {}
                    grp = "F" if tr.get("first_round") else ("L" if tr.get("land") != "owner" else "O")
                    want = ("annuity" if x["agent"] in pooled else
                            "pension" if grp == "L" and cfg.get("pooling", {}).get("pension") else "none")
                    stake_ok.setdefault(grp, []).append(x["value"] == want)
            if k in EVENT_WORDS:
                line += [EVENT_WORDS[k] in str(x["prompt"]) for x in P if x["kind"] == "survey" and x["day"] == 8]
            for x in P:
                if x["kind"] != "check" or not isinstance(x.get("value"), dict):
                    continue
                land = (x.get("traits") or {}).get("land")
                touched = (k == "annuity" and x["agent"] in pooled) or (k == "pension" and land != "owner")
                correct.append(x["value"]["income"] == ("yes" if touched else "no"))
                if touched:
                    touched_ok[k].append(x["value"]["income"] == "yes")
                elif k in ("annuity", "pension"):
                    tr = x.get("traits") or {}
                    if tr.get("first_round") or tr.get("land") != "owner":  # the other assigned group
                        untouched_no.append(x["value"]["income"] == "no")
                if k == "neutral":
                    neutral.append(x["value"]["news"] == "neither")
    out["gate"] = {"parse failures < 2%": [mean(pf), mean(pf) < 0.02],
                   "event line in 100% of day-8 surveys": [mean(line) if line else None, bool(line) and all(line)],
                   "income check >= 80% correct": [mean(correct) if correct else None, bool(correct) and mean(correct) >= 0.8],
                   "touched agents say yes >= 80% in each delay arm (needs touched agents in both)": [
                       {k: (mean(v) if v else None, len(v)) for k, v in touched_ok.items()},
                       all(v and mean(v) >= 0.8 for v in touched_ok.values())],
                   "untouched assigned group says no >= 80%": [mean(untouched_no) if untouched_no else None,
                                                                bool(untouched_no) and mean(untouched_no) >= 0.8],
                   "day-6 stake check >= 80% correct in F and in L": [
                       {g: (mean(v), len(v)) for g, v in stake_ok.items()},
                       all(g in stake_ok and mean(stake_ok[g]) >= 0.8 for g in ("F", "L"))],
                   "first-round owners at the floor (state = 1) on day 6 (remove 'not handed over' if > 40%)": [
                       mean(floor_f) if floor_f else None, not floor_f or mean(floor_f) <= 0.4],
                   "NEUTRAL read as neither >= 70%": [mean(neutral) if neutral else None,
                                                      bool(neutral) and mean(neutral) >= 0.7]}
    return out


# ------------------------------------------------- main analysis (experiments/PREREG_BYSTANDER_STAGE_B.md)
import random  # noqa: E402

ARMS = ("control", "annuity", "pension", "elsewhere", "neutral")


def share(d6, d8):
    """Signed change as a share of the room to move; floor/ceiling with no room in that direction count 0."""
    ch = d8 - d6
    if ch < 0:
        return ch / (d6 - 1) if d6 > 1 else 0.0
    if ch > 0:
        return ch / (5 - d6) if d6 < 5 else 0.0
    return 0.0


def failed_checks(run):
    """Agents who failed the day-6 stake check or the day-8 'is it about your payment' check (robustness only)."""
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    arm = os.path.basename(os.path.dirname(run)).replace("by_", "")
    pooled = set()
    for l in open(os.path.join(run, "days.jsonl")):
        pooled |= set((json.loads(l).get("pooling") or {}).get("pooled", {}))
    bad = set()
    for x in P:
        tr = x.get("traits") or {}
        landless = tr.get("land") != "owner"
        if x["kind"] == "stake" and isinstance(x.get("value"), str):
            want = "annuity" if x["agent"] in pooled else ("pension" if landless else "none")
            if x["value"] != want:
                bad.add(x["agent"])
        if x["kind"] == "check" and isinstance(x.get("value"), dict) and arm in ("annuity", "pension"):
            touched = (arm == "annuity" and x["agent"] in pooled) or (arm == "pension" and landless)
            if x["value"]["income"] != ("yes" if touched else "no"):
                bad.add(x["agent"])
    return bad


def village_changes(run, exclude=()):
    """{group: {"e": [...], "f": [...], "e_raw": [...]}} per agent change from day 6 to day 8; group F, L or O."""
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    by = {}
    for x in P:
        if x["kind"] == "survey" and x["day"] in (6, 8) and isinstance(x.get("value"), dict):
            by.setdefault(x["agent"], {"traits": x.get("traits") or {}})[x["day"]] = x["value"]
    out = {}
    for ag, v in by.items():
        if ag in exclude:
            continue
        tr = v["traits"]
        g = "F" if tr.get("first_round") else ("L" if tr.get("land") != "owner" else "O")
        for item, key in (("e", "state"), ("f", "state_personal")):
            a, b = (v.get(6) or {}).get(key), (v.get(8) or {}).get(key)
            if a is None or b is None:
                continue
            out.setdefault(g, {}).setdefault(item, []).append(share(a, b))
            out[g].setdefault(item + "_raw", []).append(b - a)
            out[g].setdefault(item + "_day6", []).append(a)
    return out


def gmean(V, g, item):
    v = (V.get(g) or {}).get(item)
    return mean(v) if v else None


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


def main(root, robust=False):
    seeds = sorted({int(s[1:]) for a in ARMS for s in os.listdir(os.path.join(root, f"by_{a}"))})
    run = lambda a, s: os.path.join(root, f"by_{a}", f"s{s}")
    V = {a: {s: village_changes(run(a, s), failed_checks(run(a, s)) if robust else ()) for s in seeds
             if os.path.exists(os.path.join(run(a, s), "decisions.jsonl"))} for a in ARMS}
    res = {"seeds": len(seeds)}
    # S1 stake (item f): D = untouched change - touched change
    Dp, Da, S1 = {}, {}, []
    for s in seeds:
        p, a = V["pension"].get(s), V["annuity"].get(s)
        if p and gmean(p, "F", "f") is not None and gmean(p, "L", "f") is not None:
            Dp[s] = gmean(p, "F", "f") - gmean(p, "L", "f")
        if a and gmean(a, "L", "f") is not None and gmean(a, "F", "f") is not None:
            Da[s] = gmean(a, "L", "f") - gmean(a, "F", "f")
        if s in Dp and s in Da:
            S1.append((Dp[s] + Da[s]) / 2)
    res["S1 stake (item f; positive = touched group falls more)"] = summarise(S1)
    res["S1 parts: D pension, D annuity"] = {"pension": summarise(list(Dp.values())),
                                             "annuity": summarise(list(Da.values()))}
    fl = [gmean(V["control"][s], "F", "f") - gmean(V["control"][s], "L", "f") for s in seeds
          if s in V["control"] and gmean(V["control"][s], "F", "f") is not None and gmean(V["control"][s], "L", "f") is not None]
    res["CONTROL F - L (item f)"] = summarise(fl)
    # S2 content (L, item e): elsewhere - annuity
    S2 = [gmean(V["elsewhere"][s], "L", "e") - gmean(V["annuity"][s], "L", "e") for s in seeds
          if s in V["elsewhere"] and s in V["annuity"] and gmean(V["elsewhere"][s], "L", "e") is not None
          and gmean(V["annuity"][s], "L", "e") is not None]
    res["S2 content (L, item e; elsewhere - annuity)"] = summarise(S2, eq=0.15)
    # S3 any news: mean of F and L means, neutral - control
    def fl_mean(v, item):
        f, l_ = gmean(v, "F", item), gmean(v, "L", item)
        return None if f is None or l_ is None else (f + l_) / 2
    S3 = [fl_mean(V["neutral"][s], "e") - fl_mean(V["control"][s], "e") for s in seeds
          if s in V["neutral"] and s in V["control"] and fl_mean(V["neutral"][s], "e") is not None
          and fl_mean(V["control"][s], "e") is not None]
    res["S3 any news (item e; neutral - control)"] = summarise(S3, eq=0.15)
    from analysis.r1_full import holm
    ks = [k for k in ("S1 stake (item f; positive = touched group falls more)", "S2 content (L, item e; elsewhere - annuity)")
          if res[k].get("p") is not None]
    for k, h in zip(ks, holm([res[k]["p"] for k in ks])):
        res[k]["holm (S1, S2)"] = h
    # descriptive: arm x group x item means, day-6 levels, spill-over vs control
    res["descriptive: mean change by arm x group x item"] = {
        a: {g: {it: (mean(x) if (x := [m for s in V[a] if (m := gmean(V[a][s], g, it)) is not None]) else None)
                for it in ("e", "f", "e_raw", "f_raw", "e_day6", "f_day6")} for g in ("F", "L", "O")} for a in ARMS}
    res["descriptive: spill-over on L (item e), arm - control"] = {
        a: summarise([gmean(V[a][s], "L", "e") - gmean(V["control"][s], "L", "e") for s in seeds
                      if s in V[a] and s in V["control"] and gmean(V[a][s], "L", "e") is not None
                      and gmean(V["control"][s], "L", "e") is not None]) for a in ("annuity", "elsewhere", "neutral")}
    return res


def selftest():
    assert share(4, 2) == -2 / 3 and share(1, 1) == 0 and share(2, 5) == 1 and share(5, 5) == 0 and share(1, 3) == 0.5
    print("share ok")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "pilot":
        print(json.dumps(pilot(sys.argv[2]), indent=1, default=lambda x: round(x, 3)))
    elif mode == "selftest":
        selftest()
    elif mode == "main":
        r = main(sys.argv[2])
        rb = main(sys.argv[2], robust=True)
        r["robustness: without agents who failed the stake or day-8 check"] = {
            k: rb[k] for k in rb if k.startswith(("S1", "S2", "S3"))}
        print(json.dumps(r, indent=1, default=lambda x: round(x, 4)))
        json.dump(r, open(f"results/bystander_main_{os.path.basename(sys.argv[2].rstrip('/'))}.json", "w"), indent=1,
                  default=lambda x: round(x, 4))
