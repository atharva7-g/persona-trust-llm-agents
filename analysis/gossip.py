"""Gossip-seeding study (experiments/DESIGN_GOSSIP_SEEDING.md, revision after review/gossip_seeding_design_review_2026-12-06.md).
pilot: gates on a root with <arm>/s<seed>/ runs (arms random, gossip, elder, central, none) branched from one burn-in.
Gates (review section 2, as amended): parse < 5%; nominee distinctness (Amendment 2: each GOSSIP seed has >= 2x the village mean nomination count in >= 2 of 3 villages; the top-2 share is descriptive);
roster-position bias |rho| < 0.3; RANDOM informed share on day T in [0.2, 0.7]; forwarding: informed villagers mention the
news in 20-90% of the notes they send after hearing it; fidelity: >= 80% of news notes keep the item and the place or
deadline; no-news false-positive registrations <= 2%; memory check 100%; scam read <= 10%.
main (PREREG_GOSSIP_SEEDING.md): paired by seed; sign-flip test (exact if N <= 20, else 100,000 Monte Carlo flips, fixed
seed); percentile bootstrap over seeds (10,000, fixed seed) 95% and 90% CIs; Holm over H1 (GOSSIP - RANDOM) and H2
(ELDER - RANDOM); three-way reading with precedence; human-sign mapping; ceiling / floor flags with the AUC fallback and
the CENTRAL positive control; secondary registered-share test; nomination-vs-centrality Spearman (average ranks).
Gates and checks that cannot be computed are reported as "n/a", never as passed.
Usage: .venv/bin/python -m analysis.gossip pilot <root> [--T 10]
       .venv/bin/python -m analysis.gossip main <root> --T <T> [--model gemma4]"""
import itertools
import json
import math
import os
import random
import sys
from statistics import mean

from trustsim.diffusion import diffusion_centrality, mentions

ARMS = ["random", "gossip", "elder", "central", "none"]


def load(run):
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    st = json.load(open(os.path.join(run, "state.json")))
    return P, D, st


def spearman(x, y):
    def ranks(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    rx, ry = ranks(x), ranks(y)
    mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else 0.0


def village(run, T):
    P, D, st = load(run)
    cfg = json.load(open(os.path.join(run, "config.json")))
    df = cfg["diffusion"]
    kw, news_day = df["keywords"], df["news_day"]
    persons = [a for a in st["agents"] if not a.get("script")]
    n = len(persons)
    day = {d["day"]: d for d in D}
    heard_T = day.get(T, {}).get("diffusion", {}).get("heard")
    reg_T = day.get(T, {}).get("diffusion", {}).get("registered")
    seeds = set(day.get(news_day, {}).get("diffusion", {}).get("seeds", []))
    heard_day = {a["name"]: a.get("heard_day") for a in persons}
    # forwarding and fidelity, from the notes sent after the sender heard the news
    sent_after, news_notes = 0, []
    for d in D:
        for nt in d.get("notes") or []:
            hd = heard_day.get(nt["from"])
            if hd is not None and d["day"] >= hd and nt.get("note"):
                sent_after += 1
                if nt.get("news"):
                    news_notes.append(nt["note"])
    fidelity = (mean(("panchayat" in t.lower()) or ("day 12" in t.lower()) for t in news_notes) if news_notes else None)
    # memory check: every prompt of an informed villager after hearing holds the news
    mem = [mentions(x["prompt"], kw) for x in P if x["kind"] in ("office", "talk")
           and heard_day.get(x["agent"]) is not None and x["day"] > heard_day[x["agent"]]]
    # leak / false positives: villagers who never heard
    never = {k for k, v in heard_day.items() if v is None}
    false_reg = [mentions(x["value"], kw) for x in P if x["kind"] == "office" and x["agent"] in never
                 and isinstance(x.get("value"), str)]
    leak = sum(mentions(x["prompt"], kw) for x in P if x["agent"] in never)
    scam = [str((x.get("value") or {}).get("genuine", "")).lower().startswith("no") for x in P
            if x["kind"] == "endprobe" and heard_day.get(x["agent"]) is not None and isinstance(x.get("value"), dict)]
    gos = {}
    pos_x, pos_y = [], []
    for x in P:
        if x["kind"] == "nominate_gossip" and isinstance(x.get("value"), list):
            for name in x["value"]:
                gos[name] = gos.get(name, 0) + 1
            roster = x["prompt"].split("Villagers: ", 1)[1].split(".\n", 1)[0].split(", ") if "Villagers: " in x["prompt"] else []
            for i, name in enumerate(roster):
                pos_x.append(i)
                pos_y.append(1 if name in (x["value"] or []) else 0)
    tot = sum(gos.values())
    top2 = sum(sorted(gos.values(), reverse=True)[:2]) / tot if tot else None
    return {"n": n, "informed share T": heard_T / n if heard_T is not None else None,
            "registered share T": reg_T / n if reg_T is not None else None,
            "parse": mean(bool(x.get("parse_failed")) for x in P),
            "forwarding": len(news_notes) / sent_after if sent_after else None, "fidelity": fidelity,
            "memory check": mean(mem) if mem else None, "false registrations": mean(false_reg) if false_reg else 0.0,
            "leaks": leak, "scam read": mean(scam) if scam else None, "top2 nomination share": top2,
            "position rho": spearman(pos_x, pos_y) if pos_x else None, "seeds": sorted(seeds)}


def pilot(root, T):
    res = {}
    for arm in ARMS:
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        vs = [village(os.path.join(d, s), T) for s in sorted(os.listdir(d))
              if os.path.exists(os.path.join(d, s, "days.jsonl"))]
        f = lambda k: mean([v[k] for v in vs if v[k] is not None] or [float("nan")])
        res[arm] = {k: f(k) for k in ("informed share T", "registered share T", "parse", "forwarding", "fidelity",
                                     "memory check", "false registrations", "scam read", "top2 nomination share",
                                     "position rho")} | {"villages": len(vs), "leaks": sum(v["leaks"] for v in vs)}
    r, nn = res.get("random", {}), res.get("none", {})
    seeded = {k: v for k, v in res.items() if k != "none"}

    def ok(vals, test):
        """True / False over the non-missing values; "n/a" if none can be computed."""
        vals = [v for v in vals if v is not None and v == v]
        return "n/a" if not vals else all(test(v) for v in vals)
    gate = {"parse < 5%": ok([v["parse"] for v in res.values()], lambda x: x < .05),
            "|position rho| < 0.3": ok([r.get("position rho")], lambda x: abs(x) < .3),
            "RANDOM informed share on day T in [0.2, 0.7]": ok([r.get("informed share T")], lambda x: .2 <= x <= .7),
            "forwarding 20-90%": ok([v["forwarding"] for v in seeded.values()], lambda x: .2 <= x <= .9),
            "fidelity >= 80%": ok([v["fidelity"] for v in seeded.values()], lambda x: x >= .8),
            "no-news false registrations <= 2%": ok([nn.get("false registrations")], lambda x: x <= .02),
            "no leaks": ok([v["leaks"] for v in res.values()], lambda x: x == 0),
            "memory check 100%": ok([v["memory check"] for v in seeded.values()], lambda x: x >= .999),
            "scam read <= 10%": ok([v["scam read"] for v in seeded.values()], lambda x: x <= .1)}
    # Amendment 2 (PREREG_GOSSIP_SEEDING.md, after pilot 1, before pilot 2): nominee distinctness replaces the 25%
    # top-2 share gate; the top-2 share is reported descriptively.
    dist = nominee_distinct(root)
    gate["GOSSIP seeds each >= 2x the village mean nomination count, in >= 2 of 3 villages"] = (
        "n/a" if dist["villages"] == 0 else dist["villages passing"] >= min(2, dist["villages"]))
    res["nominee distinctness"] = dist
    return {"T": T, "by arm": res, "gate": gate, "gate met": all(v is True for v in gate.values()),
            "gates n/a": [k for k, v in gate.items() if v == "n/a"]}


def nominee_distinct(root):
    """Per pilot village: do the two GOSSIP seeds each have >= 2x the village mean gossip-nomination count?"""
    d = os.path.join(root, "gossip")
    out = {"villages": 0, "villages passing": 0, "per village": {}}
    if not os.path.isdir(d):
        return out
    for s in sorted(os.listdir(d)):
        run = os.path.join(d, s)
        if not os.path.exists(os.path.join(run, "days.jsonl")):
            continue
        V = village_main(run)
        m = mean(V["nom counts"].values()) if V["nom counts"] else 0
        cs = [V["nom counts"].get(x, 0) for x in V["seeds"]]
        passed = bool(cs) and m > 0 and all(c >= 2 * m for c in cs)
        out["per village"][s] = {"seed counts": cs, "village mean": m, "pass": passed, "tie-break": V["tie-break"]}
        out["villages"] += 1
        out["villages passing"] += passed
    return out


# ---------------- main analysis ----------------
def village_main(run):
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    st = json.load(open(os.path.join(run, "state.json")))
    cfg = json.load(open(os.path.join(run, "config.json")))
    df = cfg["diffusion"]
    persons = [a for a in st["agents"] if not a.get("script")]
    n = len(persons)
    day = {d["day"]: d.get("diffusion") or {} for d in D}
    inf = {k: (v.get("heard") / n if v.get("heard") is not None else None) for k, v in day.items()}
    reg = {k: (v.get("registered") / n if v.get("registered") is not None else None) for k, v in day.items()}
    seeds = day.get(df["news_day"], {}).get("seeds", [])
    noms = {a["name"]: 0 for a in persons}
    for a in persons:
        for x in a.get("nominated_gossip") or []:
            if x in noms:
                noms[x] += 1
    rule = df.get("seed_rule")
    tie = None
    if rule in ("gossip", "elder") and seeds:
        key = f"nominated_{rule}"
        c = {a["name"]: 0 for a in persons}
        for a in persons:
            for x in a.get(key) or []:
                if x in c:
                    c[x] += 1
        order = sorted(c.values(), reverse=True)
        S = len(seeds)
        tie = len(order) > S and order[S - 1] == order[S]
    ties = {a["name"]: a.get("ties", []) for a in persons}
    dc = diffusion_centrality(ties) if all(ties.values()) else {}
    last = max(day) if day else 0
    curve = [inf.get(k) for k in range(df["news_day"], df.get("end_probe_day", 12) + 1)]
    curve = [x for x in curve if x is not None]
    d50 = next((k for k in range(df["news_day"], last + 1) if (inf.get(k) or 0) >= .5), None)
    return {"days": last, "informed": inf, "registered": reg, "seeds": seeds, "nom counts": noms, "tie-break": tie,
            "centrality": dc, "auc": mean(curve) if curve else None, "day to 50%": d50,
            "leaks": leaks_in(run, persons, df["keywords"]),
            "days planned": cfg.get("days")}


def leaks_in(run, persons, kw):
    heard = {a["name"]: a.get("heard_day") for a in persons}
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    return sum(1 for x in P if heard.get(x["agent"], 0) is None and mentions(x["prompt"], kw))


def signflip(d, B=100_000, seed=12345):
    if not d:
        return None
    m = abs(mean(d))
    if len(d) <= 20:
        tot = cnt = 0
        for signs in itertools.product((1, -1), repeat=len(d)):
            tot += 1
            cnt += abs(mean(s * x for s, x in zip(signs, d))) >= m - 1e-12
        return cnt / tot
    r = random.Random(seed)
    cnt = sum(abs(mean(x if r.random() < .5 else -x for x in d)) >= m - 1e-12 for _ in range(B))
    return (cnt + 1) / (B + 1)


def boot(d, B=10_000, seed=777):
    r = random.Random(seed)
    ms = sorted(mean(r.choices(d, k=len(d))) for _ in range(B))
    q = lambda p: ms[min(B - 1, max(0, int(p * B)))]
    return {"ci95": [q(.025), q(.975)], "ci90": [q(.05), q(.95)]}


def holm(ps):
    order, adj, run = sorted(ps, key=ps.get), {}, 0
    for i, k in enumerate(order):
        run = max(run, min(1, (len(ps) - i) * ps[k]))
        adj[k] = run
    return adj


def reading(test, eq=.10):
    """PREREG_GOSSIP_SEEDING.md: difference = Holm p < 0.05 and 95% CI excludes 0; equivalent = not a difference and
    90% CI inside [-eq, eq]; else inconclusive. A difference inside the bound is "a difference smaller than the
    equivalence bound"."""
    lo, hi = test["ci95"]
    p = test.get("p holm", test["p"])
    inside = -eq < test["ci90"][0] and test["ci90"][1] < eq
    if p < .05 and (lo > 0 or hi < 0):
        return "difference smaller than the equivalence bound" if inside else "difference"
    return "equivalent" if inside else "inconclusive"


def human_sign(h, rd, diff):
    if h == "H1":
        return "in line with the human sign" if rd.startswith("difference") and diff > 0 else (
            "no difference detected" if rd in ("equivalent", "inconclusive") else "differs from the human pattern")
    return "in line with the human sign" if (rd == "equivalent" or (rd.startswith("difference") and diff < 0)) else (
        "no difference detected" if rd == "inconclusive" else "differs from the human pattern")


def paired(V, a, b, key):
    d = [V[s][a][key] - V[s][b][key] for s in sorted(V) if V[s][a][key] is not None and V[s][b][key] is not None]
    if not d:
        return None
    return {"n": len(d), "diff": mean(d), "p": signflip(d), **boot(d)}


def main(root, T, model=""):
    arms = [a for a in ARMS if os.path.isdir(os.path.join(root, a))]
    seeds = sorted({s for a in arms for s in os.listdir(os.path.join(root, a))}, key=lambda x: int(x[1:]))
    V, excluded = {}, {}
    for s in seeds:
        vs = {}
        for a in arms:
            run = os.path.join(root, a, s)
            if not os.path.exists(os.path.join(run, "days.jsonl")):
                excluded[s] = f"{a}: not run"
                break
            v = village_main(run)
            if v["days"] < (v["days planned"] or 0):
                excluded[s] = f"{a}: did not finish"
                break
            if v["leaks"]:
                excluded[s] = f"{a}: {v['leaks']} leak(s)"
                break
            v["informed T"] = v["informed"].get(T)
            v["registered 12"] = v["registered"].get(max(v["registered"]))
            vs[a] = v
        else:
            V[s] = vs
    res = {"model": model, "T": T, "N analysed": len(V), "excluded": excluded}
    mean_at = lambda a, k: mean([V[s][a][k] for s in V if V[s][a][k] is not None] or [float("nan")])
    res["informed share on day T by arm"] = {a: mean_at(a, "informed T") for a in arms}
    res["informed curve by arm"] = {a: {k: mean([V[s][a]["informed"].get(k) for s in V if V[s][a]["informed"].get(k) is not None] or [float("nan")])
                                        for k in range(1, 13)} for a in arms}
    rnd = res["informed share on day T by arm"].get("random", float("nan"))
    res["ceiling"], res["floor"] = rnd > .90, rnd < .10
    key = "auc" if (res["ceiling"] or res["floor"]) else "informed T"
    res["primary outcome used"] = "AUC days 7-12 (fallback)" if key == "auc" else f"informed share on day {T}"
    tests = {"H1 GOSSIP - RANDOM": paired(V, "gossip", "random", key),
             "H2 ELDER - RANDOM": paired(V, "elder", "random", key)}
    if all(tests.values()):
        adj = holm({k: t["p"] for k, t in tests.items()})
        for k, t in tests.items():
            t["p holm"] = adj[k]
            t["reading"] = reading(t)
            t["human sign"] = human_sign(k[:2], t["reading"], t["diff"])
    res["primary"] = tests
    c = paired(V, "central", "random", key) if "central" in arms else None
    if c:
        c["reading"] = reading(c)
        c["positive control met"] = c["reading"].startswith("difference") and c["diff"] > 0
    res["positive control CENTRAL - RANDOM"] = c
    res["descriptive GOSSIP - ELDER"] = paired(V, "gossip", "elder", key)
    res["secondary registered share day 12, GOSSIP - RANDOM (unadjusted)"] = paired(V, "gossip", "random", "registered 12")
    res["secondary registered share day 12, ELDER - RANDOM (unadjusted)"] = paired(V, "elder", "random", "registered 12")
    res["AUC by arm"] = {a: mean_at(a, "auc") for a in arms}
    res["day to 50% by arm (censored villages counted as 13)"] = {
        a: mean([(V[s][a]["day to 50%"] or 13) for s in V] or [float("nan")]) for a in arms}
    if "none" in arms:
        res["NONE false positives (informed, registered on the last day)"] = [mean_at("none", "informed T"),
                                                                               mean_at("none", "registered 12")]
    # nomination vs centrality (once per village; nominations are shared across arms)
    from scipy.stats import spearmanr
    rhos = []
    for s in V:
        v = V[s][arms[0]]
        if v["centrality"]:
            names = sorted(v["nom counts"])
            x, y = [v["nom counts"][k] for k in names], [v["centrality"][k] for k in names]
            if len(set(x)) > 1:
                rhos.append(float(spearmanr(x, y).correlation))
    res["nomination vs centrality"] = ({"mean rho": mean(rhos), "p": signflip(rhos), **boot(rhos), "villages": len(rhos)}
                                       if rhos else None)
    fw, rq = {}, {}
    for a in arms:
        if a == "none":
            continue
        f = [village(os.path.join(root, a, s), T)["forwarding"] for s in V]
        fw[a] = mean([x for x in f if x is not None] or [float("nan")])
        nn = [nt["note"] for s in V for d in (json.loads(l) for l in open(os.path.join(root, a, s, "days.jsonl")))
              for nt in d.get("notes") or [] if nt.get("news") and nt.get("note")]
        rq[a] = mean([("tell" in t.lower() or "ask" in t.lower()) for t in nn]) if nn else None
    res["forwarding by arm (descriptive)"] = fw
    res["share of news notes repeating the request (descriptive)"] = rq
    res["tie-break share"] = {a: mean([bool(V[s][a]["tie-break"]) for s in V] or [float("nan")]) for a in ("gossip", "elder") if a in arms}
    res["seed nomination counts"] = {a: {s: [V[s][a]["nom counts"].get(x, 0) for x in V[s][a]["seeds"]] for s in V}
                                     for a in ("gossip", "elder") if a in arms}
    return res


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    T = int(sys.argv[sys.argv.index("--T") + 1]) if "--T" in sys.argv else 10
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else ""
    out = pilot(root, T) if mode == "pilot" else main(root, T, model)
    path = f"results/gossip_{mode}_{os.path.basename(root)}.json"
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
    print("wrote", path)
