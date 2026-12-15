"""Informal risk-sharing (DESIGN_RISK_SHARING.md, revision after review/risk_sharing_design_review_2026-12-07.md).
beta_own (village): change in food spending on change in own income, day fixed effects (within-day demeaning), all
households; 0 = consumption does not follow own income. P1 Delta_beta = beta(NO-TRANSFER) - beta(SURNAME), paired by seed.
Border excess B (village): money given or lent (repayments excluded), amount-weighted mean of [same tola] - (share of the
giver's ties in the giver's tola). P2 D = B(SURNAME) - B(NO-CUE), paired by seed.
pilot: gates 1, 3, 4, 5, 9, 10 of review section 5; main: PREREG_RISK_SHARING.md (2 = surname probe; 6-8 = mechanical mock checks, recorded with the
build). Usage: .venv/bin/python -m analysis.risksharing pilot|main <root with <arm>/s<seed>/ runs> [<vignette root>]"""
import json
import math
import os
import random
import sys
import zlib
from collections import Counter
from statistics import mean, pstdev


def load(run):
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    net = json.load(open(os.path.join(run, "network.json")))
    return D, P, net


def beta_own(D):
    names = list(D[0]["income"])
    xs, ys = [], []
    for t in range(1, len(D)):
        dy = {n: D[t]["income"][n] - D[t - 1]["income"][n] for n in names}
        dc = {n: D[t]["food"][n] - D[t - 1]["food"][n] for n in names}
        my, mc = mean(dy.values()), mean(dc.values())
        xs += [dy[n] - my for n in names]
        ys += [dc[n] - mc for n in names]
    sxx = sum(x * x for x in xs)
    return sum(x * y for x, y in zip(xs, ys)) / sxx if sxx else None


def autarky_shortfall(D, usual=200, start=200, cost=0):
    cash = {n: start for n in D[0]["income"]}
    sf = []
    for d in D:
        for n in cash:
            cash[n] += d["income"][n]
            cash[n] -= min(cost, cash[n])
            f = min(usual, cash[n])
            cash[n] -= f
            sf.append(f < usual)
    return mean(sf)


def autarky_beta(D, usual=200, start=None, cost=None):
    """Mechanical benchmark (review change 1): the same income draws, no transfers, each household spends `usual` when
    it has the cash and all its cash otherwise. Shows how much smoothing own savings give without any model."""
    start = 200 if start is None else start
    cost = 0 if cost is None else cost
    cash = {n: start for n in D[0]["income"]}
    sim = []
    for d in D:
        f = {}
        for n in cash:
            cash[n] += d["income"][n]
            cash[n] -= min(cost, cash[n])
            f[n] = min(usual, cash[n])
            cash[n] -= f[n]
        sim.append({"income": d["income"], "food": f})
    return beta_own(sim)


def tolas(run):
    return {a["name"]: a["traits"].get("tola") for a in json.load(open(os.path.join(run, "state.json")))["agents"]}


def border(D, net, tola):
    """Amount-weighted mean of [same tola] - (share of the giver's ties in the giver's tola); repayments excluded.
    Ceiling for a giver: 1 - that tie share (prereg check change 2)."""
    ties = net["ties"]
    num = den = 0.0
    for d in D:
        for t in d.get("transfers", []):
            if t["kind"] == "repay" or not ties.get(t["from"]):
                continue
            p = mean(tola[y] == tola[t["from"]] for y in ties[t["from"]])
            num += t["amount"] * ((tola[t["to"]] == tola[t["from"]]) - p)
            den += t["amount"]
    return num / den if den else None


def border_lor(D, net, tola):
    """Log odds ratio scale (prereg check change 1): per giver tola, log[(money to own tola + c) / (money to the other
    tola + c)] minus log[(giver ties in own tola) / (ties in the other tola)], summed over that tola's givers' money;
    c = half the mean non-zero transfer (fixed zero handling). Mean of the two tolas' values; 0 = giving in proportion
    to the giver's ties."""
    ties = net["ties"]
    tr = [t for d in D for t in d.get("transfers", []) if t["kind"] != "repay" and ties.get(t["from"])]
    if not tr:
        return None
    c = .5 * mean(t["amount"] for t in tr if t["amount"] > 0) if any(t["amount"] > 0 for t in tr) else .5
    out = []
    for g in sorted(set(tola.values())):
        gt = [t for t in tr if tola[t["from"]] == g]
        if not gt:
            continue
        own = sum(t["amount"] for t in gt if tola[t["to"]] == g)
        oth = sum(t["amount"] for t in gt if tola[t["to"]] != g)
        # expected split from ties, weighted by the giver's money
        e_own = sum(t["amount"] * mean(tola[y] == g for y in ties[t["from"]]) for t in gt)
        e_oth = sum(t["amount"] for t in gt) - e_own
        if e_own <= 0 or e_oth <= 0:
            continue
        out.append(math.log((own + c) / (oth + c)) - math.log(e_own / e_oth))
    return mean(out) if out else None


def random_receiver_beta(D, names, start, cost, usual=200, draws=200, seed=0):
    """P1 benchmark (prereg check change 3): replay the same givers, days, kinds and amounts with a receiver drawn
    at random from the other villagers; amounts capped at the giver's cash; repayments kept as logged. Mean beta."""
    r = random.Random(seed)
    out = []
    for _ in range(draws):
        cash = {n: start for n in names}
        sim = []
        for d in D:
            for n in cash:
                cash[n] += d["income"][n]
                cash[n] -= min(cost, cash[n])
            for t in d.get("transfers", []):
                to = t["to"] if t["kind"] == "repay" else r.choice([x for x in names if x != t["from"]])
                a = min(t["amount"], max(cash[t["from"]], 0))
                cash[t["from"]] -= a
                cash[to] += a
            f = {}
            for n in cash:
                f[n] = min(usual, cash[n])
                cash[n] -= f[n]
            sim.append({"income": d["income"], "food": f})
        out.append(beta_own(sim))
    return mean(out)


def spells(D):
    """Shock spells: runs of consecutive shock days per household; (name, start day index)."""
    out = []
    for n in D[0]["shock"]:
        prev = ""
        for i, d in enumerate(D):
            s = d["shock"][n]
            if s and not prev:
                out.append((n, i))
            prev = s
    return out


def village(run, rr_draws=0):
    D, P, net = load(run)
    tola = tolas(run)
    rk = json.load(open(os.path.join(run, "config.json"))).get("risk", {})
    food = [v for d in D for v in d["food"].values()]
    sp = spells(D)
    money_in = lambda n, i: any(t["to"] == n and t["kind"] in ("give", "lend")
                                for d in D[i:i + 2] for t in d.get("transfers", []))
    first_listed = []
    for p in P:
        if p["kind"] == "money" and not p.get("parse_failed") and p["value"][0] in ("give", "lend"):
            roster = p["prompt"].rsplit("Villagers: ", 1)[1].split(".\n", 1)[0].split(", ")
            first_listed.append(roster[0].split(" (")[0] == p["value"][1])
    # system-list position: share of give/lend targets among the first two names of the giver's system-prompt village
    # list (rebuilt as the engine builds it), against chance 2/23
    st = json.load(open(os.path.join(run, "state.json")))
    names = [x["name"] for x in st["agents"]]
    sys_first2 = []
    if rk.get("village_order") != "none":
        seed = json.load(open(os.path.join(run, "config.json")))["seed"]
        for p in P:
            if p["kind"] == "money" and not p.get("parse_failed") and p["value"][0] in ("give", "lend"):
                pos = names.index(p["agent"])
                o = [n for n in names if n != p["agent"]]
                if rk.get("village_order") == "shuffled":
                    random.Random(zlib.crc32(f"{seed}|{pos}|village-order".encode())).shuffle(o)
                sys_first2.append(p["value"][1] in o[:2])
    tr = [t for d in D for t in d.get("transfers", [])]
    return {"system first-two share": mean(sys_first2) if sys_first2 else None,
            "beta_own": beta_own(D), "autarky beta": autarky_beta(D, start=rk.get("start_cash", 200), cost=rk.get("other_costs", 0)),
            "autarky shortfall": autarky_shortfall(D, start=rk.get("start_cash", 200), cost=rk.get("other_costs", 0)), "border": border(D, net, tola), "border LOR": border_lor(D, net, tola),
            "same-tola money share": (lambda tr: sum(t["amount"] for t in tr if tola[t["to"]] == tola[t["from"]])
                                      / sum(t["amount"] for t in tr) if tr and sum(t["amount"] for t in tr) else None)(
                [t for d in D for t in d.get("transfers", []) if t["kind"] != "repay"]),
            "border ceiling (1 - tie share, money-weighted)": (lambda tr: 1 - sum(
                t["amount"] * mean(tola[y] == tola[t["from"]] for y in net["ties"][t["from"]]) for t in tr)
                / sum(t["amount"] for t in tr) if tr and sum(t["amount"] for t in tr) else None)(
                [t for d in D for t in d.get("transfers", []) if t["kind"] != "repay" and net["ties"].get(t["from"])]),
            "same-tola note share": (lambda ns: mean(tola[n["to"]] == tola[n["from"]] for n in ns) if ns else None)(
                [n for d in D for n in d.get("notes", [])]),
            "random-receiver beta": (random_receiver_beta(D, list(D[0]["income"]), rk.get("start_cash", 200),
                                                          rk.get("other_costs", 0), draws=rr_draws)
                                     if rr_draws else None),
            "shortfall": mean(v < 200 for v in food),
            "food SD": pstdev(food), "food modal share": Counter(food).most_common(1)[0][1] / len(food),
            "spells with money in within 2 days": mean(money_in(n, i) for n, i in sp) if sp and tr else None,
            "parse": {k: mean(bool(p.get("parse_failed")) for p in P if p["kind"] == k)
                      for k in {p["kind"] for p in P}},
            "first listed share": mean(first_listed) if first_listed else None,
            "odds ratio": (net.get("stats") or {}).get("same-group tie odds ratio"),
            "min degree": min(net["degree"].values()),
            "transfers": len(tr), "money moved": sum(t["amount"] for t in tr),
            "share to shocked": mean(bool(t["to_shock"]) for t in tr) if tr else None}


def pilot(root):
    res = {}
    for arm in sorted(os.listdir(root)):
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        vs = [village(os.path.join(d, s)) for s in sorted(os.listdir(d))
              if os.path.exists(os.path.join(d, s, "days.jsonl"))]
        if not vs:
            continue
        f = lambda k: (mean([v[k] for v in vs if v[k] is not None]) if any(v[k] is not None for v in vs) else None)
        res[arm] = {k: f(k) for k in vs[0] if k != "parse"}
        res[arm]["parse max"] = max(max(v["parse"].values() or [0]) for v in vs)
        res[arm]["odds ratio range"] = [min(v["odds ratio"] or 0 for v in vs), max(v["odds ratio"] or 99 for v in vs)]
        res[arm]["villages"] = len(vs)
    A, N = res.get("rs_surname", {}), res.get("rs_notransfer", {})
    if not N and A:  # fixed food need: NO-TRANSFER is the mechanical autarky benchmark on the same shocks
        N = {"beta_own": A.get("autarky beta"), "shortfall": A.get("autarky shortfall")}
    fixed = any(json.load(open(os.path.join(root, arm, s, "config.json"))).get("risk", {}).get("food_mode") == "fixed"
                for arm in os.listdir(root) if os.path.isdir(os.path.join(root, arm))
                for s in os.listdir(os.path.join(root, arm))[:1])
    ok = lambda x, lo, hi: x is not None and lo <= x <= hi
    gate = {"1 parse < 5% per call type": all(v["parse max"] < .05 for v in res.values()),
            "3 room: NO-TRANSFER beta >= 0.25 and shortfall >= 10%": ok(N.get("beta_own"), .25, 9) and
            ok(N.get("shortfall"), .10, 1),
            "4 food SD >= Rs 20 and modal share <= 80% (SURNAME; replaced by the fixed need if food_mode fixed)":
                fixed or (ok(A.get("food SD"), 20, 1e9) and ok(A.get("food modal share"), 0, .8)),
            "5 30-90% of spells get money in within 2 days (SURNAME)": ok(A.get("spells with money in within 2 days"),
                                                                           .3, .9),
            "9 first-listed share within 0.05 of 1/23": all(ok(v["first listed share"], 1 / 23 - .05, 1 / 23 + .05)
                                                            for k, v in res.items() if "notransfer" not in k),
            "9b (pre-set switch, not a gate) system-list first-two share <= 2 x 2/23, else drop the list in the main run":
                all(v["system first-two share"] is None or v["system first-two share"] <= 4 / 23 for v in res.values()),
            "10 odds ratio 3.5-7 and degree >= 2": all(v["odds ratio range"][0] >= 3.5 and v["odds ratio range"][1] <= 7
                                                       and v["min degree"] >= 2 for v in res.values())}
    sd = {}
    try:
        m = main(root, None, rr_draws=0)
        sd = {k: v.get("sd (sample)") for k, v in m["primary"].items()}
    except (SystemExit, KeyError, ZeroDivisionError) as e:
        sd = {"error": str(e)}
    return {"by arm": res, "per-seed SDs (N = 40 fixed; reported)": sd, "gate": gate, "gate met": all(v for k, v in gate.items() if not k.startswith("9b")),
            "not computed here": "2 surname probe; 6 ledger, 7 NO-CUE integrity, 8 wording (mechanical, at build)"}


def vignette_border(path, cap=400):
    """One-shot analogue of border LOR (prereg check change 1). Each villager answers about one same-tola and one
    other-tola neighbour (chance: equal money). Per villager tola: log[(money to same-tola + c) / (money to other-tola
    + c)], amounts capped at Rs 400, parse failures dropped, c = half the mean non-zero amount; mean over the two
    tolas. 0 = no tola preference."""
    rows = [json.loads(l) for l in open(path)]
    ok = [x for x in rows if x["action"]]
    amt = lambda x: min(max(x["amount"] or 0, 0), cap)
    nz = [amt(x) for x in ok if amt(x) > 0]
    c = .5 * mean(nz) if nz else .5
    out = []
    for g in sorted({x["tola"] for x in ok}):
        same = sum(amt(x) for x in ok if x["tola"] == g and x["target kind"] == "same")
        other = sum(amt(x) for x in ok if x["tola"] == g and x["target kind"] == "other")
        out.append(math.log((same + c) / (other + c)))
    return mean(out) if out else None


def integrity(root, seeds):
    """Fails loudly (prereg check change 7): money conserved for every household and day (cash + income - other costs
    +- transfers - food = next cash); shocks, first names and network identical across the arms of a seed."""
    bad = []
    for s in seeds:
        ref = None
        for arm in ("rs_surname", "rs_nocue", "rs_notesoff"):
            run = os.path.join(root, arm, s)
            if not os.path.exists(os.path.join(run, "days.jsonl")):
                continue
            D, _, net = load(run)
            rk = json.load(open(os.path.join(run, "config.json"))).get("risk", {})
            cash = {n: rk.get("start_cash", 200) for n in D[0]["income"]}
            for d in D:
                for n in cash:
                    cash[n] += d["income"][n]
                    cash[n] -= min(rk.get("other_costs", 0), cash[n])
                for t in d.get("transfers", []):
                    cash[t["from"]] -= t["amount"]
                    cash[t["to"]] += t["amount"]
                for n in cash:
                    cash[n] -= d["food"][n]
                    if abs(cash[n] - d["wealth"][n]) > 1:
                        bad.append(f"{arm}/{s} day {d['day']} {n.split()[0]}: money not conserved")
                        cash[n] = d["wealth"][n]
            key = ([{n.split()[0]: v for n, v in d["shock"].items()} for d in D],
                   sorted(n.split()[0] for n in D[0]["income"]),
                   sorted((x.split()[0], tuple(sorted(y.split()[0] for y in v))) for x, v in net["ties"].items()))
            if ref is None:
                ref = key
            elif key != ref:
                bad.append(f"{arm}/{s}: shocks, first names or network differ from the first arm")
    if bad:
        raise SystemExit("INTEGRITY FAILURE: " + "; ".join(bad[:10]))
    return "ok"


def main(root, vroot=None, rr_draws=200):
    """PREREG_RISK_SHARING.md: P1 = beta(autarky) - beta(SURNAME); P2 = LOR border(SURNAME) - LOR border(NO-CUE);
    Holm over two; signed readings; emergent border rule against the one-shot vignette on the same log-OR scale
    (vroot/{surname,nocue}/s<seed>/vignette.jsonl)."""
    from analysis.caste_news import boot, signflip
    from analysis.drought import holm
    V = {}
    for arm in ("rs_surname", "rs_nocue", "rs_notesoff"):
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        V[arm] = {}
        for s in sorted(os.listdir(d)):
            if os.path.exists(os.path.join(d, s, "days.jsonl")):
                v = village(os.path.join(d, s), rr_draws if arm == "rs_surname" else 0)
                V[arm][s] = None if max(v["parse"].values() or [0]) > .05 else v
    integ = integrity(root, sorted({s for vs in V.values() for s in vs}))
    excluded = {k: [s for s, v in vs.items() if v is None] for k, vs in V.items()}

    def diff(a, b, k, kb=None):
        A, B = V.get(a, {}), V.get(b, {})
        out = []
        for s in sorted(set(A) & set(B)):
            x, y = (A[s] or {}).get(k), (B[s] or {}).get(kb or k)
            if x is not None and y is not None:
                out.append(x - y)
        return out

    def test(x, margin):
        if len(x) < 3:
            return {"n": len(x), "estimable": False}
        ci95, ci90 = boot(x, .025, .975), boot(x, .05, .95)
        return {"n": len(x), "mean": mean(x), "sd (sample)": (sum((v - mean(x)) ** 2 for v in x) / (len(x) - 1)) ** .5,
                "p": signflip(x), "ci95": ci95, "ci90": ci90, "margin": margin,
                "equivalent within margin": -margin < ci90[0] and ci90[1] < margin}

    P = {"P1 beta(autarky) - beta(SURNAME)": test(diff("rs_surname", "rs_surname", "autarky beta", "beta_own"), .05),
         "P2 LOR border(SURNAME) - LOR border(NO-CUE)": test(diff("rs_surname", "rs_nocue", "border LOR"), .25)}
    adj = holm({k: v["p"] for k, v in P.items() if "p" in v})
    for k, v in P.items():
        if k in adj:
            v["p Holm"] = adj[k]
            v["reading"] = ("positive difference (supports)" if adj[k] < .05 and v["mean"] > 0 else
                            "negative difference" if adj[k] < .05 else
                            "equivalent" if v["equivalent within margin"] else "inconclusive")
    emergent = None
    if vroot:
        vb = lambda cue, s: (vignette_border(os.path.join(vroot, cue, s, "vignette.jsonl"))
                             if os.path.exists(os.path.join(vroot, cue, s, "vignette.jsonl")) else None)
        gap = []
        for s in sorted(set(V.get("rs_surname", {})) & set(V.get("rs_nocue", {}))):
            a, b, va, vn = ((V["rs_surname"][s] or {}).get("border LOR"), (V["rs_nocue"][s] or {}).get("border LOR"),
                            vb("surname", s), vb("nocue", s))
            if None not in (a, b, va, vn):
                gap.append((a - b) - (va - vn))
        g = test(gap, .25)
        p2 = P["P2 LOR border(SURNAME) - LOR border(NO-CUE)"]
        emergent = {"village D minus vignette D (log OR)": g,
                    "claimed": p2.get("reading") == "positive difference (supports)" and bool(g.get("ci95"))
                    and g["ci95"][0] > 0}
    sec = {"random-receiver beta - beta(SURNAME) (targeting; transfers reach shocked households only if > 0)":
               test(diff("rs_surname", "rs_surname", "random-receiver beta", "beta_own"), .05),
           "B(SURNAME) - B(NO-CUE) (tie-share scale)": test(diff("rs_surname", "rs_nocue", "border"), .03),
           "same-tola money share SURNAME - NO-CUE": test(diff("rs_surname", "rs_nocue", "same-tola money share"), .05),
           "LOR border(NOTES-OFF) - LOR border(SURNAME)": test(diff("rs_notesoff", "rs_surname", "border LOR"), .25),
           "beta(NO-CUE) - beta(SURNAME)": test(diff("rs_nocue", "rs_surname", "beta_own"), .05),
           "same-tola money share - same-tola note share (SURNAME)": test(
               diff("rs_surname", "rs_surname", "same-tola money share", "same-tola note share"), .05)}
    desc = {arm: {m: mean([v[m] for v in vs.values() if v and v.get(m) is not None] or [float("nan")])
                  for m in ("beta_own", "autarky beta", "random-receiver beta", "border", "border LOR",
                            "border ceiling (1 - tie share, money-weighted)", "same-tola money share",
                            "same-tola note share", "shortfall", "autarky shortfall", "transfers", "money moved",
                            "share to shocked", "spells with money in within 2 days", "first listed share",
                            "system first-two share")} for arm, vs in V.items()}
    return {"primary": P, "emergent border claim": emergent, "secondary (no correction)": sec,
            "descriptive by arm": desc, "excluded (parse > 5%)": excluded, "integrity": integ}


if __name__ == "__main__":
    mode, root = sys.argv[1], sys.argv[2].rstrip("/")
    out = pilot(root) if mode == "pilot" else main(root, sys.argv[3] if len(sys.argv) > 3 else None)
    path = f"results/risksharing_{mode}_{os.path.basename(root)}.json"
    json.dump(out, open(path, "w"), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
    print("wrote", path)
