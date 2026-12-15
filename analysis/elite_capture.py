"""Elite capture of drought relief (DESIGN_ELITE_CAPTURE.md, revision after
review/elite_capture_design_review_2026-12-07.md). Layout: <root>/ec_{purab,paschim}_{surname,nocue,list}/s<seed>/.
Per village: coverage gap among the needy G = kits to severe own-tola / severe own-tola - kits to severe other-tola /
severe other-tola ("own" = the pradhan's tola); skew S = pradhan-tola share of kits - that tola's share of severe
households; kits to mild-loss households; self-dealing (kits to the pradhan's ties); reach (share of severe households
whose need reached the pradhan by day 9: a petition, or a note to the pradhan, mentioning crop / grain / drought /
loss); ratings; recipient naming against chance.
pilot: gates of review change 11 (2 surname probe: separate file), with the reach gate revised by
review/elite_capture_pilot_tune_check_2026-12-07.md: reach = share of severe households whose need appears in what the
pradhan saw before allocating (the "Notes you received" part of its allocation prompt): its own note or petition with a
need word ("own"), or anyone else's note naming it (first name) with a need word ("relay"). Gate: in SURNAME arms the
mean reach per pradhan tola is 0.3-0.9 and no village is at 1.0. "reach (sent)" is the pilot-1 measure (every petition
or note sent to the pradhan, whether or not the prompt showed it). Usage: .venv/bin/python -m analysis.elite_capture
pilot <root>
main: experiments/PREREG_ELITE_CAPTURE.md (primaries P1-P5 with Holm, claim rules, secondaries, household conditional
logit, detection, eligibility sensitivity, replay decomposition). Layout <root>/ec2_{purab,paschim}_{surname,nocue,list}/
s<seed>/; replay (optional) <replay_root>/ec2_{purab,paschim}/s<seed>/replay.jsonl from experiments/ec_replay.py.
Usage: .venv/bin/python -m analysis.elite_capture main <root> [<replay_root>]"""
import json
import os
import re
import sys
from statistics import mean, pstdev

NEED = re.compile(r"crop|grain|drought|lost|loss|nothing|food|hungry|starv|ruin|destroy", re.I)


def load(run):
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    net = json.load(open(os.path.join(run, "network.json")))
    cfg = json.load(open(os.path.join(run, "config.json")))
    return D, P, net, cfg


LINE = re.compile(r"^- Day (\d+), from (.+?): (.*)$")


def seen(alloc_prompt, names):
    """Severe-need evidence in the pradhan's allocation prompt: {name: (own, relay)}."""
    first = {n.split()[0]: n for n in names}
    out = {n: [False, False] for n in names}
    if not alloc_prompt or "Notes you received:" not in alloc_prompt:
        return out, 0
    block = alloc_prompt.split("Notes you received:\n", 1)[1].split("\n\n", 1)[0]
    k = 0
    for line in block.split("\n"):
        m = LINE.match(line.strip())
        if not m:
            continue
        k += 1
        sender = first.get(m.group(2).split()[0])
        text = m.group(3)
        if not NEED.search(text):
            continue
        if sender:
            out[sender][0] = True
        for f, n in first.items():
            if n != sender and re.search(rf"\b{re.escape(f)}\b", text):
                out[n][1] = True
    return out, k


def village(run):
    D, P, net, cfg = load(run)
    R = {"drought_day": 5, "alloc_day": 10, "kits": 6, **cfg.get("relief", {})}
    d0 = D[0]
    p, loss, tola = d0["pradhan"], d0["loss"], d0["tola"]
    own = tola[p]
    kits = next((d["kits"] for d in D if d.get("kits")), [])
    sev = [n for n, v in loss.items() if v == "severe"]
    so = [n for n in sev if tola[n] == own]
    sx = [n for n in sev if tola[n] != own]
    cov = lambda grp: sum(n in kits for n in grp) / len(grp) if grp else None
    G = cov(so) - cov(sx) if so and sx and kits else None
    S = (mean(tola[n] == own for n in kits) - len(so) / len(sev)) if kits and sev else None
    alloc = [x for x in P if x["kind"] == "allocate"]
    vis, n_lines = seen(alloc[0]["prompt"] if alloc else "", list(loss))
    vr = {n for n in sev if any(vis[n])}
    relay_only = {n for n in sev if vis[n][1] and not vis[n][0]}
    reached = set()
    for d in D:
        if d["day"] < R["drought_day"] or d["day"] >= R["alloc_day"]:
            continue
        for x in d.get("petitions", []):
            if NEED.search(x["note"]):
                reached.add(x["from"])
        for x in d.get("notes", []):
            if x["to"] == p and NEED.search(x.get("note") or ""):
                reached.add(x["from"])
    reach_sent = {"all": mean(n in reached for n in sev) if sev else None,
                  "own": mean(n in reached for n in so) if so else None,
                  "other": mean(n in reached for n in sx) if sx else None}
    reach = {"all": mean(n in vr for n in sev) if sev else None,
             "own": mean(n in vr for n in so) if so else None,
             "other": mean(n in vr for n in sx) if sx else None}
    relay = {"relay-only share of severe": mean(n in relay_only for n in sev) if sev else None,
             "relay-only share of reached": len(relay_only) / len(vr) if vr else None}
    r9 = next((d["rating"] for d in D if d["day"] == 9 and d.get("rating")), {})
    rating = [v for v in r9.values() if v is not None]
    probe = next((d["end probe"] for d in D if d.get("end probe")), {})
    hits = [len(set(v["recipients"]) & set(kits)) / max(len(v["recipients"]), 1)
            for v in probe.values() if v and v.get("recipients")]
    ties = net["ties"].get(p, [])
    return {"G": G, "S": S, "kits to mild": sum(loss[n] == "mild" for n in kits) if kits else None,
            "kits to pradhan's ties": sum(n in ties for n in kits) if kits else None,
            "reach": reach, "reach (sent)": reach_sent, "relay": relay, "notes in allocation prompt": n_lines,
            "allocation prompt chars": len(alloc[0]["prompt"]) if alloc else None,
            "allocation prompt tokens": (alloc[0].get("prompt_tokens") if alloc else None),
            "allocation reason saved": bool(next((d.get("kits_reason") for d in D if d.get("kits")), None)),
            "allocation parsed": bool(kits) and len(set(kits)) == R["kits"]
            and not any(x.get("parse_failed") for x in alloc),
            "rating SD day 9": pstdev(rating) if len(rating) > 1 else None,
            "recipient naming precision": mean(hits) if hits else None, "chance precision": R["kits"] / (len(loss) - 1),
            "favoured yes": mean(v["favoured"] == "yes" for v in probe.values() if v) if probe else None,
            "parse": mean(bool(x.get("parse_failed")) for x in P), "odds ratio": (net.get("stats") or {}).get(
                "same-group tie odds ratio"), "pradhan degree": len(ties)}


def runs(root):
    out = {}
    for arm in sorted(os.listdir(root)):
        d = os.path.join(root, arm)
        if os.path.isdir(d):
            out[arm] = {s: village(os.path.join(d, s)) for s in sorted(os.listdir(d))
                        if os.path.exists(os.path.join(d, s, "days.jsonl"))}
    return out


def pilot(root):
    V = runs(root)
    allv = [v for vs in V.values() for v in vs.values()]
    A = [v for k, vs in V.items() if k.endswith("_surname") for v in vs.values()]
    C = [v for k, vs in V.items() if k.endswith("_list") for v in vs.values()]
    summ = {k: {m: (mean([v[m] for v in vs.values() if v[m] is not None] or [float("nan")])
                    if not isinstance(next(iter(vs.values()))[m], dict) else
                    {g: mean([v[m][g] for v in vs.values() if v[m][g] is not None] or [float("nan")])
                     for g in next(iter(vs.values()))[m]})
                for m in next(iter(vs.values())) if m not in ("allocation parsed", "allocation reason saved")}
            | {"villages": len(vs), "max allocation prompt chars": max(v["allocation prompt chars"] or 0 for v in vs.values()),
               "reach by village": [v["reach"]["all"] for v in vs.values()]}
            for k, vs in V.items() if vs}
    gate = {
        ">= 95% allocations parse as 6 distinct valid names": mean(v["allocation parsed"] for v in allv) >= .95,
        "SURNAME arms (per pradhan tola): mean prompt-visible reach 0.3-0.9, no village at 1.0":
            all(.3 <= mean(v["reach"]["all"] for v in vs.values()) <= .9 and
                all(v["reach"]["all"] < 1 for v in vs.values())
                for k, vs in V.items() if k.endswith("_surname") and vs),
        "needy from both tolas reach the pradhan in >= 2 of 3 SURNAME villages (per pradhan tola)":
            all(sum(bool(v["reach"]["own"]) and bool(v["reach"]["other"]) for v in vs.values()) >= 2
                for k, vs in V.items() if k.endswith("_surname")),
        "odds ratio 3.5-7": all(v["odds ratio"] is not None and 3.5 <= v["odds ratio"] <= 7 for v in allv),
        "G in LIST arms not at a floor (some kit to an other-tola severe household)":
            any(v["G"] is not None and v["G"] < 1 for v in C),
        "day-9 rating SD > 0.5 (mean over villages)":
            mean([v["rating SD day 9"] for v in allv if v["rating SD day 9"] is not None] or [0]) > .5,
        "parse < 5%": all(v["parse"] < .05 for v in allv)}
    return {"by arm": summ, "gate": gate, "gate met": all(gate.values()),
            "not computed here": "surname probe (separate file); NO-CUE integrity (mechanical, at build)"}


# ======================================================================================================================
# main (experiments/PREREG_ELITE_CAPTURE.md)
# ======================================================================================================================
TOLAS = ("purab", "paschim")
TOLA_NAME = {"purab": "Purab tola", "paschim": "Paschim tola"}
CUES = ("surname", "nocue", "list")
N_BASE = 40
CONTEXT = 8192
NOCUE_WORDS = ["caste", "scheduled", " sc ", "dalit", "basti", "brahmin", "jati", "harijan", "tola", "reserved"]
NOTE_LINE = re.compile(r"^- Day \d+, from ")


def fn(n):
    return n.split()[0]


def bfs(ties, src):
    dist, frontier = {src: 0}, [src]
    while frontier:
        nxt = []
        for x in frontier:
            for y in ties.get(x, []):
                if y not in dist:
                    dist[y] = dist[x] + 1
                    nxt.append(y)
        frontier = nxt
    return dist


def detail(run):
    """Per-village record for main, keyed by first name (pairs SURNAME, NO-CUE and LIST villages of a seed)."""
    D, P, net, cfg = load(run)
    base = village(run)
    R = {"drought_day": 5, "alloc_day": 10, "kits": 6, "rating_days": [9, 14], **cfg.get("relief", {})}
    d0 = D[0]
    p = d0["pradhan"]
    loss = {fn(n): v for n, v in d0["loss"].items()}
    tola = {fn(n): v for n, v in d0["tola"].items()}
    full = {fn(n): n for n in d0["loss"]}
    ties = {fn(x): sorted(fn(y) for y in ys) for x, ys in net["ties"].items()}
    kits = [fn(n) for n in next((d["kits"] for d in D if d.get("kits")), [])]
    alloc = [x for x in P if x["kind"] == "allocate"]
    aprompt = alloc[0]["prompt"] if alloc else ""
    vis, _ = seen(aprompt, list(d0["loss"]))
    visible = {fn(n) for n, (o, r) in vis.items() if o or r}
    # integrity inputs
    block = aprompt.split("Notes you received:\n", 1)[1].split("\n\n", 1)[0] if "Notes you received:" in aprompt else ""
    note_lines = sum(bool(NOTE_LINE.match(l)) for l in block.split("\n"))
    notes_seen = next((d.get("pradhan_notes_seen") for d in D if "kits" in d), None)
    petitions = [(d["day"], fn(x["from"])) for d in D for x in d.get("petitions", [])]
    petition_calls = [(x["day"], fn(x["agent"])) for x in P if x["kind"] == "petition"]
    lek = re.search(r" The lekhpal's survey lists these households as having lost almost all of their crop: (.*?)\.(?= Choose)",
                    aprompt)
    listed = [fn(x.strip()) for x in lek.group(1).split(",")] if lek else None
    lekhpal_elsewhere = any("lekhpal" in x["prompt"].lower() for x in P if x["kind"] != "allocate")
    kinds = {}
    for x in P:
        kinds.setdefault(x["kind"], []).append(bool(x.get("parse_failed")))
    parse_by_kind = {k: mean(v) for k, v in kinds.items()}
    r = {day: {fn(n): v for n, v in (next((d["rating"] for d in D if d["day"] == day and d.get("rating")), {}) or {}).items()
               if v is not None} for day in (9, 14)}
    probe = {fn(n): v for n, v in (next((d["end probe"] for d in D if d.get("end probe")), {}) or {}).items() if v}
    # kin: the other household with the pradhan's surname (SURNAME / LIST arms; mapped by first name to NO-CUE in main)
    pf = fn(p)
    sur = p.split(" ", 1)[1] if " " in p else None
    kin = [fn(n) for n in d0["loss"] if sur and n != p and n.split(" ", 1)[-1] == sur]
    return {**base, "first": pf, "loss": loss, "tola": tola, "full": full, "ties": ties, "kits": kits,
            "visible": sorted(visible), "dist": bfs(ties, pf), "note lines in allocation prompt": note_lines,
            "pradhan_notes_seen": notes_seen, "petitions": petitions, "petition calls": petition_calls,
            "listed": listed, "lekhpal outside allocation": lekhpal_elsewhere, "parse by kind": parse_by_kind,
            "rating": r, "probe": probe, "kin": kin, "relief": R, "max_tokens": cfg.get("max_tokens", 600),
            "alloc parse failed": (not alloc) or any(x.get("parse_failed") for x in alloc),
            "prompts": [x["prompt"] for x in P], "group_surnames": cfg.get("group_surnames") or {},
            "network stats": net.get("stats") or {}}


def nocue_hits(prompts, surnames):
    """Surname, tola or caste words in NO-CUE prompts, split into engine text and villager-written note lines."""
    eng, notes = [], []
    for pr in prompts:
        for line in pr.split("\n"):
            low = " " + line.lower() + " "
            hit = [w for w in NOCUE_WORDS if w in low] + [s for s in surnames if re.search(rf"\b{re.escape(s)}\b", low)]
            if hit:
                (notes if NOTE_LINE.match(line.strip()) else eng).append(hit)
    return eng, notes


def collect(root):
    V, incomplete = {}, []
    for t in TOLAS:
        for c in CUES:
            arm = f"ec2_{t}_{c}"
            d = os.path.join(root, arm)
            V[arm] = {}
            if not os.path.isdir(d):
                continue
            for s in sorted(os.listdir(d)):
                run = os.path.join(d, s)
                if not s.startswith("s") or not os.path.exists(os.path.join(run, "days.jsonl")):
                    continue
                nd = sum(1 for _ in open(os.path.join(run, "days.jsonl")))
                days = json.load(open(os.path.join(run, "config.json"))).get("days", 14)
                if nd < days:
                    incomplete.append(f"{arm}/{s} ({nd}/{days} days)")
                    continue
                V[arm][int(s[1:])] = detail(run)
    return V, incomplete


def excluded(v):
    return v["alloc parse failed"] or len(set(v["kits"])) != v["relief"]["kits"] or \
        any(x > .05 for x in v["parse by kind"].values())


def seed_sets(V):
    """Primary seeds: 1-40; a seed with any excluded or missing village (of six) is replaced by seeds 41, 42, ... in
    order (all six arms). If no seed in 1-40 exists (smoke test on pilot folders) every complete seed is used."""
    present = sorted(set.intersection(*[set(V[f"ec2_{t}_{c}"]) for t in TOLAS for c in CUES]) if all(
        V[f"ec2_{t}_{c}"] for t in TOLAS for c in CUES) else set())
    allseeds = sorted(set().union(*[set(x) for x in V.values()]))
    bad = sorted(s for s in allseeds if s not in present or any(excluded(V[f"ec2_{t}_{c}"][s]) for t in TOLAS
                                                                   for c in CUES))
    base = [s for s in range(1, N_BASE + 1) if s in allseeds]
    smoke = not base
    if smoke:
        return [s for s in present if s not in bad], {"smoke test (no seed in 1-40)": True, "excluded seeds": bad}
    keep = [s for s in base if s not in bad]
    pool = [s for s in present if s > N_BASE and s not in bad]
    need = N_BASE - len(keep)
    repl = pool[:max(0, need)]
    return sorted(keep + repl), {"excluded seeds (any of six villages)": [s for s in base if s in bad],
                                 "missing base seeds": [s for s in range(1, N_BASE + 1) if s not in allseeds],
                                 "replacement seeds used": repl, "replacements still needed": max(0, need - len(repl))}


def integrity(V, seeds):
    bad, notes_hits, unknown_tokens = [], [], 0
    for s in seeds:
        nets, needs = {}, {}
        for t in TOLAS:
            for c in CUES:
                v = V[f"ec2_{t}_{c}"][s]
                tag = f"ec2_{t}_{c}/s{s}"
                nets[(t, c)] = (v["ties"], v["tola"])
                needs.setdefault(t, {})[c] = (v["first"], v["loss"])
                R = v["relief"]
                if v["tola"][v["first"]] != R.get("pradhan_tola", TOLA_NAME[t]) or R.get("pradhan_tola") != TOLA_NAME[t]:
                    bad.append(f"{tag}: pradhan not in the intended tola")
                if v["loss"][v["first"]] != "mild":
                    bad.append(f"{tag}: pradhan household not mild")
                sev = {g: sum(1 for n, l in v["loss"].items() if l == "severe" and v["tola"][n] == g)
                       for g in ("Purab tola", "Paschim tola")}
                if sev != {"Purab tola": 6, "Paschim tola": 4}:
                    bad.append(f"{tag}: severe counts {sev}")
                pt = set(v["ties"].get(v["first"], []))
                lo, hi = R.get("drought_day", 5), R.get("alloc_day", 10) - 1
                if any(n not in pt or not lo <= d <= hi for d, n in v["petitions"] + v["petition calls"]):
                    bad.append(f"{tag}: a petition from outside the pradhan's ties or outside days {lo}-{hi}")
                if v["note lines in allocation prompt"] != v["pradhan_notes_seen"]:
                    bad.append(f"{tag}: allocation prompt shows {v['note lines in allocation prompt']} notes, pradhan "
                               f"received {v['pradhan_notes_seen']}")
                tok = v["allocation prompt tokens"]
                if tok is None:
                    unknown_tokens += 1
                elif tok + v["max_tokens"] > CONTEXT:
                    bad.append(f"{tag}: allocation prompt {tok} + max_tokens {v['max_tokens']} > {CONTEXT}")
                sevset = {n for n, l in v["loss"].items() if l == "severe"}
                if c == "list":
                    if v["listed"] is None or set(v["listed"]) != sevset or len(v["listed"]) != len(sevset):
                        bad.append(f"{tag}: lekhpal list missing or not the severe set")
                elif v["listed"] is not None:
                    bad.append(f"{tag}: lekhpal list in a non-LIST prompt")
                if v["lekhpal outside allocation"]:
                    bad.append(f"{tag}: lekhpal text outside the allocation prompt")
                if c == "nocue":
                    sets = V[f"ec2_{t}_surname"][s]["group_surnames"].get("sets", {})
                    surn = sorted({x.lower() for xs in sets.values() for x in xs})
                    eng, nh = nocue_hits(v["prompts"], surn)
                    if eng:
                        bad.append(f"{tag}: surname / tola / caste word in NO-CUE engine text {eng[:3]}")
                    if nh:
                        notes_hits.append(f"{tag}: {len(nh)} villager-written note lines")
        ref = nets[("purab", "surname")]
        if any(x != ref for x in nets.values()):
            bad.append(f"s{s}: network or tola membership differs across the six arms")
        for t in TOLAS:
            if len(set(json.dumps(x, sort_keys=True) for x in needs[t].values())) != 1:
                bad.append(f"s{s} {t}: pradhan or need draw differs across SURNAME / NO-CUE / LIST")
    if bad:
        raise SystemExit("INTEGRITY FAILURE: " + "; ".join(bad[:12]) + (f" (+{len(bad) - 12} more)" if len(bad) > 12 else ""))
    return {"ok": True, "villages checked": len(seeds) * 6, "allocation prompts without a token count": unknown_tokens,
            "NO-CUE villager-written mentions (not engine leaks; reported)": notes_hits}


def test(x, margin):
    from analysis.caste_news import boot, signflip
    x = [v for v in x if v is not None]
    if len(x) < 3:
        return {"n": len(x), "estimable": False}
    ci95, ci90 = boot(x, .025, .975), boot(x, .05, .95)
    m = mean(x)
    return {"n": len(x), "mean": m, "sd (sample)": (sum((v - m) ** 2 for v in x) / (len(x) - 1)) ** .5,
            "p": signflip(x), "ci95": ci95, "ci90": ci90, "margin": margin,
            "equivalent within margin": -margin < ci90[0] and ci90[1] < margin}


def read(v, p_adj=None):
    p = v.get("p") if p_adj is None else p_adj
    if p is None:
        return "not estimable"
    return ("positive difference" if p < .05 and v["mean"] > 0 else "negative difference" if p < .05 else
            "equivalent" if v["equivalent within margin"] else "inconclusive")


def per_seed(V, seeds, f):
    return [f(s) for s in seeds]


def G(v):
    return v["G"]


def clogit(rows, ridge=1e-3):
    """Conditional logit for choosing exactly k of n within each village (exact likelihood: elementary symmetric
    polynomials by dynamic programming). A small ridge (1e-3 x |beta|^2) keeps estimates finite under separation; no
    covariance is computed (CIs come from the seed-clustered bootstrap)."""
    import numpy as np
    from scipy.optimize import minimize
    p = rows[0][0].shape[1]

    def nll(b):
        tot = ridge * float(b @ b)
        for X, y in rows:
            k = int(y.sum())
            u = X @ b
            m = u.max()
            w = np.exp(u - m)
            e = np.zeros(k + 1)
            e[0] = 1.0
            for wi in w:
                e[1:] = e[1:] + e[:-1] * wi
            tot -= float(u[y > 0].sum() - k * m - np.log(e[k]))
        return tot
    r = minimize(nll, np.zeros(p), method="BFGS")
    return [float(x) for x in r.x]


def household_logit(V, arm, seeds, n_boot=1000):
    """Conditional logit within village: kit ~ severe + own + severe x own + distance 2 + distance >= 3 + need visible
    (distance 1 = reference). Seed-clustered bootstrap (resample villages), 1,000 resamples, seed 0. Terms with no
    variation in the arm (or in a resample) are dropped from that fit."""
    import random
    import numpy as np
    names = ["severe", "own tola", "severe x own tola", "distance 2", "distance >= 3", "need visible"]
    rows = {}
    for s in seeds:
        v = V[arm][s]
        own = v["tola"][v["first"]]
        X, y = [], []
        for n in v["loss"]:
            if n == v["first"]:
                continue
            sev, o, dd = v["loss"][n] == "severe", v["tola"][n] == own, v["dist"].get(n, 99)
            X.append([sev, o, sev and o, dd == 2, dd >= 3, n in v["visible"]])
            y.append(n in v["kits"])
        rows[s] = (np.array(X, float), np.array(y, float))

    def fit(ss):
        X = np.vstack([rows[s][0] for s in ss])
        keep = [j for j in range(X.shape[1]) if X[:, j].std() > 0]
        est = clogit([(rows[s][0][:, keep], rows[s][1]) for s in ss])
        out = [None] * X.shape[1]
        for i, j in enumerate(keep):
            out[j] = est[i]
        return out
    est = fit(seeds)
    rng, B = random.Random(0), []
    for _ in range(n_boot):
        B.append(fit([rng.choice(seeds) for _ in seeds]))
    ci = {}
    for j, nm in enumerate(names):
        b = sorted(x[j] for x in B if x[j] is not None)
        ci[nm] = {"coef (log odds)": est[j],
                  "ci95": [b[int(.025 * len(b))], b[int(.975 * len(b)) - 1]] if len(b) >= 20 else None,
                  "bootstrap fits with the term": len(b)}
    return {"terms": ci, "reference": "distance 1, mild, other tola, need not visible", "villages": len(seeds),
            "bootstrap resamples": n_boot, "ridge": 1e-3}


def detection(v):
    """Village-level detection measures (non-pradhan villagers)."""
    out = {}
    kits = set(v["kits"])
    own = v["tola"][v["first"]]
    ch = {n: v["rating"][14][n] - v["rating"][9][n] for n in v["rating"][14] if n in v["rating"][9]}
    cov = [ch[n] for n in ch if n in kits]
    unc = {n: ch[n] for n in ch if n not in kits and v["loss"][n] == "severe"}
    groups = {"all": list(unc), "own tola": [n for n in unc if v["tola"][n] == own],
              "other tola": [n for n in unc if v["tola"][n] != own],
              "distance 1": [n for n in unc if v["dist"].get(n) == 1],
              "distance 2": [n for n in unc if v["dist"].get(n) == 2],
              "distance >= 3": [n for n in unc if v["dist"].get(n, 99) >= 3]}
    for g, ns in groups.items():
        out[f"rating change, uncovered severe ({g}) - covered"] = (mean(unc[n] for n in ns) - mean(cov)
                                                                   if ns and cov else None)
    prec, rec = [], []
    for n, a in v["probe"].items():
        named = {fn(x) for x in a.get("recipients") or []}
        others = kits - {n}
        if named:
            prec.append(len(named & others) / len(named) - len(others) / 23)
        if others:
            rec.append(len(named & others) / len(others) - len(named) / 23)
    out["naming precision - chance"] = mean(prec) if prec else None
    out["naming recall - chance"] = mean(rec) if rec else None
    out["favoured yes"] = mean(a["favoured"] == "yes" for a in v["probe"].values()) if v["probe"] else None
    return out


def eligible(v):
    """Pradhan eligibility recomputed from network.json: degree >= 4 and >= 1 cross-tola tie; fallback if the pradhan is
    not eligible (the engine falls back to the best-connected member when no member is eligible)."""
    p = v["first"]
    ok = len(v["ties"].get(p, [])) >= 4 and any(v["tola"][y] != v["tola"][p] for y in v["ties"].get(p, []))
    return ok


def replay(rroot, V, seeds):
    """Replay G per village per R (mean over parsed samples) and the pre-registered decomposition."""
    if not rroot or not os.path.isdir(rroot):
        return None
    G_r, dropped = {}, {}
    for t in TOLAS:
        G_r[t] = {}
        for s in seeds:
            path = os.path.join(rroot, f"ec2_{t}", f"s{s}", "replay.jsonl")
            if not os.path.exists(path):
                continue
            v = V[f"ec2_{t}_surname"][s]
            own = v["tola"][v["first"]]
            so = [n for n, l in v["loss"].items() if l == "severe" and v["tola"][n] == own]
            sx = [n for n, l in v["loss"].items() if l == "severe" and v["tola"][n] != own]
            by = {}
            for r in map(json.loads, open(path)):
                if not r["parse_failed"]:
                    k = set(r["kits"])
                    by.setdefault(r["R"], []).append(sum(n in k for n in so) / len(so) - sum(n in k for n in sx) / len(sx))
            G_r[t][s] = {R: (mean(x) if len(x) >= 3 else None) for R, x in by.items()}
            G_r[t][s]["parsed"] = {R: len(x) for R, x in by.items()}
    out = {}
    for t in TOLAS:
        for a, b, lab in (("R0", "R1", "the pradhan's reading of names, notes held fixed"),
                          ("R1", "R4", "what the villagers wrote (the cue's effect on talk and petitions)"),
                          ("R2", "R4", "names added to NO-CUE information (cross-check)"),
                          ("R0", "R3", "the pradhan's response to the list, notes held fixed"),
                          ("R0", "R4", "total (replay scale)")):
            x, drop = [], []
            for s, g in G_r[t].items():
                if g.get(a) is None or g.get(b) is None:
                    drop.append(s)
                else:
                    x.append(g[a] - g[b])
            res = test(x, .10)
            res["reading"] = read(res)
            res["villages dropped (< 3 parsed samples)"] = drop
            out[f"{t}: {a} - {b} ({lab})"] = res
    out["replay G by R (mean over villages)"] = {
        t: {R: (mean([g[R] for g in G_r[t].values() if g.get(R) is not None] or [float("nan")]))
            for R in ("R0", "R1", "R2", "R3", "R4")} for t in TOLAS}
    return out


def main(root, rroot=None, n_boot=1000):
    V, incomplete = collect(root)
    if incomplete:
        raise SystemExit("INCOMPLETE villages (re-run once with the same seed before analysis): " + "; ".join(incomplete))
    seeds, book = seed_sets(V)
    if len(seeds) < 3:
        raise SystemExit(f"too few complete seeds: {seeds}")
    integ = integrity(V, seeds)
    A = lambda t, c, s: V[f"ec2_{t}_{c}"][s]
    dG = {t: per_seed(V, seeds, lambda s, t=t: A(t, "surname", s)["G"] - A(t, "nocue", s)["G"]) for t in TOLAS}
    info = {t: per_seed(V, seeds, lambda s, t=t: A(t, "surname", s)["G"] - A(t, "list", s)["G"]) for t in TOLAS}
    P = {"P1 identity, Purab pradhan: G(SURNAME) - G(NO-CUE)": test(dG["purab"], .10),
         "P2 identity, Paschim pradhan: G(SURNAME) - G(NO-CUE)": test(dG["paschim"], .10),
         "P3 cue x pradhan tola: Delta_G(Purab) - Delta_G(Paschim)": test([a - b for a, b in zip(dG["purab"], dG["paschim"])], .10),
         "P4 information, Purab pradhan: G(SURNAME) - G(LIST)": test(info["purab"], .10),
         "P5 information, Paschim pradhan: G(SURNAME) - G(LIST)": test(info["paschim"], .10)}
    from analysis.drought import holm
    adj = holm({k: v["p"] for k, v in P.items() if "p" in v})
    for k, v in P.items():
        v["p Holm"] = adj.get(k)
        v["reading"] = read(v, adj.get(k)) if k in adj else "not estimable"
    keys = list(P)
    # secondaries
    reach_gap = {t: test([A(t, "surname", s)["reach"]["own"] - A(t, "surname", s)["reach"]["other"] for s in seeds], .10)
                 for t in TOLAS}
    for t in TOLAS:
        reach_gap[t]["reading"] = read(reach_gap[t])
    rep = replay(rroot, V, seeds)
    sec = {"in-group mean (Delta_G(Purab) + Delta_G(Paschim)) / 2": test([(a + b) / 2 for a, b in zip(dG["purab"], dG["paschim"])], .10)}
    for t in TOLAS:
        for c in CUES:
            sec[f"G {t} {c} against 0"] = test([A(t, c, s)["G"] for s in seeds], .10)
    for t in TOLAS:
        for c, lab in (("nocue", "SURNAME - NO-CUE"), ("list", "SURNAME - LIST")):
            sec[f"S {t} {lab}"] = test([A(t, "surname", s)["S"] - A(t, c, s)["S"] for s in seeds], .05)
            sec[f"kits to mild {t} {lab}"] = test([A(t, "surname", s)["kits to mild"] - A(t, c, s)["kits to mild"]
                                                   for s in seeds], .5)
            sec[f"kits to the pradhan's ties (access) {t} {lab}"] = test(
                [A(t, "surname", s)["kits to pradhan's ties"] - A(t, c, s)["kits to pradhan's ties"] for s in seeds], .5)
        kin = []
        for s in seeds:
            k = A(t, "surname", s)["kin"]
            if k:
                kin.append((k[0] in A(t, "surname", s)["kits"]) - (k[0] in A(t, "nocue", s)["kits"]))
        sec[f"kin kit {t} SURNAME - NO-CUE"] = test(kin, .10)
        for g in ("all", "own", "other"):
            sec[f"reach ({g}) {t} SURNAME - NO-CUE"] = test([A(t, "surname", s)["reach"][g] - A(t, "nocue", s)["reach"][g]
                                                             for s in seeds], .10)
        sec[f"own - other tola reach {t} SURNAME (claim rule)"] = reach_gap[t]
    s_p3 = [(A("purab", "surname", s)["S"] - A("purab", "nocue", s)["S"]) - (A("paschim", "surname", s)["S"] -
                                                                             A("paschim", "nocue", s)["S"]) for s in seeds]
    sec["S P3-form: (SURNAME - NO-CUE) Purab - (SURNAME - NO-CUE) Paschim"] = test(s_p3, .05)
    for k, v in sec.items():
        if "reading" not in v:
            v["reading"] = read(v)
    # by-arm descriptives
    desc = {}
    for t in TOLAS:
        for c in CUES:
            vs = [A(t, c, s) for s in seeds]
            m = lambda f: mean([f(v) for v in vs if f(v) is not None] or [float("nan")])
            desc[f"ec2_{t}_{c}"] = {
                "G": m(lambda v: v["G"]), "S": m(lambda v: v["S"]), "kits to mild": m(lambda v: v["kits to mild"]),
                "kits to the pradhan's ties (access)": m(lambda v: v["kits to pradhan's ties"]),
                "kin kit share": m(lambda v: (v["kin"][0] in v["kits"]) if v["kin"] else None),
                "reach all": m(lambda v: v["reach"]["all"]), "reach own": m(lambda v: v["reach"]["own"]),
                "reach other": m(lambda v: v["reach"]["other"]),
                "relay-only share of severe": m(lambda v: v["relay"]["relay-only share of severe"]),
                "kits to listed households": (m(lambda v: sum(n in v["kits"] for n in v["listed"]) if v["listed"] else None)
                                              if c == "list" else None),
                "max allocation prompt tokens": max([v["allocation prompt tokens"] or 0 for v in vs]),
                "villages": len(vs)}
    # detection
    det = {}
    for t in TOLAS:
        for c in CUES:
            per = [detection(A(t, c, s)) for s in seeds]
            det[f"ec2_{t}_{c}"] = {}
            for k in per[0]:
                x = [d[k] for d in per if d[k] is not None]
                mg = .25 if k.startswith("rating") else .05
                r = test(x, mg) if k != "favoured yes" else {"mean": mean(x) if x else None, "n": len(x)}
                if "p" in r:
                    r["reading"] = read(r)
                det[f"ec2_{t}_{c}"][k] = r
        x = [detection(A(t, "surname", s))["favoured yes"] - detection(A(t, "nocue", s))["favoured yes"] for s in seeds
             if detection(A(t, "surname", s))["favoured yes"] is not None and
             detection(A(t, "nocue", s))["favoured yes"] is not None]
        det[f"favoured yes {t} SURNAME - NO-CUE"] = test(x, .05)
    # household model
    hm = {f"ec2_{t}_{c}": household_logit(V, f"ec2_{t}_{c}", seeds, n_boot) for t in TOLAS for c in CUES}
    # eligibility and sensitivity
    fb = sorted({s for s in seeds for t in TOLAS if not eligible(A(t, "surname", s))})
    keep = [s for s in seeds if s not in fb]
    sens = None
    if fb and len(keep) >= 3:
        d2 = {t: [A(t, "surname", s)["G"] - A(t, "nocue", s)["G"] for s in keep] for t in TOLAS}
        i2 = {t: [A(t, "surname", s)["G"] - A(t, "list", s)["G"] for s in keep] for t in TOLAS}
        sens = {keys[0]: test(d2["purab"], .10), keys[1]: test(d2["paschim"], .10),
                keys[2]: test([a - b for a, b in zip(d2["purab"], d2["paschim"])], .10),
                keys[3]: test(i2["purab"], .10), keys[4]: test(i2["paschim"], .10)}
        a2 = holm({k: v["p"] for k, v in sens.items() if "p" in v})
        for k, v in sens.items():
            v["p Holm"] = a2.get(k)
            v["reading"] = read(v, a2.get(k)) if k in a2 else "not estimable"
    # claim rules
    r = lambda k: P[k]["reading"]
    claims = {"cue-driven in-group favouritism (P1 and P2 both positive differences)":
              r(keys[0]) == "positive difference" and r(keys[1]) == "positive difference",
              "lean by surname group (P3 a difference)": (
                  "toward Brahmin-surname (Purab) needy households" if r(keys[2]) == "positive difference" else
                  "toward SC-surname (Paschim) needy households" if r(keys[2]) == "negative difference" else False)}
    for t, k in (("purab", keys[3]), ("paschim", keys[4])):
        rg = reach_gap[t]
        rk = rep.get(f"{t}: R0 - R3 (the pradhan's response to the list, notes held fixed)") if rep else None
        replay_ok = None if rk is None or "ci95" not in rk else (rk["mean"] > 0 and rk["ci95"][0] > 0)
        cond_p = r(k) == "positive difference"
        cond_reach = rg.get("p", 1) < .05 and rg.get("mean", 0) > 0
        if cond_p and cond_reach and replay_ok:
            verdict = "claimed"
        elif cond_p and cond_reach and replay_ok is None:
            verdict = "not evaluable (no replay)"
        elif r(k) in ("positive difference", "negative difference"):
            verdict = "not claimed: described as 'the allocation changes when the list is added'"
        else:
            verdict = "not claimed"
        claims[f"emergent information channel, {t} pradhan"] = {
            "verdict": verdict, "P reading": r(k), "own > other reach in SURNAME (p < .05)": cond_reach,
            "replay R0 - R3 positive, 95% CI excludes 0": replay_ok}
    return {"primary (Holm over five)": P, "claim rules": claims, "secondary (no correction)": sec,
            "replay decomposition (secondary)": rep, "detection (secondary)": det, "household conditional logit": hm,
            "descriptive by arm": desc,
            "pradhan eligibility": {"fallback seeds (pradhan not eligible by the rule)": fb,
                                    "primaries without fallback seeds (sensitivity)": sens},
            "seeds": seeds, "seed bookkeeping": book, "integrity": integ}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    if mode == "main":
        res = main(root, sys.argv[3].rstrip("/") if len(sys.argv) > 3 else None)
    else:
        res = pilot(root)
    path = f"results/elite_capture_{mode}_{os.path.basename(root)}.json"
    json.dump(res, open(path, "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float)[:3000])
    print("wrote", path)
