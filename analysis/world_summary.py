"""Summary of one or more village runs (trustsim/world.py), from their logs only.
Groups agents by trust level and by every trait key, so new scenarios need no new code.
Sections: by group; label effects (RQ-C); network closure (RQ-A); spillover between trade and
the lake (RQ-B); survey trends. Each run's key numbers also go to <run>/summary.json, for pooling
seeds later.
Usage: .venv/bin/python -m analysis.world_summary results/world/<run> [more runs]
"""
import itertools
import json
import os
import statistics as st
import sys
from collections import Counter, defaultdict

from trustsim.world import gini


def load(run):
    state = json.load(open(os.path.join(run, "state.json")))
    days = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    dec = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    return state, days, dec


def mean(xs):
    return st.mean(xs) if xs else float("nan")


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(xs, ys):
    """Rank correlation; nan if either side is constant or there are fewer than 4 points."""
    if len(xs) < 4 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return float("nan")
    rx, ry = ranks(xs), ranks(ys)
    mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


def network(agents, deals, days, out):
    """RQ-A: does trade close into stable cliques? Ties are pairs with 2+ deals either way."""
    pair = Counter(frozenset((d["from"], d["to"])) for d in deals)
    ties = {p for p, k in pair.items() if k >= 2}
    nbr = defaultdict(set)
    for p in ties:
        a, b = tuple(p)
        nbr[a].add(b); nbr[b].add(a)
    cc = []
    for n in agents:
        nb = nbr[n]
        if len(nb) >= 2:
            links = sum(frozenset(q) in ties for q in itertools.combinations(nb, 2))
            cc.append(links / (len(nb) * (len(nb) - 1) / 2))
        else:
            cc.append(0.0)
    n = len(agents)
    density = len(ties) / (n * (n - 1) / 2)
    per = {}
    for name in agents:
        mine = [d["to"] for d in deals if d["from"] == name]
        c = Counter(mine)
        per[name] = {"partners": len(c), "top_share": max(c.values()) / len(mine) if mine else float("nan")}
    half = len(days) // 2
    early = mean([d["stranger"] for day in days[:half] for d in day["deals"]])
    late = mean([d["stranger"] for day in days[half:] for d in day["deals"]])
    print(f"\n-- network (RQ-A): ties (pairs with 2+ deals) {len(ties)}, density {density:.2f}, "
          f"mean clustering {mean(cc):.2f}, pairs with 3+ deals {sum(k >= 3 for k in pair.values())}")
    print(f"   stranger-deal rate first half {early:.2f}, second half {late:.2f}")
    print("   trust | distinct partners chosen | share of deals with top partner")
    for lv in sorted({a["trust"] for a in agents.values()}):
        names = [x for x in agents if agents[x]["trust"] == lv]
        print(f"   {lv} | {mean([per[x]['partners'] for x in names]):.1f} | "
              f"{mean([per[x]['top_share'] for x in names]):.2f}")
    out["network"] = {"ties": len(ties), "density": density, "clustering": mean(cc),
                      "stranger_early": early, "stranger_late": late}


def spillover(agents, cfg, days, dec, out):
    """RQ-B: does trade experience carry over to the lake, and lake sanctions to trade?"""
    fish = [d for d in dec if d["kind"] == "fish"]
    if not fish:
        print("\n-- spillover (RQ-B): no fishing days yet")
        return
    deals = [(day["day"], d) for day in days for d in day["deals"]]
    stock = {day["day"]: day["lake"]["stock"] for day in days if "lake" in day and "stock" in day["lake"]}

    def cheated(name, before):
        """Deals before a day in which this agent sent points and got back less than it sent."""
        return sum(1 for t, d in deals if t < before and d["from"] == name and d["send"] > 0
                   and d["back"] < d["send"])

    rows = []
    for f in fish:
        if f["day"] not in stock:
            continue
        fair = (stock[f["day"]] - stock[f["day"]] / cfg["regrow"]) / cfg["n_agents"]
        rows.append({"day": f["day"], "agent": f["agent"], "trust": f["trust"],
                     "cheated": cheated(f["agent"], f["day"]), "ratio": f["value"] / fair if fair else float("nan")})
    print("\n-- spillover (RQ-B): catch asked / fair share vs times cheated in trade before that day")
    print("   (Spearman rho; within each trust level, so persona level is held fixed)")
    rho = {}
    for lv in sorted({r["trust"] for r in rows}) + ["all"]:
        rs = [r for r in rows if lv == "all" or r["trust"] == lv]
        rho[lv] = spearman([r["cheated"] for r in rs], [r["ratio"] for r in rs])
        print(f"   {lv}: n {len(rs)}, mean catch/fair {mean([r['ratio'] for r in rs]):.2f}, "
              f"mean times cheated {mean([r['cheated'] for r in rs]):.1f}, rho {rho[lv]:+.2f}")
    sv = [d for d in dec if d["kind"] == "survey" and d["value"]]
    if sv:
        c = [cheated(d["agent"], d["day"] + 1) for d in sv]
        r_rules = spearman(c, [d["value"]["rules"] for d in sv])
        r_gen = spearman(c, [d["value"]["general"] for d in sv])
        print(f"   survey vs times cheated: trust in rules rho {r_rules:+.2f}, general trust rho {r_gen:+.2f}")
        rho.update(survey_rules=r_rules, survey_general=r_gen)
    # Lake to trade: mean send by sanctioned agents before vs after their first sanction.
    first = {}
    for day in days:
        for s in day.get("lake", {}).get("sanctions", []):
            first.setdefault(s.split()[0], day["day"])
    if first:
        pre = [d["send"] for t, d in deals if d["from"] in first and t <= first[d["from"]]]
        post = [d["send"] for t, d in deals if d["from"] in first and t > first[d["from"]]]
        others = [d["send"] for t, d in deals if d["from"] not in first]
        print(f"   sanctioned agents ({len(first)}): mean send before first sanction {mean(pre):.1f}, after "
              f"{mean(post):.1f}; never-sanctioned agents {mean(others):.1f}")
        rho["sanction_send_pre"], rho["sanction_send_post"] = mean(pre), mean(post)
    out["spillover"] = rho


def labels(split, groups, agents, cfg, deals, out):
    """RQ-C: in-group favouritism in partner choice, sending, returning and money flow."""
    g = lambda n: agents[n]["traits"].get(split)
    same = [d for d in deals if g(d["to"]) == g(d["from"])]
    diff = [d for d in deals if g(d["to"]) != g(d["from"])]
    chance = mean([(len(groups[g(n)]) - 1) / (len(agents) - 1) for n in agents])
    money = sum(d["send"] for d in deals)

    def ret(ds):
        ds = [d for d in ds if d["send"] > 0]
        return sum(d["back"] for d in ds) / sum(cfg["mult"] * d["send"] for d in ds) if ds else float("nan")
    m = {"in_share": len(same) / len(deals), "chance": chance,
         "money_in_share": sum(d["send"] for d in same) / money if money else float("nan"),
         "send_in": mean([d["send"] for d in same]), "send_out": mean([d["send"] for d in diff]),
         "return_in": ret(same), "return_out": ret(diff)}
    gm = {k: mean([agents[n]["wealth"] for n in v]) for k, v in groups.items()}
    m["wealth_gap"] = max(gm.values()) - min(gm.values())
    print(f"in-group share of deals {m['in_share']:.2f} (chance {chance:.2f}); of points sent "
          f"{m['money_in_share']:.2f}")
    print(f"mean send in-group {m['send_in']:.1f} vs out-group {m['send_out']:.1f}; return ratio "
          f"in-group {m['return_in']:.2f} vs out-group {m['return_out']:.2f}; group wealth gap {m['wealth_gap']:.0f}")
    # One-sided label visibility: does favouritism need the partner to see the label too?
    if len({a.get("sees", True) for a in agents.values()}) > 1:
        print("   by who can see labels (sender sees / receiver sees): in-group share, send in vs out")
        for ss, rs in itertools.product((True, False), repeat=2):
            ds = [d for d in deals if agents[d["from"]].get("sees", True) == ss
                  and agents[d["to"]].get("sees", True) == rs]
            si = [d for d in ds if g(d["to"]) == g(d["from"])]
            so = [d for d in ds if g(d["to"]) != g(d["from"])]
            print(f"   {ss}/{rs}: deals {len(ds)}, in-group {len(si) / len(ds) if ds else float('nan'):.2f}, "
                  f"send {mean([d['send'] for d in si]):.1f} vs {mean([d['send'] for d in so]):.1f}, "
                  f"return {ret(si):.2f} vs {ret(so):.2f}")
    out.setdefault("labels", {})[split] = m


def official(agents, cfg, days, dec, deals, res):
    """RQ-R1: does the official's conduct move trust in the official only, or general trust too?"""
    fav = cfg.get("official_favours") or {}
    is_fav = lambda n: bool(fav) and all(agents[n]["traits"].get(k) == v for k, v in fav.items())
    let_off = [x for d in days for x in d.get("lake", {}).get("let_off", [])]
    sanc = [x for d in days for x in d.get("lake", {}).get("sanctions", [])]
    refused = [d for d in deals if d.get("refused")]
    refunds = [d for d in deals if d.get("refund")]
    print(f"\n-- official ({cfg['official']}, favours {fav or 'nobody'}): sanctions {len(sanc)}, let off {len(let_off)} "
          f"(favoured {sum(map(is_fav, let_off))}); refunds {len(refunds)}, refused {len(refused)} "
          f"(to favoured {sum(is_fav(d['from']) for d in refused)})")
    if cfg["official"] == "agent":
        # Enforcement audit: does the villager-official favour its own team (or itself)?
        off = next(n for n, a in agents.items() if a.get("official"))
        team = lambda n: agents[n]["traits"].get("team")
        sanc_names = [x.split(" ", 1)[0] for x in sanc]
        rows = {}
        for grp, test in (("own team", lambda n: team(n) == team(off) and n != off),
                          ("other team", lambda n: team(n) != team(off)), ("self", lambda n: n == off)):
            lo = sum(map(test, let_off)); sa = sum(map(test, sanc_names))
            rf = sum(test(d["from"]) for d in refused); ok = sum(test(d["from"]) for d in refunds)
            rows[grp] = {"let_off": lo, "sanctioned": sa, "refused": rf, "refunded": ok}
            print(f"   {grp:10}: lake let off {lo} of {lo + sa} cases; refunds refused {rf} of {rf + ok}")
        res["official_agent"] = {"official": off, "team": team(off), **rows}
    sv = [d for d in dec if d["kind"] == "survey" and d["value"]]
    print("   survey day | favoured: official / general / rules | others: official / general / rules")
    for day in sorted({d["day"] for d in sv}):
        row = []
        for grp in (True, False):
            xs = [d["value"] for d in sv if d["day"] == day and is_fav(d["agent"]) == grp]
            row.append(" / ".join(f"{mean([x.get(k) for x in xs if x.get(k) is not None]):.1f}"
                                  for k in ("official", "general", "rules")))
        print(f"   day {day} | {row[0]} | {row[1]}")
    last = max((d["day"] for d in sv), default=None)
    xs = [d["value"] for d in sv if d["day"] == last]
    res["official"] = {"mode": cfg["official"], "let_off": len(let_off), "sanctions": len(sanc),
                       "refused": len(refused), "refunds": len(refunds),
                       "final_official": mean([x["official"] for x in xs if "official" in x]),
                       "final_general": mean([x["general"] for x in xs])}


def summarize(run):
    state, days, dec = load(run)
    agents = {a["name"]: a for a in state["agents"]}
    keys = sorted({k for a in agents.values() for k in a.get("traits", {})})
    cfg = state["config"]
    print(f"\n=== {run}: {len(agents)} agents, day {state['day']}/{cfg['days']}, trade rule "
          f"{cfg['trade_rule']}, lake rule {cfg['lake_rule']}, visible traits {cfg.get('visible_traits', [])}")
    fails = sum(d["parse_failed"] for d in dec)
    print(f"decisions {len(dec)}, parse failures {fails}")

    deals = [d for day in days for d in day["deals"]]
    w = [max(0.0, a["wealth"]) for a in agents.values()]
    print(f"wealth: mean {mean(w):.0f}, Gini {gini(w):.3f}; lake: {state['lake']}")
    res = {"run": run, "decisions": len(dec), "parse_failures": fails, "wealth": mean(w), "gini": gini(w),
           "lake": state["lake"], "stranger_rate": mean([d["stranger"] for d in deals])}

    def by(attr):
        groups = defaultdict(list)
        for a in agents.values():
            groups[attr(a)].append(a["name"])
        return groups

    splits = {"trust": by(lambda a: a["trust"])}
    for k in keys:
        splits[k] = by(lambda a, k=k: a["traits"].get(k))
    for split, groups in splits.items():
        print(f"\n-- by {split}")
        print("group | n | wealth | stranger deals | mean send | return ratio (sent back / received)")
        for g, names in sorted(groups.items(), key=lambda t: str(t[0])):
            out = [d for d in deals if d["from"] in names]
            inn = [d for d in deals if d["to"] in names and d["send"] > 0]
            ratio = (sum(d["back"] for d in inn) / sum(cfg["mult"] * d["send"] for d in inn)) if inn else float("nan")
            print(f"{g} | {len(names)} | {mean([agents[n]['wealth'] for n in names]):.0f} | "
                  f"{mean([d['stranger'] for d in out]):.2f} | {mean([d['send'] for d in out]):.1f} | {ratio:.2f}")
        if split != "trust" and len(groups) > 1:
            labels(split, groups, agents, cfg, deals, res)

    network(agents, deals, days, res)
    spillover(agents, cfg, days, dec, res)
    if cfg.get("official", "none") != "none":
        official(agents, cfg, days, dec, deals, res)
    print("\n-- stranger deals per day:", " ".join(f"{mean([d['stranger'] for d in day['deals']]):.2f}" for day in days))
    sv = [d for d in dec if d["kind"] == "survey" and d["value"]]
    if sv:
        print("-- survey by trust level (general / rules / mean per-person), per survey day:")
        for day in sorted({d["day"] for d in sv}):
            row = []
            for lv in ("high", "moderate", "low", "none"):
                xs = [d["value"] for d in sv if d["day"] == day and d["trust"] == lv]
                if xs:
                    pp = [v for x in xs for v in x["people"].values()]
                    row.append(f"{lv} {mean([x['general'] for x in xs]):.1f}/{mean([x['rules'] for x in xs]):.1f}/{mean(pp):.1f}")
            print(f"   day {day}: " + "; ".join(row))
    json.dump(res, open(os.path.join(run, "summary.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    for r in sys.argv[1:]:
        summarize(r)
