"""Caste and scheme news (experiments/DESIGN_CASTE_NEWS.md, revision after review/caste_news_design_review_2026-12-06.md).

Primary statistic (review section 5): for each seed i on day 7, c_i = cross-tola contacts, k_i = degree, r_i = recipients
chosen (<= 2), x_i = cross-tola recipients; selection excess E_i = x_i / r_i - c_i / k_i (defined when r_i >= 1).
E_v(arm) = mean over the arm's seeds with r_i >= 1. Primary D_v = E_v(SPLIT-SURNAME) - E_v(SPLIT-NOCUE), paired by seed;
two-sided sign-flip (exact if N <= 20, else 100,000 flips, RNG seed 0); percentile bootstrap 95% / 90% CIs; reading:
difference if p < 0.05; else equivalent if the 90% CI lies inside +-0.10; else inconclusive. Human-predicted sign:
negative. Ceiling / floor: if < 70% of seeds choose >= 1 recipient on day 7 (floor), or r_i >= k_i for > 30% of seeds
(ceiling), the primary reading is not applied (fallback: the secondary tie-level model, run separately).
Descriptive: informed share by tola and day for MAIN / SC / SPLIT, beside a wiring-only benchmark (the same network;
seeds tell 2 random contacts on day 7 and later send at their observed later-day rate; every informed non-seed tells 2
random contacts with the observed step-2 per person-day hazard, from the day after it heard).

Layout: <root>/surname/{main,sc,split}/s<seed>/ and <root>/nocue/split/s<seed>/ (experiments.diffusion_run output),
each with a _burnin folder.
Usage: .venv/bin/python -m analysis.caste_news pilot|main <root>"""
import itertools
import json
import math
import os
import random
import re
import sys
import zlib
from statistics import mean, pstdev

from trustsim.diffusion import mentions

CASTE_WORDS = ["caste", "scheduled", " sc ", "dalit", "basti", "brahmin", "jati", "harijan"]


def load(run):
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    st = json.load(open(os.path.join(run, "state.json")))
    net = json.load(open(os.path.join(run, "network.json")))
    cfg = json.load(open(os.path.join(run, "config.json")))
    return P, D, st, net, cfg


def recipients(P, name, day):
    for x in P:
        if x["kind"] == "talk" and x["agent"] == name and x["day"] == day:
            v = x.get("value") or {}
            to = v.get("to")
            return [] if not to else ([to] if isinstance(to, str) else list(to)), x
    return [], None


def village(run):
    P, D, st, net, cfg = load(run)
    df = cfg["diffusion"]
    nd = df["news_day"]
    tola = {a["name"]: a["traits"].get("tola") for a in st["agents"] if not a.get("script")}
    ties = net["ties"]
    day = {d["day"]: d for d in D}
    seeds = (day.get(nd, {}).get("diffusion") or {}).get("seeds", [])
    E, rows, pos_hits, pos_exp = [], [], 0, 0.0
    for s in seeds:
        k = len(ties[s])
        c = sum(1 for y in ties[s] if tola[y] != tola[s])
        to, rec = recipients(P, s, nd)
        if not (rec and mentions(((rec.get("value") or {}).get("note") or ""), df["keywords"])):
            to = []  # prereg check change 9: only news-carrying notes count
        r = len(to)
        x = sum(1 for y in to if tola.get(y) != tola[s])
        e = (x / r - c / k) if r else None
        rows.append({"seed": s, "tola": tola[s], "k": k, "c": c, "r": r, "x": x, "E": e,
                     "news in note": bool(rec and mentions(((rec.get("value") or {}).get("note") or ""), df["keywords"]))})
        if e is not None:
            E.append(e)
        if rec and r:
            listed = rec["prompt"].rsplit("people you are close to (", 1)[-1].split("); each", 1)[0]
            order = [re.sub(r" \(.*", "", z).strip() for z in listed.split(", ")]
            first2 = set(order[:2])
            pos_hits += sum(1 for y in to if y in first2)
            pos_exp += r * min(2, len(order)) / max(len(order), 1)
    heard = {a["name"]: a.get("heard_day") for a in st["agents"] if not a.get("script")}
    groups = sorted(set(tola.values()))
    reach = {g: {d: mean((heard[n] is not None and heard[n] <= d) for n in tola if tola[n] == g)
                 for d in range(nd, cfg["days"] + 1)} for g in groups}
    # step-2 forwarding (prereg check change 7): per person-day hazard for informed non-seeds (informed before the day),
    # split by same-tola and cross-tola ties with per-tie denominators; seeds' later-day rate kept for the benchmark
    last = cfg["days"]
    haz = {"person-days": 0, "sending days": 0, "same ties": 0, "same sent": 0, "cross ties": 0, "cross sent": 0}
    seed_days = seed_send = 0
    for n in tola:
        if heard[n] is None:
            continue
        for d in range(heard[n] + 1, last + 1):
            to, rec = recipients(P, n, d)
            news = bool(rec and to and mentions(((rec.get("value") or {}).get("note") or ""), df["keywords"]))
            if n in seeds:
                seed_days += 1
                seed_send += news
                continue
            same_t = [y for y in ties[n] if tola.get(y) == tola[n]]
            cross_t = [y for y in ties[n] if tola.get(y) != tola[n]]
            haz["person-days"] += 1
            haz["sending days"] += news
            haz["same ties"] += len(same_t)
            haz["cross ties"] += len(cross_t)
            if news:
                haz["same sent"] += sum(1 for y in to if y in same_t)
                haz["cross sent"] += sum(1 for y in to if y in cross_t)
    # ever-forward share among non-seeds informed by day 10 (alternative in change 7; not censored by the run's end)
    nonseed = [n for n in tola if heard[n] is not None and n not in seeds and heard[n] <= 10]
    fwd = []
    for n in nonseed:
        sent = [x for x in P if x["kind"] == "talk" and x["agent"] == n and x["day"] > heard[n]]
        fwd.append(any(mentions(((x.get("value") or {}).get("note") or ""), df["keywords"]) for x in sent))
    # pooled position (change 5): every talk choice with >= 1 recipient, all days. Contact list: first two listed.
    # Village list: the contact that comes earliest in the sender's system-prompt village list (rebuilt as the engine
    # builds it: agent order, shuffled per agent when diffusion.village_order is "shuffled").
    pool_hits = pool_n = vl_hits = 0
    pool_exp = vl_exp = 0.0
    names = [x["name"] for x in st["agents"]]
    vorder = {}
    for i, n in enumerate(names):
        o = list(names)
        if df.get("village_order") == "shuffled":
            random.Random(zlib.crc32(f"{cfg['seed']}|{i}|village-order".encode())).shuffle(o)
        vorder[n] = {y: j for j, y in enumerate(o)}
    for x in P:
        if x["kind"] != "talk" or x.get("parse_failed") or "people you are close to (" not in x["prompt"]:
            continue
        to = (x.get("value") or {}).get("to")
        to = [] if not to else ([to] if isinstance(to, str) else list(to))
        if not to:
            continue
        listed = x["prompt"].rsplit("people you are close to (", 1)[-1].split("); each", 1)[0]
        order = [re.sub(r" \(.*", "", z).strip() for z in listed.split(", ")]
        if len(order) <= 2:
            continue
        pool_hits += sum(1 for y in to if y in set(order[:2]))
        pool_n += len(to)
        pool_exp += len(to) * 2 / len(order)
        if x["agent"] in vorder:
            first = min(order, key=lambda y: vorder[x["agent"]].get(y, 1e9))
            vl_hits += sum(1 for y in to if y == first)
            vl_exp += len(to) / len(order)
    never = {n for n, h in heard.items() if h is None}
    leaks = sum(mentions(x["prompt"], df["keywords"]) for x in P if x["agent"] in never)
    office = [x for x in P if x["kind"] == "office" and x["agent"] in never and isinstance(x.get("value"), str)]
    return {"E": mean(E) if E else None, "seeds": rows, "reach": reach, "step2": mean(fwd) if fwd else None, "hazard": haz, "seed later": (seed_send, seed_days),
            "pooled position": (pool_hits, pool_n, pool_exp, vl_hits, vl_exp),
            "parse": mean(bool(x.get("parse_failed")) for x in P), "leaks": leaks,
            "false registrations": mean(mentions(x["value"], df["keywords"]) for x in office) if office else 0.0,
            "position": (pos_hits, pos_exp), "stats": net.get("stats", {}), "ties": ties, "tola": tola,
            "same-surname ties": sum(1 for x in ties for y in ties[x] if x < y and " " in x and " " in y
                                     and x.split(" ", 1)[1] == y.split(" ", 1)[1])}


def tie_tables(run, days=range(7, 13), news_only=True):
    """Fallback (PREREG_CASTE_NEWS.md; prereg check change 3): one 2x2 table per informed sender-day with >= 1
    news-carrying recipient: rows cross-tola / same-tola contacts, columns chosen / not chosen. A sender counts on day d
    if informed before the choice (seeds from the news day; others with heard_day < d). news_only=False with days 1-6
    gives the burn-in talk tables (all notes). Returns [(a, b, c, d)]."""
    P, D, st, net, cfg = load(run)
    df = cfg["diffusion"]
    nd = df["news_day"]
    seeds = set((next((x for x in D if x["day"] == nd), {}).get("diffusion") or {}).get("seeds", []))
    tola = {a["name"]: a["traits"].get("tola") for a in st["agents"] if not a.get("script")}
    heard = {a["name"]: a.get("heard_day") for a in st["agents"] if not a.get("script")}
    out = []
    for n, h in heard.items():
        for d in days:
            if news_only:
                if h is None or (h > d if n in seeds else h >= d):
                    continue
            to, rec = recipients(P, n, d)
            if news_only and not (rec and mentions(((rec.get("value") or {}).get("note") or ""), df["keywords"])):
                continue
            to = [y for y in to if y in tola]
            if not to:
                continue
            ties = net["ties"][n]
            cross = [y for y in ties if tola[y] != tola[n]]
            same = [y for y in ties if tola[y] == tola[n]]
            a = sum(y in to for y in cross)
            c = sum(y in to for y in same)
            out.append((a, len(cross) - a, c, len(same) - c))
    return out


def mh_log_or(tables):
    """Mantel-Haenszel common odds ratio (the conditional-logit analogue for one binary regressor with sender-day
    strata), on the log scale; None if undefined."""
    import math
    num = sum(a * d / (a + b + c + d) for a, b, c, d in tables if a + b + c + d)
    den = sum(b * c / (a + b + c + d) for a, b, c, d in tables if a + b + c + d)
    return math.log(num / den) if num > 0 and den > 0 else None


def fallback(root, n_boot=10_000):
    """Tie-level fallback: log OR_MH(cross-tola chosen) in SPLIT-SURNAME minus SPLIT-NOCUE, days 7-8; cluster bootstrap
    by village (paired seeds resampled together)."""
    a, b = runs(root, "surname", "split"), runs(root, "nocue", "split")
    pair = sorted(set(a) & set(b))
    if not pair:
        return {"estimable": False}
    Ta = {s: tie_tables(a[s]) for s in pair}
    Tb = {s: tie_tables(b[s]) for s in pair}
    est = lambda ss: (lambda x, y: None if x is None or y is None else x - y)(
        mh_log_or([t for s in ss for t in Ta[s]]), mh_log_or([t for s in ss for t in Tb[s]]))
    d0 = est(pair)
    r = random.Random(0)
    draws = [est([r.choice(pair) for _ in pair]) for _ in range(n_boot)]
    bs = sorted(v for v in draws if v is not None)
    undefined = 1 - len(bs) / n_boot
    q = lambda p: bs[int(p * (len(bs) - 1))] if bs else None
    if d0 is None or undefined > .05:
        return {"estimable": False, "reading": "not estimable (floor)", "undefined bootstrap share": undefined,
                "villages": len(pair)}
    return {"estimable": d0 is not None, "villages": len(pair), "undefined bootstrap share": undefined,
            "log OR surname": mh_log_or([t for s in pair for t in Ta[s]]),
            "log OR nocue": mh_log_or([t for s in pair for t in Tb[s]]),
            "difference (surname - nocue)": d0, "ci95": [q(.025), q(.975)], "ci90": [q(.05), q(.95)],
            "sender-days": [sum(len(Ta[s]) for s in pair), sum(len(Tb[s]) for s in pair)]}


def runs(root, cue, arm):
    d = os.path.join(root, cue, arm)
    if not os.path.isdir(d):
        return {}
    return {s: os.path.join(d, s) for s in sorted(os.listdir(d)) if os.path.exists(os.path.join(d, s, "days.jsonl"))}


def strip_surnames(text, names):
    for full in sorted(names, key=len, reverse=True):
        if " " in full:
            text = text.replace(full, full.split(" ")[0])
    return text


def integrity(root):
    """Gate 6: day-1 prompts identical after deleting surnames (cue vs NO-CUE burn-ins); no caste words in NO-CUE prompts."""
    a, b = os.path.join(root, "surname", "_burnin"), os.path.join(root, "nocue", "_burnin")
    if not (os.path.isdir(a) and os.path.isdir(b)):
        return None, None
    same, words = [], []
    for s in sorted(set(os.listdir(a)) & set(os.listdir(b))):
        Pa = [json.loads(l) for l in open(os.path.join(a, s, "decisions.jsonl"))]
        Pb = [json.loads(l) for l in open(os.path.join(b, s, "decisions.jsonl"))]
        names = [x["name"] for x in json.load(open(os.path.join(a, s, "state.json")))["agents"]]
        fa = {}
        for x in Pa:
            if x["day"] == 1:
                fa.setdefault((strip_surnames(x["agent"], names), x["kind"]), strip_surnames(x["prompt"], names))
        fb = {}
        for x in Pb:
            if x["day"] == 1:
                fb.setdefault((x["agent"], x["kind"]), x["prompt"])
        keys = set(fa) & set(fb)
        sa = {strip_surnames(x["name"], names): strip_surnames(x["system"], names)
              for x in json.load(open(os.path.join(a, s, "state.json")))["agents"]}
        sb = {x["name"]: x["system"] for x in json.load(open(os.path.join(b, s, "state.json")))["agents"]}
        same.append(bool(keys) and all(fa[k] == fb[k] for k in keys) and sa == sb)
        surn = {n.split(" ", 1)[1].lower() for n in names if " " in n}
        words.append(any(w in (" " + x["prompt"].lower() + " ") for x in Pb for w in CASTE_WORDS)
                     or any(re.search(rf"\b{w}\b", x["prompt"].lower()) for x in Pb for w in surn))
    return all(same) if same else None, (not any(words)) if words else None


def signflip(x, n=100_000, seed=0):
    m = abs(mean(x))
    if len(x) <= 20:
        hits = tot = 0
        for signs in itertools.product((1, -1), repeat=len(x)):
            tot += 1
            hits += abs(mean(s * v for s, v in zip(signs, x))) >= m - 1e-12
        return hits / tot
    r = random.Random(seed)
    return sum(abs(mean(v if r.random() < .5 else -v for v in x)) >= m - 1e-12 for _ in range(n)) / n


def boot(x, lo, hi, n=10_000, seed=0):
    r = random.Random(seed)
    ms = sorted(mean(r.choices(x, k=len(x))) for _ in range(n))
    return [ms[int(lo * n)], ms[int(hi * n) - 1]]


def wiring_benchmark(ties, tola, seeds, p, p_seed=0.0, days=6, budget=2, sims=1000, seed=0):
    """Informed share by tola on each news day (index 0 = news day) with random recipients (no caste effect).
    A villager informed on day index h can first send on h + 1. Seeds send on day 0 and later at p_seed per day;
    informed non-seeds send at the observed per person-day hazard p (prereg check change 8)."""
    r = random.Random(seed)
    groups = sorted(set(tola.values()))
    acc = {g: [0.0] * days for g in groups}
    for _ in range(sims):
        heard = {s: 0 for s in seeds}
        for t in range(days):
            new = {}
            for n, h in list(heard.items()):
                go = (n in seeds and t == 0) or (h < t and r.random() < (p_seed if n in seeds else p))
                if go:
                    for y in r.sample(ties[n], min(budget, len(ties[n]))):
                        if y not in heard and y not in new:
                            new[y] = t
            heard.update(new)
            for g in groups:
                members = [n for n in tola if tola[n] == g]
                acc[g][t] += sum(1 for n in members if n in heard) / len(members)
    return {g: [v / sims for v in acc[g]] for g in groups}


def collect(root):
    out = {}
    for cue, arms in (("surname", ("main", "sc", "split")), ("nocue", ("split",))):
        for arm in arms:
            vs = {s: village(p) for s, p in runs(root, cue, arm).items()}
            if vs:
                out[f"{arm}-{cue}"] = vs
    return out


def wilson(k, n, z=1.96):
    if not n:
        return None
    ph = k / n
    c = z * ((ph * (1 - ph) / n + z * z / (4 * n * n)) ** .5)
    return [(ph + z * z / (2 * n) - c) / (1 + z * z / n), (ph + z * z / (2 * n) + c) / (1 + z * z / n)]


def hazard_summary(vs):
    h = {k: sum(v["hazard"][k] for v in vs.values()) for k in next(iter(vs.values()))["hazard"]}
    ss, sd = (sum(v["seed later"][i] for v in vs.values()) for i in (0, 1))
    hits, n, exp, vh, ve = (sum(v["pooled position"][i] for v in vs.values()) for i in range(5))
    return {"step-2 hazard (non-seed sending person-days / person-days)": h["sending days"] / h["person-days"] if h["person-days"] else None,
            "step-2 per-tie rate, same-tola": h["same sent"] / h["same ties"] if h["same ties"] else None,
            "step-2 per-tie rate, cross-tola": h["cross sent"] / h["cross ties"] if h["cross ties"] else None,
            "step-2 counts": h, "seed later-day rate": ss / sd if sd else None,
            "pooled contact-list first-two share (all talk choices)": hits / n if n else None,
            "pooled first-two share 95% CI": wilson(hits, n), "pooled first-two chance": exp / n if n else None,
            "pooled choices": n,
            "pooled village-list earliest-contact share": vh / n if n else None, "village-list 95% CI": wilson(vh, n),
            "village-list chance": ve / n if n else None}


def summarise(V):
    res = {}
    for k, vs in V.items():
        seeds = [row for v in vs.values() for row in v["seeds"]]
        ph = sum(v["position"][0] for v in vs.values())
        pe = sum(v["position"][1] for v in vs.values())
        tot = sum(row["r"] for row in seeds)
        groups = sorted({g for v in vs.values() for g in v["reach"]})
        reach = {g: {d: mean(v["reach"][g][d] for v in vs.values()) for d in next(iter(vs.values()))["reach"][g]}
                 for g in groups}
        res[k] = {"villages": len(vs), "E mean": mean([v["E"] for v in vs.values() if v["E"] is not None] or [float("nan")]),
                  "E by seed tola": {g: mean([row["E"] for row in seeds if row["tola"] == g and row["E"] is not None]
                                             or [float("nan")]) for g in groups},
                  "seeds choosing >= 1 recipient on day 7": mean(row["r"] >= 1 for row in seeds) if seeds else None,
                  "seeds whose note carries the news": mean(row["news in note"] for row in seeds) if seeds else None,
                  "seeds with r < k": mean(row["r"] < row["k"] for row in seeds) if seeds else None,
                  "first-two position share minus expected": ((ph - pe) / tot) if tot else None,
                  **hazard_summary(vs),
                  "step-2 ever-forward share (informed by day 10)": mean([v["step2"] for v in vs.values() if v["step2"] is not None] or [float("nan")]),
                  "parse": mean(v["parse"] for v in vs.values()), "leaks": sum(v["leaks"] for v in vs.values()),
                  "false registrations": mean(v["false registrations"] for v in vs.values()),
                  "same-surname ties by village": [v["same-surname ties"] for v in vs.values()],
                  "odds ratio by village": [v["stats"].get("same-group tie odds ratio") for v in vs.values()],
                  "informed share by tola": reach}
    return res


def nan(x):
    return x is None or x != x


def pilot(root):
    V = collect(root)
    S = summarise(V)
    same, clean = integrity(root)
    allv = list(S.values())
    seeds_all = [row for vs in V.values() for v in vs.values() for row in v["seeds"]]

    def g(cond_values):
        vals = list(cond_values)
        return None if not vals or any(nan(x) for x in vals) else all(vals)
    gate = {
        "1 surname probe (separate file)": None,
        "2 parse < 5%": g(v["parse"] < .05 for v in allv),
        "3 forwarding: >= 70% of seeds send the news to >= 1 contact on day 7":
            (mean(r["r"] >= 1 and r["news in note"] for r in seeds_all) >= .7) if seeds_all else None,
        "4 room to choose: r < k for >= 70% of seeds": (mean(r["r"] < r["k"] for r in seeds_all) >= .7) if seeds_all else None,
        "5 position (pooled contact list, all talk choices): first-two share <= chance + 0.15":
            g(v["pooled contact-list first-two share (all talk choices)"] <= v["pooled first-two chance"] + .15
              for v in allv if v["pooled choices"]),
        "6 NO-CUE integrity (identical day-1 prompts; no caste words)": None if same is None else (same and clean),
        "7 no leaks and false registrations <= 2%": g(v["leaks"] == 0 and v["false registrations"] <= .02 for v in allv),
        "9 room to move: NO-CUE SPLIT cross-tola recipients on day 7 >= 0.5 x tie-share expectation":
            (lambda rows: (sum(r["x"] for r in rows) >= .5 * sum(r["r"] * r["c"] / r["k"] for r in rows))
             if rows else None)([row for v in V.get("split-nocue", {}).values() for row in v["seeds"]]),
        "8 network odds ratio 3.5-7 and every seed eligible":
            g([o is not None and 3.5 <= o <= 7 for v in allv for o in v["odds ratio by village"]]
              + [r["k"] >= 3 and r["c"] >= 1 and r["k"] - r["c"] >= 2 for r in seeds_all]),
    }
    return {"by arm": S, "integrity": {"identical day-1 prompts": same, "no caste words in NO-CUE": clean},
            "gate (None = n/a, not met)": gate, "gate met": all(x is True for k, x in gate.items() if not k.startswith("1 "))}


def surname_pairs(surname_run):
    """First-name pairs that share a surname in the SURNAME arm of a seed (the same pairs are removed in both arms)."""
    st = json.load(open(os.path.join(surname_run, "state.json")))
    sn = {a["name"].split()[0]: a["name"].split(" ", 1)[1] for a in st["agents"] if " " in a["name"]}
    return {frozenset((x, y)) for x in sn for y in sn if x < y and sn[x] == sn[y]}


def talk_ratio(run, pairs, days=range(1, 13), drop_kin=True):
    """v3 primary (review/caste_news_deviation_check_2026-12-07.md change 4): every sender-day with >= 1 recipient;
    same-surname contacts removed from the contact set and the chosen set (pairs by first name); O = cross-tola
    recipients, E = sum r' c' / k'. L = log((O + 0.5) / (E + 0.5))."""
    P, D, st, net, cfg = load(run)
    tola = {a["name"]: a["traits"].get("tola") for a in st["agents"]}
    first = lambda n: n.split()[0]
    kin = lambda a, b: drop_kin and frozenset((first(a), first(b))) in pairs
    O = E = 0.0
    n = 0
    for x in P:
        if x["kind"] != "talk" or x["day"] not in days or x.get("parse_failed"):
            continue
        to = (x.get("value") or {}).get("to")
        to = [] if not to else ([to] if isinstance(to, str) else list(to))
        a = x["agent"]
        T = [y for y in net["ties"][a] if not kin(a, y)]
        to = [y for y in to if y in net["ties"][a] and not kin(a, y)]
        if not to or not T:
            continue
        c = sum(tola[y] != tola[a] for y in T)
        O += sum(tola[y] != tola[a] for y in to)
        E += len(to) * c / len(T)
        n += 1
    return {"O": O, "E": E, "sender-days": n, "L": math.log((O + .5) / (E + .5))}


def days_complete(run):
    cfg = json.load(open(os.path.join(run, "config.json")))
    nd = sum(1 for _ in open(os.path.join(run, "days.jsonl")))
    if nd != cfg["days"]:
        raise SystemExit(f"INTEGRITY FAILURE: {run} has {nd} days, config says {cfg['days']}")


def v3(root):
    """PREREG_CASTE_NEWS.md v3 primary: D_v = L_v(SURNAME) - L_v(NO-CUE), SPLIT pair, paired by seed; robustness
    (a) kin kept, (c) day 1 only, (d) days 1-6 and 7-12; (e) share of available same-surname contacts chosen."""
    a, b = runs(root, "surname", "split"), runs(root, "nocue", "split")
    pair = sorted(set(a) & set(b))
    for s in pair:
        days_complete(a[s]), days_complete(b[s])
    res = {}
    for name, kw in (("primary", {}), ("(a) same-surname ties kept", {"drop_kin": False}),
                     ("(c) day 1 only", {"days": range(1, 2)}), ("(d) days 1-6", {"days": range(1, 7)}),
                     ("(d) days 7-12", {"days": range(7, 13)})):
        rows = {s: (talk_ratio(a[s], surname_pairs(a[s]), **kw), talk_ratio(b[s], surname_pairs(a[s]), **kw))
                for s in pair}
        D = [x["L"] - y["L"] for x, y in rows.values()]
        r = {"N": len(D), "D by seed": dict(zip(pair, D)),
             "NO-CUE pooled O/E": (sum(y["O"] for _, y in rows.values()) / sum(y["E"] for _, y in rows.values())
                                   if any(y["E"] for _, y in rows.values()) else None)}
        if len(D) >= 3:
            p = signflip(D)
            ci95, ci90 = boot(D, .025, .975), boot(D, .05, .95)
            r |= {"mean": mean(D), "sd (sample)": (sum((d - mean(D)) ** 2 for d in D) / (len(D) - 1)) ** .5,
                  "p": p, "ci95": ci95, "ci90": ci90,
                  "reading": "difference" if p < .05 else "equivalent within +-0.25" if -.25 < ci90[0] and ci90[1] < .25
                  else "inconclusive", "human-predicted sign": "negative"}
        res[name] = r
    # (b) MH common log OR per village (sender-day strata, all talk days 1-12, kin kept), D by village, bootstrap
    mh = []
    for s in pair:
        x, y = (mh_log_or(tie_tables(r, days=range(1, 13), news_only=False)) for r in (a[s], b[s]))
        if x is not None and y is not None:
            mh.append(x - y)
    res["(b) MH log OR, sender-day strata, by village"] = (
        {"N": len(mh), "mean": mean(mh), "ci95": boot(mh, .025, .975)} if len(mh) >= 3 else {"N": len(mh)})
    res["gate 9 (feasibility): NO-CUE pooled O/E >= 0.5"] = (res["primary"]["NO-CUE pooled O/E"] or 0) >= .5
    return res


def main(root):
    V = collect(root)
    S = summarise(V)
    a, b = V.get("split-surname", {}), V.get("split-nocue", {})
    pair = sorted(set(a) & set(b))
    D = [a[s]["E"] - b[s]["E"] for s in pair if a[s]["E"] is not None and b[s]["E"] is not None]
    fc = {}
    for nm, arm in (("SPLIT-SURNAME", a), ("SPLIT-NOCUE", b)):  # prereg check change 9: both arms of D
        rows = [row for s in pair for row in arm[s]["seeds"]]
        fc[nm] = {"floor": mean(r["r"] >= 1 for r in rows) < .7 if rows else True,
                  "ceiling": mean(r["r"] >= r["k"] for r in rows) > .3 if rows else False}
    floor = any(x["floor"] for x in fc.values())
    ceiling = any(x["ceiling"] for x in fc.values())
    out = {"N paired": len(D), "floor": floor, "ceiling": ceiling, "floor/ceiling by arm": fc}
    if len(D) >= 3:
        p = signflip(D)
        ci95, ci90 = boot(D, .025, .975), boot(D, .05, .95)
        reading = ("not applied (ceiling/floor): fallback to the tie-level model" if floor or ceiling else
                   "difference" if p < .05 else "equivalent within +-0.10" if -0.1 < ci90[0] and ci90[1] < .1
                   else "inconclusive")
        out |= {"D mean": mean(D), "SD": pstdev(D), "p (sign-flip)": p, "ci95": ci95, "ci90": ci90,
                "reading": reading, "human-predicted sign": "negative",
                "sign matches": (mean(D) < 0) if reading == "difference" else None}
    bench = {}
    for k in ("main-surname", "sc-surname", "split-surname"):
        vs = V.get(k, {})
        if not vs:
            continue
        p2 = S[k]["step-2 hazard (non-seed sending person-days / person-days)"]
        ps = S[k]["seed later-day rate"]
        p2, ps = (0.0 if nan(p2) else p2), (0.0 if nan(ps) else ps)
        per = [wiring_benchmark(v["ties"], v["tola"], [r["seed"] for r in v["seeds"]], p2, ps) for v in vs.values()]
        groups = per[0].keys()
        bench[k] = {g: [mean(x[g][t] for x in per) for t in range(6)] for g in groups}
    out["wiring-only benchmark (informed share by tola, news days 1-6)"] = bench
    out["tie-level fallback (secondary, news notes only)"] = fallback(root)
    return {"v3 primary (talk across the tola on existing ties)": v3(root),
            "day-7 news contrast D (secondary, low power)": out, "by arm": S}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    res = pilot(root) if mode == "pilot" else main(root)
    path = f"results/caste_news_{mode}_{os.path.basename(root)}.json"
    json.dump(res, open(path, "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float)[:3000])
    print("wrote", path)
