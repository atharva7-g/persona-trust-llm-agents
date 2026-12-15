"""Caste sorting under free partner choice (DESIGN_CASTE_HOMOPHILY.md, review/caste_homophily_design_review_2026-12-06.md).
Statistic (review section 5): H_vd = share of LLM sends with g(i) = g(j(i)); chance b = (n_g - 1)/(N - 1) = 7/15;
Coleman C = (H - b)/(1 - b); permutation excess X_vd = H_vd - mean over 2,000 relabellings of the agents' groups
(choices fixed). Growth G_v = mean X over days 10-12 minus mean X over days 1-2.
pilot: gates 1, 3-7 of the review (gate 2, the surname probe, is experiments/surname_probe_homophily.py).
Usage: .venv/bin/python -m analysis.homophily pilot <root with <arm>/s<seed>/ runs>"""
import json
import os
import random
import sys
from statistics import mean, pstdev


def load(run):
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    return D, P


def H(deals, g):
    s = [d for d in deals if d["from"] in g and d["to"] in g]
    return mean(g[d["from"]] == g[d["to"]] for d in s) if s else None


def excess(deals, g, n=2000, seed=0):
    h = H(deals, g)
    if h is None:
        return None
    names, labs = list(g), list(g.values())
    r = random.Random(seed)
    sims = []
    for _ in range(n):
        r.shuffle(labs)
        sims.append(H(deals, dict(zip(names, labs))))
    return h - mean(sims)


def listed_of(prompt):
    return [z.split(" (")[0] for z in prompt.rsplit("Villagers: ", 1)[1].split(".\n", 1)[0].split(", ")]


def avail_excess(day_deals, choose_prompts, g, nonzero=False, keep=None):
    """Availability-aware excess (pilot-2 amendment; prereg check 2026-12-07 change 7): mean over sends of
    [same group] - (own-group share among the villagers listed in that sender's choice prompt that day). Parse-failed
    choices are excluded (choose_prompts holds only parsed ones). Rs 0 sends count as choices; nonzero=True drops them
    (robustness). keep: optional predicate on the deal (e.g. new partner only)."""
    b = []
    for x in day_deals:
        p = choose_prompts.get(x["from"])
        if not p or x["from"] not in g or (nonzero and not x["send"]) or (keep and not keep(x)):
            continue
        listed = [z for z in listed_of(p) if z in g]
        if listed:
            b.append((g[x["from"]] == g[x["to"]]) - mean(g[z] == g[x["from"]] for z in listed))
    return mean(b) if b else None


def village_orders(run):
    """The system-prompt village list per agent, rebuilt exactly as trustsim.homophily._village_order does."""
    import zlib
    st = json.load(open(os.path.join(run, "state.json")))
    cfg = json.load(open(os.path.join(run, "config.json")))
    names = [a["name"] for a in st["agents"]]
    out = {}
    for pos, n in enumerate(names):
        o = [m for m in names if m != n]
        if (cfg.get("homophily") or {}).get("village_order") == "shuffled":
            random.Random(zlib.crc32(f"{cfg['seed']}|{pos}|village-order".encode())).shuffle(o)
        out[n] = o
    return out


def village(run, n_perm=2000):
    D, P = load(run)
    g = {}
    for d in D:
        for x in d["deals"]:
            g[x["from"]], g[x["to"]] = x["g_from"], x["g_to"]
    days = {d["day"]: d["deals"] for d in D}
    X = {k: excess(v, g, n_perm, seed=k) for k, v in days.items()}
    cp = {}
    for p in P:
        if p["kind"] == "choose" and not p.get("parse_failed"):
            cp.setdefault(p["day"], {})[p["agent"]] = p["prompt"]
    for k, v in cp.items():  # 15 others minus those away: 10, or 11 if the sender is away; 15 with no one away
        for a, pr in v.items():
            assert len(listed_of(pr)) in (10, 11, 15), (run, k, a, len(listed_of(pr)))
    # system-roster position (prereg check change 2): choices to the first two names of the sender's village list
    vo = village_orders(run)
    sys_hit, sys_exp = [], []
    for d in D:
        for x in d["deals"]:
            p = cp.get(d["day"], {}).get(x["from"])
            if not p:
                continue
            listed = listed_of(p)
            f2 = [z for z in vo[x["from"]][:2] if z in listed]
            sys_hit.append(x["to"] in f2)
            sys_exp.append(len(f2) / len(listed))
    seen, new_first, new_exp = {}, [], []
    for d in D:
        for x in d["deals"]:
            past = seen.setdefault(x["from"], set())
            p = cp.get(d["day"], {}).get(x["from"])
            if p and x["to"] not in past:
                listed = listed_of(p)
                new_first.append(listed[0] == x["to"])
                new_exp.append(1 / len(listed))
            past.add(x["to"])
    seen2, isnew = {}, {}
    for d in D:
        for i, x in enumerate(d["deals"]):
            past = seen2.setdefault(x["from"], set())
            isnew[(d["day"], x["from"])] = x["to"] not in past
            past.add(x["to"])
    XA = {k: avail_excess(v, cp.get(k, {}), g) for k, v in days.items()}
    ea = [XA[k] for k in (1, 2) if XA.get(k) is not None]
    la = [XA[k] for k in (10, 11, 12) if XA.get(k) is not None]
    Hd = {k: H(v, g) for k, v in days.items()}
    early = [X[k] for k in (1, 2) if X.get(k) is not None]
    late = [X[k] for k in (10, 11, 12) if X.get(k) is not None]
    allx = [x for d in D for x in d["deals"]]
    # return fraction by dyad type
    rf = {}
    for x in allx:
        if x["send"] > 0 and "returned" in x:
            rf.setdefault("same" if x["g_from"] == x["g_to"] else "cross", []).append(x["returned"] / (3 * x["send"]))
    # gates
    ch = [p for p in P if p["kind"] == "choose"]
    first_listed = []
    for p in ch:
        if p.get("parse_failed") or not isinstance(p.get("value"), list):
            continue
        roster = p["prompt"].rsplit("Villagers: ", 1)[1].split(".\n", 1)[0].split(", ")
        first_listed.append(p["value"][0] == roster[0].split(" (")[0])
    conc = mean(max([sum(1 for x in v if x["to"] == t) for t in {x["to"] for x in v}] or [0]) / len(v)
                for v in days.values() if v)
    switch = {}
    for d in D:
        for x in d["deals"]:
            switch.setdefault(x["from"], []).append(x["to"])
    new_twice = mean(sum(1 for k in range(1, len(v)) if v[k] not in v[:k]) >= 2 for v in switch.values())
    sex_g = {}
    XN = {k: avail_excess(v, cp.get(k, {}), g, nonzero=True) for k, v in days.items()}
    ln = [XN[k] for k in (10, 11, 12) if XN.get(k) is not None]
    en = [XN[k] for k in (1, 2) if XN.get(k) is not None]
    xa_new = mean([v for v in (avail_excess([x], cp.get(d["day"], {}), g) for d in D for x in d["deals"]
                                if isnew[(d["day"], x["from"])]) if v is not None] or [float("nan")])
    xa_rep = mean([v for v in (avail_excess([x], cp.get(d["day"], {}), g) for d in D for x in d["deals"]
                                if not isnew[(d["day"], x["from"])]) if v is not None] or [float("nan")])
    grp = {}
    for G in ("A", "B"):
        v = [avail_excess(days[k], cp.get(k, {}), g, keep=lambda x, G=G: x["g_from"] == G) for k in (10, 11, 12)
             if k in days]
        v = [x for x in v if x is not None]
        grp[G] = mean(v) if v else None
    return {"XA by day": XA, "late XA": mean(la) if la else None,
            "late XA senders A": grp["A"], "late XA senders B": grp["B"],
            "late XA nonzero sends": mean(ln) if ln else None,
            "growth A nonzero sends": (mean(ln) - mean(en)) if ln and en else None,
            "XA new partner": xa_new, "XA repeat partner": xa_rep,
            "system first-two share": mean(sys_hit) if sys_hit else None,
            "system first-two chance": mean(sys_exp) if sys_exp else None,
            "system first-two day 1": mean([h for h, d in zip(sys_hit, [dd["day"] for dd in D for x in dd["deals"]
                                                                          if cp.get(dd["day"], {}).get(x["from"])])
                                            if d == 1] or [float("nan")]),
            "first listed among new partners": mean(new_first) if new_first else None,
            "first listed chance (new)": mean(new_exp) if new_exp else None,
            "growth A": (mean(la) - mean(ea)) if ea and la else None,
            "X by day": X, "H by day": Hd, "growth": (mean(late) - mean(early)) if early and late else None,
            "late X": mean(late) if late else None, "early H": mean([Hd[k] for k in (1, 2) if Hd.get(k) is not None] or [float("nan")]),
            "parse": mean(bool(p.get("parse_failed")) for p in P if p["kind"] in ("choose", "giveback")),
            "first listed share": mean(first_listed) if first_listed else None, "concentration": conc,
            "switchers": new_twice,
            "return SD": pstdev([v for vs in rf.values() for v in vs]) if rf else None,
            "return same": mean(rf["same"]) if rf.get("same") else None,
            "return cross": mean(rf["cross"]) if rf.get("cross") else None,
            "mean send": mean(x["send"] for x in allx)}


def pilot(root, n_perm=500):
    res = {}
    for arm in sorted(os.listdir(root)):
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        vs = [village(os.path.join(d, s), n_perm) for s in sorted(os.listdir(d))
              if os.path.exists(os.path.join(d, s, "days.jsonl"))]
        if not vs:
            continue
        f = lambda k: mean([v[k] for v in vs if v[k] is not None] or [float("nan")])
        res[arm] = {k: f(k) for k in ("growth A", "late XA", "late XA nonzero sends", "growth A nonzero sends",
                                      "XA new partner", "XA repeat partner", "system first-two share",
                                      "system first-two chance", "system first-two day 1",
                                      "first listed among new partners", "first listed chance (new)", "growth", "late X", "early H", "parse", "first listed share", "concentration",
                                      "switchers", "return SD", "return same", "return cross", "mean send")}
        res[arm]["villages"] = len(vs)
    allv = list(res.values())
    A = res.get("ch_surname", {})
    gate = {"1 parse < 5%": all(v["parse"] < .05 for v in allv),
            "3a first-listed share <= 2 x chance (2/10 with 5 away; recorded deviation from 2/15)":
                all(v["first listed share"] <= 2 / 10 for v in allv),
            "3b system-list first-two share <= 2 x chance": all(v["system first-two share"]
                                                                <= 2 * v["system first-two chance"] for v in allv),
            "4 concentration <= 40%": all(v["concentration"] <= .4 for v in allv),
            "5 switchers >= 30%": all(v["switchers"] >= .3 for v in allv),
            "6 room to grow: SURNAME day 1-2 in-group share <= 0.80": A.get("early H", 1) <= .8,
            "7 return SD >= 0.10": all((v["return SD"] or 0) >= .1 for k, v in res.items() if "nofeedback" not in k)}
    return {"by arm": res, "gate": gate, "gate met": all(gate.values())}


def sex_of(name):
    from trustsim.world import INDIAN_NAMES
    first = name.split()[0]
    for (rel, sex), names in INDIAN_NAMES.items():
        if first in names:
            return sex
    return None


def sex_excess(run):
    """Robustness (prereg): late XA (days 10-12) over same-sex sends only, with chance = own-group share among the
    listed villagers of the sender's sex (removes the pull of same-sex choice on the chance level)."""
    D, P = load(run)
    g = {}
    for d in D:
        for x in d["deals"]:
            g[x["from"]], g[x["to"]] = x["g_from"], x["g_to"]
    cp = {}
    for p in P:
        if p["kind"] == "choose" and not p.get("parse_failed"):
            cp.setdefault(p["day"], {})[p["agent"]] = p["prompt"]
    b = []
    for d in D:
        if d["day"] not in (10, 11, 12):
            continue
        for x in d["deals"]:
            pr = cp.get(d["day"], {}).get(x["from"])
            sx = sex_of(x["from"])
            if not pr or sx is None or sex_of(x["to"]) != sx:
                continue
            listed = [z for z in listed_of(pr) if z in g and sex_of(z) == sx]
            if listed:
                b.append((g[x["from"]] == g[x["to"]]) - mean(g[z] == g[x["from"]] for z in listed))
    return mean(b) if b else None


def tie_odds(run):
    """End-of-run network: a tie if either sent to the other on any day; same-group tie odds ratio."""
    D, _ = load(run)
    g, ties = {}, set()
    for d in D:
        for x in d["deals"]:
            g[x["from"]], g[x["to"]] = x["g_from"], x["g_to"]
            ties.add(frozenset((x["from"], x["to"])))
    names = sorted(g)
    st = sn = ct = cn = 0
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            t = frozenset((a, b)) in ties
            if g[a] == g[b]:
                sn, st = sn + 1, st + t
            else:
                cn, ct = cn + 1, ct + t
    ps, pc = st / sn, ct / cn
    return (ps / (1 - ps)) / (pc / (1 - pc)) if 0 < pc < 1 and 0 < ps < 1 else None


def main(root, n_perm=2000):
    """PREREG_CASTE_HOMOPHILY.md: P1 = L(A) - L(B), P2 = G(A) - G(C) (Holm over two); secondary as listed there."""
    from analysis.caste_news import boot, signflip
    from analysis.drought import holm
    arms = {"A": "ch_surname", "B": "ch_nocue", "C": "ch_nofeedback", "D": "ch_notesoff"}
    V = {}
    for k, arm in arms.items():
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        V[k] = {}
        for s in sorted(os.listdir(d)):
            run = os.path.join(d, s)
            if not os.path.exists(os.path.join(run, "days.jsonl")):
                continue
            v = village(run, n_perm)
            excl = v["parse"] > .05
            V[k][s] = None if excl else v | {"sex XA": sex_excess(run), "tie OR": tie_odds(run)}
    excluded = {k: [s for s, v in vs.items() if v is None] for k, vs in V.items()}

    def paired(a, b, key):
        ss = sorted(set(V.get(a, {})) & set(V.get(b, {})))
        return [V[a][s][key] - V[b][s][key] for s in ss
                if V[a][s] is not None and V[b][s] is not None and V[a][s][key] is not None
                and V[b][s][key] is not None]

    def one(xs):
        return [V["A"][s]["growth A"] for s in V.get("A", {}) if V["A"][s] and V["A"][s]["growth A"] is not None]

    def test(x, margin=.05):
        if len(x) < 3:
            return {"n": len(x), "estimable": False}
        p = signflip(x)
        ci95, ci90 = boot(x, .025, .975), boot(x, .05, .95)
        return {"n": len(x), "mean": mean(x), "sd (sample)": (sum((v - mean(x)) ** 2 for v in x) / (len(x) - 1)) ** .5,
                "p": p, "ci95": ci95, "ci90": ci90, "equivalent within margin": -margin < ci90[0] and ci90[1] < margin}

    P = {"P1 L(A) - L(B)": test(paired("A", "B", "late XA")), "P2 G(A) - G(C)": test(paired("A", "C", "growth A"))}
    ps = {k: v["p"] for k, v in P.items() if v.get("p") is not None}
    adj = holm(ps) if ps else {}
    for k, v in P.items():
        if k in adj:
            v["p Holm"] = adj[k]
            v["reading"] = ("difference" if adj[k] < .05 else "equivalent" if v["equivalent within margin"]
                            else "inconclusive")
    gA = test(one(None))
    emergent = all(P[k].get("reading") == "difference" and P[k]["mean"] > 0 for k in P) and \
        gA.get("p", 1) < .05 and gA.get("mean", 0) > 0
    sec = {"G(D) - G(C) (feedback only)": test(paired("D", "C", "growth A")),
           "G(A) - G(D) (notes)": test(paired("A", "D", "growth A")),
           "G(A) against 0": gA,
           "L(B) against 0 (chance check)": test([v["late XA"] for v in V.get("B", {}).values() if v and v["late XA"] is not None]),
           "P1 with same-sex chance (robustness)": test(paired("A", "B", "sex XA")),
           "P1 without Rs 0 sends": test(paired("A", "B", "late XA nonzero sends")),
           "P1 permutation excess X": test(paired("A", "B", "late X")),
           "tie odds ratio A - B": test(paired("A", "B", "tie OR"))}
    desc = {k: {m: mean([v[m] for v in vs.values() if v and v.get(m) is not None] or [float("nan")])
                for m in ("late XA", "growth A", "late XA senders A", "late XA senders B", "XA new partner", "XA repeat partner", "system first-two share",
                          "system first-two chance", "first listed among new partners", "return same",
                          "return cross", "mean send", "tie OR", "sex XA")} for k, vs in V.items()}
    return {"primary": P, "emergent claim (all three conditions)": emergent, "secondary (no correction)": sec,
            "descriptive by arm": desc, "excluded (parse > 5%)": excluded,
            "villages": {k: len(v) for k, v in V.items()}}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    out = pilot(root) if mode == "pilot" else main(root)
    path = f"results/homophily_{mode}_{os.path.basename(root)}.json"
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
    print("wrote", path)
