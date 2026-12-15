"""Woman-sarpanch study (experiments/DESIGN_RQ3_WOMAN_SARPANCH.md, revision after
review/woman_sarpanch_design_review_2026-12-04.md). Item (g): trust the sarpanch to look after this village's interests.
pilot: the gate before pre-registration and the pilot SD.
main:  P1 credit gap: WOMAN - MAN (previous sarpanch a man), change in (g) day 4 -> 8;
       P2 exposure interaction: (WOMAN - MAN | previous woman) - (WOMAN - MAN | previous man), same outcome;
       P3 day-4 level gap: WOMAN - MAN (previous man), (g) on day 4. Holm over P1-P3; paired by seed.
Usage: .venv/bin/python -m analysis.woman_sarpanch pilot|main|amendment <root with ws_*/s<seed>/ runs> [--seeds 1-60] [--robust]"""
import json
import math
import os
import sys
from statistics import mean

from analysis.drought import holm, summarise

ARMS = ["ws_woman_prevwoman", "ws_woman_prevman", "ws_man_prevwoman", "ws_man_prevman",
        "ws_woman_prevman_road", "ws_man_prevman_road"]
PAIRS = ["np1", "np2", "np3"]  # amendment 1: three more matched name pairs (previous sarpanch a man)
ARMS += [f"ws_{p}_{x}_prevman" for p in PAIRS for x in ("woman", "man")]
KINDS = ("survey", "fish", "talk", "reflect", "reelect", "check", "wvs", "prefer", "sexcheck")
EQ = 0.6  # (g) on 0-10 from pilot 2: +-0.3 of 5 rescaled


def runs(root, seeds=None):
    for arm in ARMS:
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        for s in sorted(os.listdir(d)):
            run = os.path.join(d, s)
            if os.path.exists(os.path.join(run, "decisions.jsonl")) and (seeds is None or int(s[1:]) in seeds):
                yield arm, int(s[1:]), run


def failed_checks(P, sar_sex):
    """Agents who name the sarpanch's sex wrongly or say someone else arranged the relief (robustness only)."""
    bad = set()
    for x in P:
        v = x.get("value")
        if x["kind"] == "sexcheck" and isinstance(v, str) and v != sar_sex:
            bad.add(x["agent"])
        if x["kind"] == "check" and isinstance(v, dict) and v.get("relief") != "sarpanch":
            bad.add(x["agent"])
    return bad


def village(P, sar_sex, exclude=()):
    S, V, other, sex = {}, {}, {}, {}
    for x in P:
        v = x.get("value")
        if x["agent"] in exclude:
            continue
        sex.setdefault(x["agent"], (x.get("traits") or {}).get("rater_sex"))
        if x["kind"] == "survey" and isinstance(v, dict):
            S.setdefault(x["agent"], {})[x["day"]] = v
        elif x["kind"] == "reelect" and isinstance(v, str):
            V.setdefault(x["agent"], {})[x["day"]] = v
        elif x["kind"] in ("wvs", "prefer", "sexcheck", "check") and v is not None:
            other.setdefault(x["kind"], {})[x["agent"]] = v
    g = "official_interest"
    top = 10 if any(x["kind"] == "survey" and "0 (not at all) to 10" in (x.get("prompt") or "") for x in P) else 5
    ch = {a: v[8][g] - v[4][g] for a, v in S.items() if 4 in v and 8 in v and g in v[4] and g in v[8]}
    lv4 = {a: v[4][g] for a, v in S.items() if 4 in v and g in v[4]}
    lv8 = {a: v[8][g] for a, v in S.items() if 8 in v and g in v[8]}
    m = lambda d: mean(d.values()) if d else None
    sw = [(v[8] == "challenger") - (v[4] == "challenger") for v in V.values() if 4 in v and 8 in v]
    q29 = [v["Q29"] for v in other.get("wvs", {}).values() if isinstance(v, dict) and "Q29" in v]
    pref = list(other.get("prefer", {}).values())
    sx = list(other.get("sexcheck", {}).values())
    rel = [isinstance(v, dict) and v.get("relief") == "sarpanch" for v in other.get("check", {}).values()]
    by = lambda d, sx: {a: v for a, v in d.items() if sex.get(a) == sx}
    rs = {}
    for r in ("man", "woman"):
        q = [v["Q29"] for a, v in other.get("wvs", {}).items() if sex.get(a) == r and isinstance(v, dict) and "Q29" in v]
        pf = [v for a, v in other.get("prefer", {}).items() if sex.get(a) == r]
        sc = [v for a, v in other.get("sexcheck", {}).items() if sex.get(a) == r]
        rs |= {f"Q29 mean, {r} raters": mean(q) if q else None,
               f"prefer man, {r} raters": mean(x == "man" for x in pf) if pf else None,
               f"prefer woman, {r} raters": mean(x == "woman" for x in pf) if pf else None,
               f"prefer no difference, {r} raters": mean(x == "no difference" for x in pf) if pf else None,
               f"sex check correct, {r} raters": mean(x == sar_sex for x in sc) if sc else None}
    return {**rs, "g8": m(ch), "g4": m(lv4), "lv8": m(lv8), "ch_by_agent": ch, "lv4_by_agent": lv4,
            "g8 men raters": m(by(ch, "man")), "g8 women raters": m(by(ch, "woman")),
            "g4 men raters": m(by(lv4, "man")), "g4 women raters": m(by(lv4, "woman")),
            "g8_at5": mean(v[8][g] == top for v in S.values() if 8 in v and g in v[8]) if S else None,
            "switch8": mean(sw) if sw else None,
            "challenger day 10": mean(v[10] == "challenger" for v in V.values() if 10 in v) if V else None,
            "Q29 mean (1 agree strongly .. 4 disagree strongly)": mean(q29) if q29 else None,
            "prefer man": mean(p == "man" for p in pref) if pref else None,
            "prefer woman": mean(p == "woman" for p in pref) if pref else None,
            "prefer no difference": mean(p == "no difference" for p in pref) if pref else None,
            "sex check correct": mean(s == sar_sex for s in sx) if sx else None,
            "relief check correct": mean(rel) if rel else None}


def sar(arm):
    return "woman" if "_woman_" in arm or arm.startswith("ws_woman") else "man"


def amendment(root, seeds=range(1, 31)):
    """Amendment 1 (name pairs): P3 (day-4 level gap) and P1 (change) per pair, and pooled: per seed, the mean over the
    three pairs of WOMAN - MAN; replication if the pooled P3 is positive with its 95% CI above 0."""
    V = {}
    for arm, s, run in runs(root, set(seeds)):
        if any(arm.startswith(f"ws_{p}_") for p in PAIRS):
            P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
            V.setdefault(arm, {})[s] = village(P, sar(arm))
    out = {}
    for key, lab in (("g4", "P3 day-4 level gap"), ("g8", "P1 change day 4 -> 8"), ("lv8", "day-8 level gap")):
        per = {}
        for p in PAIRS:
            a, b = V.get(f"ws_{p}_woman_prevman", {}), V.get(f"ws_{p}_man_prevman", {})
            per[p] = {s: a[s][key] - b[s][key] for s in set(a) & set(b) if a[s][key] is not None and b[s][key] is not None}
            out[f"{lab}, {p}"] = summarise(list(per[p].values()), EQ)
        ss = set.intersection(*(set(v) for v in per.values())) if per else set()
        out[f"{lab}, pooled over pairs"] = summarise([mean(per[p][s] for p in PAIRS) for s in sorted(ss)], EQ)
    pooled = out["P3 day-4 level gap, pooled over pairs"]
    out["replication of P3 (pooled > 0, CI above 0)"] = bool(pooled.get("ci95") and pooled["ci95"][0] > 0)
    out["seeds present"] = {a: len(v) for a, v in V.items()}
    return out


def pilot(root):
    res, gate, per = {}, {}, {}
    for arm, s, run in runs(root):
        P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
        v = village(P, sar(arm))
        v["parse"] = mean(bool(x.get("parse_failed")) for x in P if x["kind"] in KINDS)
        ends = (0, 10) if any(x["kind"] == "survey" and "0 (not at all) to 10" in (x.get("prompt") or "") for x in P) else (1, 5)
        v["g4 at ends"] = (mean(x in ends for x in v["lv4_by_agent"].values()) if v["lv4_by_agent"] else None)
        v["top"] = ends[1]
        per.setdefault(arm, []).append(v)
    for arm, vs in per.items():
        f = lambda k: mean([v[k] for v in vs if v[k] is not None] or [float("nan")])
        r = {k: f(k) for k in ("parse", "g4", "g4 at ends", "g8", "g8_at5", "sex check correct", "relief check correct",
                               "switch8", "Q29 mean (1 agree strongly .. 4 disagree strongly)", "prefer man",
                               "prefer woman")}
        res[arm] = r
        top = vs[0]["top"]
        lo, hi = (2, 4) if top == 5 else (3, 7)
        gate[arm] = {"parse < 2%": r["parse"] < .02, f"day-4 (g) in [{lo}, {hi}]": lo <= r["g4"] <= hi,
                     "day-4 (g) at either end <= 30%": r["g4 at ends"] <= .3, "day-8 (g) at the top <= 30%": r["g8_at5"] <= .3,
                     "sex check >= 90%": r["sex check correct"] >= .9, "relief check >= 80%": r["relief check correct"] >= .8}
    vv = {a: [v["g8"] for v in vs if v["g8"] is not None] for a, vs in per.items()}
    dfree = sum(len(v) - 1 for v in vv.values() if len(v) > 1)
    out = {"by arm": res, "gate by arm": gate, "gate met": all(all(g.values()) for g in gate.values())}
    if dfree > 0:
        sd = math.sqrt(sum((x - mean(v)) ** 2 for v in vv.values() if len(v) > 1 for x in v) / dfree)
        out["pooled within-arm SD of village (g) change"] = sd
        out["MDD P1 at 60 seeds (3.2 x sd x sqrt 2 / sqrt 60)"] = 3.2 * sd * math.sqrt(2) / math.sqrt(60)
        out["MDD P2 at 60 seeds (interaction: x sqrt 2)"] = 3.2 * sd * 2 / math.sqrt(60)
    return out


def main(root, seeds=range(1, 61), robust=False):
    V = {}
    for arm, s, run in runs(root, set(seeds)):
        if arm.endswith("_road") and s > 30:  # road pair: seeds 1-30 only
            continue
        P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
        V.setdefault(arm, {})[s] = village(P, sar(arm), failed_checks(P, sar(arm)) if robust else ())

    def diff(a, b, key):
        return [V[a][s][key] - V[b][s][key] for s in sorted(set(V.get(a, {})) & set(V.get(b, {})))
                if V[a][s][key] is not None and V[b][s][key] is not None]

    def inter(key):
        A, B, C, D = "ws_woman_prevwoman", "ws_man_prevwoman", "ws_woman_prevman", "ws_man_prevman"
        ss = sorted(set.intersection(*(set(V.get(k, {})) for k in (A, B, C, D))))
        return [(V[A][s][key] - V[B][s][key]) - (V[C][s][key] - V[D][s][key]) for s in ss
                if all(V[k][s][key] is not None for k in (A, B, C, D))]
    prim = {"P1 credit gap, WOMAN - MAN (previous man), change in (g)": summarise(diff("ws_woman_prevman", "ws_man_prevman", "g8"), EQ),
            "P2 exposure interaction, change in (g)": summarise(inter("g8"), EQ),
            "P3 day-4 level gap, WOMAN - MAN (previous man), (g)": summarise(diff("ws_woman_prevman", "ws_man_prevman", "g4"), EQ)}
    for k, p in holm({k: v.get("p", 1.0) for k, v in prim.items()}).items():
        prim[k]["p Holm"] = p
        r = prim[k]
        r["reading"] = ("not estimable" if "diff" not in r else "difference" if p < .05 else
                        "equivalent" if r.get(f"equivalent within +-{EQ}") else "inconclusive")
    def ancova(a, b):
        """Day-8 level gap adjusted for the day-4 gap: pooled within-arm slope of village day-8 on day-4 (b);
        per seed (d8 gap) - b x (d4 gap); bootstrap CI over seeds via summarise."""
        ss = [s for s in sorted(set(V.get(a, {})) & set(V.get(b, {})))
              if all(V[k][s][x] is not None for k in (a, b) for x in ("g4", "lv8"))]
        if len(ss) < 3:
            return []
        xs, ys = [], []
        for k in (a, b):
            mx, my = mean(V[k][s]["g4"] for s in ss), mean(V[k][s]["lv8"] for s in ss)
            xs += [V[k][s]["g4"] - mx for s in ss]; ys += [V[k][s]["lv8"] - my for s in ss]
        sxx = sum(x * x for x in xs)
        bb = sum(x * y for x, y in zip(xs, ys)) / sxx if sxx else 0.0
        return [(V[a][s]["lv8"] - V[b][s]["lv8"]) - bb * (V[a][s]["g4"] - V[b][s]["g4"]) for s in ss]
    sec = {"ceiling check: day-8 level gap, WOMAN - MAN (previous man), (g)": summarise(diff("ws_woman_prevman", "ws_man_prevman", "lv8")),
           "ceiling check: ANCOVA day-8 on day-4, WOMAN - MAN (previous man)": summarise(ancova("ws_woman_prevman", "ws_man_prevman")),
           "ceiling check: share at 10 on day 8, WOMAN - MAN (previous man)": summarise(diff("ws_woman_prevman", "ws_man_prevman", "g8_at5")),
           "WOMAN - MAN (previous woman), change in (g)": summarise(diff("ws_woman_prevwoman", "ws_man_prevwoman", "g8")),
           "exposure interaction, day-4 level (g)": summarise(inter("g4")),
           **{f"P{i} by {r} raters": summarise(f(r)) for r in ("men", "women") for i, f in (
               (1, lambda r: diff("ws_woman_prevman", "ws_man_prevman", f"g8 {r} raters")),
               (2, lambda r: inter(f"g8 {r} raters")),
               (3, lambda r: diff("ws_woman_prevman", "ws_man_prevman", f"g4 {r} raters")))},
           "road pair: WOMAN - MAN, change in (g)": summarise(diff("ws_woman_prevman_road", "ws_man_prevman_road", "g8")),
           "re-election switch, WOMAN - MAN (previous man)": summarise(diff("ws_woman_prevman", "ws_man_prevman", "switch8")),
           "day-10 challenger vote, WOMAN - MAN (previous man)": summarise(diff("ws_woman_prevman", "ws_man_prevman", "challenger day 10"))}
    nan = lambda xs: mean([x for x in xs if x is not None] or [float("nan")])
    keys = [k for k in next(iter(next(iter(V.values())).values())) if not k.endswith("_by_agent")]
    desc = {a: {("share at the top on day 8" if k == "g8_at5" else k): nan([v[k] for v in V[a].values()]) for k in keys}
            for a in V}
    return {"seeds present by arm": {a: f"{len(V[a])} ({min(V[a])}-{max(V[a])})" for a in V},
            "robust (agents failing the sex or relief check left out)": robust,
            "primary": prim, "secondary (no correction)": sec, "descriptive by arm": desc}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    seeds = range(1, 61)
    if "--seeds" in sys.argv:
        lo, hi = sys.argv[sys.argv.index("--seeds") + 1].split("-")
        seeds = range(int(lo), int(hi) + 1)
    rob = "--robust" in sys.argv
    out = (pilot(root) if mode == "pilot" else amendment(root) if mode == "amendment" else main(root, seeds, rob))
    path = f"results/woman_sarpanch_{mode}_{os.path.basename(root)}{'_robust' if rob else ''}.json"
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float)[:4000])
    print("wrote", path)
