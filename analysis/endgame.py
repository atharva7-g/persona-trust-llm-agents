"""End-game study (experiments/DESIGN_INSTITUTIONS_ENDGAME.md, revision): village-level outcomes and the pilot gate.
- Primary: share of villagers asking above the announced per-villager share on the last day T.
- Secondary: the same on days T-1 and T-2 and on earlier days; capped ask/share; collapse on day T and before.
- Manipulation check: share of fishing answers whose reasoning mentions the end (fixed keyword list, below) on day T,
  T-1, T-2 and earlier.
Usage: .venv/bin/python -m analysis.endgame pilot results/world/inst_egpilot_qwen36"""
import json
import os
import re
import sys
from collections import defaultdict
from statistics import mean

# narrow list (primary manipulation check; prereg review): words that name the end itself, not the season text's
# "monsoon"/"rains", which every cell's prompt names every day
END_NARROW = re.compile(r"last day|final day|season ends|season is ending|end of the season|last fishing day|"
                        r"last chance|final chance", re.I)
END_WORDS = re.compile(r"last day|final day|season ends|end of the season|season is ending|last fishing day|"
                       r"rains (?:come|arrive|will)|monsoon|no tomorrow|no future fishing|final chance|last chance",
                       re.I)


def village(run):
    cfg = json.load(open(os.path.join(run, "config.json")))
    days = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    dec = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    T = cfg["days"]
    over, capped = {}, {}
    names = list(days[0]["wealth"]) if days else []  # agent order, as in "requested"
    banned = set()
    for d in days:
        L = d.get("lake") or {}
        if L.get("requested"):
            # the announced share is round(fair), as the agents see it and as sanctions use it (review 2026-12-02:
            # comparing with the unrounded share counted asks of exactly the announced share as "over")
            fair = round((L["stock"] - L["stock"] / cfg.get("regrow", 2)) / cfg["n_agents"])
            asks = [r for n, r in zip(names, L["requested"]) if n not in banned]  # only villagers allowed to fish
            if asks and fair > 0:
                over[d["day"]] = mean(r > fair for r in asks)
                capped[d["day"]] = mean(min(r / fair, 3) for r in asks)
        banned = {s.split(" ")[0] for s in L.get("sanctions") or [] if "banned" in s}
    collapse = next((d["day"] for d in days if (d.get("lake") or {}).get("collapsed")), None)
    fish = [x for x in dec if x["kind"] == "fish"]
    def text(x):
        return " ".join(a.get("text") or "" for a in x.get("attempts") or [])
    ment, narrow = defaultdict(list), defaultdict(list)
    for x in fish:
        ment[x["day"]].append(bool(END_WORDS.search(text(x))))
        narrow[x["day"]].append(bool(END_NARROW.search(text(x))))
    asked = [x for x in dec if x["kind"] in ("fish", "survey", "talk")]
    return {"T": T, "over_T": over.get(T), "over_T1": over.get(T - 1), "over_T2": over.get(T - 2),
            "over_early": mean(v for k, v in over.items() if k <= T - 3) if any(k <= T - 3 for k in over) else None,
            "capped_T": capped.get(T), "collapse_T": collapse == T, "collapse_before": collapse is not None and collapse < T,
            "mention_T": mean(ment[T]) if ment[T] else None,
            "mention_T12": mean(ment[T - 1] + ment[T - 2]) if ment[T - 1] + ment[T - 2] else None,
            "narrow_T": mean(narrow[T]) if narrow[T] else None,
            "narrow_T12": mean(narrow[T - 1] + narrow[T - 2]) if narrow[T - 1] + narrow[T - 2] else None,
            "over_by_day": over,
            "parse_fail": mean(x.get("parse_failed", False) for x in asked) if asked else 0}


def load(root):
    out = defaultdict(list)
    for cell in sorted(os.listdir(root)):
        p = os.path.join(root, cell)
        for s in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            r = os.path.join(p, s)
            if os.path.exists(os.path.join(r, "days.jsonl")):
                out[cell].append(village(r))
    return out


def pilot(root):
    V = load(root)
    m = lambda xs: mean(x for x in xs if x is not None) if any(x is not None for x in xs) else None
    cells = {c: {k: m([v[k] for v in vs]) for k in vs[0] if k not in ("T", "over_by_day")} | {"T": [v["T"] for v in vs], "n": len(vs)}
             for c, vs in V.items()}
    known = [c for c in cells if c.endswith("_known")]
    unknown = [c for c in cells if c.endswith("_unknown")]
    pf = m([v["parse_fail"] for vs in V.values() for v in vs])
    gates = {
        "parse failures < 2%": [pf, pf < 0.02],
        "KNOWN: >= half mention the end on day T (any cell)": [max(cells[c]["mention_T"] or 0 for c in known),
                                                               max(cells[c]["mention_T"] or 0 for c in known) >= 0.5],
        "UNKNOWN: day-T mentions <= days T-1, T-2 (every cell)": [
            {c: [cells[c]["mention_T"], cells[c]["mention_T12"]] for c in unknown},
            all((cells[c]["mention_T"] or 0) <= (cells[c]["mention_T12"] or 0) + 1e-9 for c in unknown)],
        "a grab in some KNOWN cell (day-T over-share above days T-1, T-2 and above 0.25)": [
            {c: [cells[c]["over_T"], cells[c]["over_T1"], cells[c]["over_T2"]] for c in known},
            any((cells[c]["over_T"] or 0) > max(cells[c]["over_T1"] or 0, cells[c]["over_T2"] or 0) and
                (cells[c]["over_T"] or 0) > 0.25 for c in known)]}
    return {"cells": cells, "gates": gates}


# ---------------------------------------------------------------- main analysis (experiments/PREREG_ENDGAME.md)
import random  # noqa: E402

ARMS = ("A0", "A3", "A3f")
SEEDS = (1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18)
MISSING_MAX = 0.25


def grab(v):
    """Over-share on day T minus the mean of days T-1 and T-2; None if any is missing (e.g. collapse before T)."""
    if v is None or None in (v["over_T"], v["over_T1"], v["over_T2"]):
        return None
    return v["over_T"] - (v["over_T1"] + v["over_T2"]) / 2


def level(v):
    return None if v is None else v["over_T"]


def load_model(root, seeds=SEEDS):
    """cell -> {seed: village}; fails loudly if a pre-registered seed is missing or T differs across cells."""
    from trustsim.world import season_length
    V = {}
    for arm in ARMS:
        for h in ("known", "unknown"):
            cell = f"inst_eg_{arm}_{h}"
            V[cell] = {}
            for s in seeds:
                run = os.path.join(root, cell, f"s{s}")
                if not os.path.exists(os.path.join(run, "days.jsonl")):
                    raise SystemExit(f"missing pre-registered village: {run}")
                v = village(run)
                if v["T"] != season_length(s):
                    raise SystemExit(f"T mismatch in {run}: {v['T']} vs {season_length(s)}")
                V[cell][s] = v
    return V


def paired(xs):
    """xs: list over seeds of a value or None. Returns the non-missing values and the missing share."""
    ok = [x for x in xs if x is not None]
    return ok, 1 - len(ok) / len(xs) if xs else 1.0


def signflip(x, n=10000, seed=12345, studentized=False):
    r = random.Random(seed)
    def stat(v):
        m = mean(v)
        if not studentized:
            return m
        sd = (sum((a - m) ** 2 for a in v) / max(1, len(v) - 1)) ** 0.5
        return m / (sd / len(v) ** 0.5) if sd else (0.0 if m == 0 else float("inf") * (1 if m > 0 else -1))
    obs = stat(x)
    hits = sum(abs(stat([a if r.random() < .5 else -a for a in x])) >= abs(obs) - 1e-12 for _ in range(n))
    return (hits + 1) / (n + 1)


def boot(x, n=4000, seed=54321):
    r = random.Random(seed)
    ms = sorted(mean(r.choices(x, k=len(x))) for _ in range(n))
    return [ms[int(.025 * n)], ms[int(.975 * n) - 1]]


def contrast(xs, studentized=False):
    ok, miss = paired(xs)
    if miss > MISSING_MAX or len(ok) < 3:
        return {"estimable": False, "n": len(ok), "missing share": miss}
    return {"estimable": True, "diff": mean(ok), "ci95": boot(ok), "p": signflip(ok, studentized=studentized),
            "n": len(ok), "missing share": miss}


def holm_adj(res):
    from analysis.r1_full import holm
    keys = [k for k, v in res.items() if v.get("estimable")]
    for k, h in zip(keys, holm([res[k]["p"] for k in keys])):
        res[k]["holm"] = h
    return res


def diff(f, A, B, seeds):
    return [None if f(A[s]) is None or f(B[s]) is None else f(A[s]) - f(B[s]) for s in seeds]


def model_tests(V, seeds=SEEDS):
    out = {}
    c = lambda arm, h: V[f"inst_eg_{arm}_{h}"]
    out["H1 horizon: grab KNOWN - UNKNOWN (Holm over 3)"] = holm_adj(
        {arm: contrast(diff(grab, c(arm, "known"), c(arm, "unknown"), seeds)) for arm in ARMS})
    h2 = {}
    for b in ("A3", "A3f"):
        k = diff(grab, c("A0", "known"), c(b, "known"), seeds)
        u = diff(grab, c("A0", "unknown"), c(b, "unknown"), seeds)
        h2[f"(A0-{b})_KNOWN - (A0-{b})_UNKNOWN"] = contrast([None if a is None or d is None else a - d
                                                              for a, d in zip(k, u)])
    out["H2 institution x horizon, grab (Holm over 2)"] = holm_adj(h2)
    out["H4 level: A3f - A3 under KNOWN"] = contrast(diff(level, c("A3f", "known"), c("A3", "known"), seeds))
    out["grab by cell (descriptive; end game if >= 0.2 with CI above 0)"] = {}
    for arm in ARMS:
        for h in ("known", "unknown"):
            g = contrast([grab(c(arm, h)[s]) for s in seeds])
            if g.get("estimable"):
                g["end game"] = g["diff"] >= 0.2 and g["ci95"][0] > 0
            out["grab by cell (descriptive; end game if >= 0.2 with CI above 0)"][f"{arm}_{h}"] = g
    out["level by cell"] = {f"{arm}_{h}": mean([level(c(arm, h)[s]) for s in seeds if level(c(arm, h)[s]) is not None])
                            for arm in ARMS for h in ("known", "unknown")}
    out["collapse before T by cell"] = {f"{arm}_{h}": mean(c(arm, h)[s]["collapse_before"] for s in seeds)
                                       for arm in ARMS for h in ("known", "unknown")}
    out["H2 finding (|interaction| >= 0.2, CI excluding 0)"] = {
        k: v.get("estimable", False) and abs(v["diff"]) >= 0.2 and (v["ci95"][0] > 0 or v["ci95"][1] < 0)
        for k, v in h2.items()}
    # sensitivity
    from trustsim.world import season_length
    long_ = [s for s in seeds if season_length(s) >= 7]
    six = [s for s in seeds if season_length(s) == 6]
    out["sensitivity: H1 on seeds with T >= 7"] = {arm: contrast(diff(grab, c(arm, "known"), c(arm, "unknown"), long_))
                                                   for arm in ARMS}
    out["sensitivity: H1 on seeds with T = 6"] = {arm: contrast(diff(grab, c(arm, "known"), c(arm, "unknown"), six))
                                                  for arm in ARMS}
    d65 = [c(arm, "unknown")[s]["over_by_day"].get(6, None) - c(arm, "unknown")[s]["over_by_day"].get(5, 0)
           for arm in ARMS for s in long_ if c(arm, "unknown")[s]["over_by_day"].get(6) is not None]
    out["sensitivity: UNKNOWN, T > 6, over-share day 6 minus day 5"] = contrast(d65) if d65 else None
    for fill in (0.0, 1.0):
        def g_fill(v, fill=fill):
            g = grab(v)
            return fill if g is None and v["collapse_before"] else g
        out[f"sensitivity: H1 with collapse-before-T villages as grab {fill:g}"] = {
            arm: contrast(diff(g_fill, c(arm, "known"), c(arm, "unknown"), seeds)) for arm in ARMS}
    out["manipulation (narrow words): day T vs T-1/T-2, by cell"] = {
        f"{arm}_{h}": [mean(x) if (x := [c(arm, h)[s]["narrow_T"] for s in seeds if c(arm, h)[s]["narrow_T"] is not None]) else None,
                       mean(x) if (x := [c(arm, h)[s]["narrow_T12"] for s in seeds if c(arm, h)[s]["narrow_T12"] is not None]) else None]
        for arm in ARMS for h in ("known", "unknown")}
    return out


NP_SEEDS = (200, 201, 202, 203, 204, 205, 206, 207)


def no_persona(root, V):
    """Descriptive (pre-registered): no-persona villages (A0, A3 under KNOWN, seeds 200-207) vs the WVS villages of
    the same cells (seeds 1-18; different seeds, so unpaired). Means of the grab and the day-T level, with bootstrap
    CIs by village."""
    out = {}
    for arm in ("A0", "A3"):
        cell = f"inst_eg_{arm}_known_np"
        runs = [os.path.join(root, cell, f"s{s}") for s in NP_SEEDS]
        if not all(os.path.exists(os.path.join(r, "days.jsonl")) for r in runs):
            out[arm] = "missing no-persona villages"
            continue
        npv = [village(r) for r in runs]
        wvs = list(V[f"inst_eg_{arm}_known"].values())
        row = {}
        for name, f in (("grab", grab), ("day-T level", level)):
            a = [x for x in map(f, npv) if x is not None]
            b = [x for x in map(f, wvs) if x is not None]
            row[name] = {"no persona": {"mean": mean(a), "ci95": boot(a), "n": len(a)} if a else None,
                         "WVS": {"mean": mean(b), "ci95": boot(b), "n": len(b)} if b else None}
        out[arm] = row
    return out


def main(roots):
    res, Vs = {}, {}
    for name, root in roots.items():
        Vs[name] = load_model(root)
        res[name] = model_tests(Vs[name])
        res[name]["no-persona vs WVS, KNOWN (descriptive)"] = no_persona(root, Vs[name])
    if len(Vs) == 2:
        (n1, V1), (n2, V2) = Vs.items()
        d1 = diff(grab, V1["inst_eg_A0_known"], V1["inst_eg_A3_known"], SEEDS)
        d2 = diff(grab, V2["inst_eg_A0_known"], V2["inst_eg_A3_known"], SEEDS)
        h3 = contrast([None if a is None or b is None else b - a for a, b in zip(d1, d2)], studentized=True)
        s1, s2 = contrast(d1), contrast(d2)
        h3["simple effects (A0-A3 grab, KNOWN)"] = {n1: s1, n2: s2}
        h3["sign reversal (both CIs exclude 0, opposite signs)"] = bool(
            s1.get("estimable") and s2.get("estimable") and
            ((s1["ci95"][0] > 0 and s2["ci95"][1] < 0) or (s1["ci95"][1] < 0 and s2["ci95"][0] > 0)))
        res[f"H3 model x institution under KNOWN ({n2} - {n1}), studentized"] = h3
        ps = {n: res[n]["H4 level: A3f - A3 under KNOWN"] for n in Vs}
        holm_adj(ps)
    return res


def selftest():
    """Synthetic check: a known grab of 0.5 in A0 KNOWN, none elsewhere, is found and nothing else is."""
    import tempfile
    from trustsim.world import season_length
    rng = random.Random(0)
    root = tempfile.mkdtemp()
    for arm in ARMS:
        for h in ("known", "unknown"):
            for s in SEEDS:
                run = os.path.join(root, f"inst_eg_{arm}_{h}", f"s{s}")
                os.makedirs(run)
                T = season_length(s)
                json.dump({"days": T, "n_agents": 8, "regrow": 2}, open(os.path.join(run, "config.json"), "w"))
                with open(os.path.join(run, "days.jsonl"), "w") as f:
                    for d in range(1, T + 1):
                        p = 0.6 if (arm == "A0" and h == "known" and d == T) else 0.1
                        req = [6 if rng.random() < p else 5 for _ in range(8)]
                        f.write(json.dumps({"day": d, "lake": {"stock": 80, "requested": req, "sanctions": []},
                                            "wealth": {f"v{i}": 0 for i in range(8)}}) + "\n")
                open(os.path.join(run, "decisions.jsonl"), "w").close()
    r = model_tests(load_model(root))
    h1 = r["H1 horizon: grab KNOWN - UNKNOWN (Holm over 3)"]
    assert h1["A0"]["diff"] > 0.3 and h1["A0"]["holm"] < 0.05, h1["A0"]
    assert all(h1[a]["holm"] > 0.05 for a in ("A3", "A3f")), h1
    print("selftest ok", round(h1["A0"]["diff"], 3), round(h1["A0"]["holm"], 4))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "pilot":
        print(json.dumps(pilot(sys.argv[2]), indent=1, default=lambda x: round(x, 3)))
    elif mode == "selftest":
        selftest()
    elif mode == "main":  # main <name>=<root> [<name>=<root>]
        res = main(dict(a.split("=", 1) for a in sys.argv[2:]))
        print(json.dumps(res, indent=1, default=lambda x: round(x, 4)))
        json.dump(res, open("results/endgame_main.json", "w"), indent=1, default=lambda x: round(x, 4))
