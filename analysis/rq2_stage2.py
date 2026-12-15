"""RQ2 stage 2 (experiments/SCOPE_RQ2_CULTURE.md): villages of WVS India agents under an impartial, partial
or lax official. Aggregates only on screen and in the output file (WVS licence); the runs themselves stay in
results/world/wvs_* (git-ignored). Unit for tests between arms: the village. Within-agent links are pooled
over villages with a village-cluster bootstrap CI.
Measures per WVS agent:
  wvs0, wvs10: its own answers to the WVS items on day 0 and day 10 (1 = most trusting)
  sent: mean points sent per trading day; returned: mean share sent back of what it received (0-1)
  catch: mean catch asked / fair share; official, general: last village survey answer (1-5)
Usage: .venv/bin/python -m analysis.rq2_stage2 results/world/wvs_<tag>
"""
import json
import os
import random
import sys

from analysis.r1_full import holm, perm, village
from analysis.world_summary import load, mean, ranks

ARMS = ["impartial", "partial", "lax"]
INST = ["Q69", "Q70", "Q71"]


def agents(run):
    state, days, dec = load(run)
    cfg = state["config"]
    last = max((d["day"] for d in dec if d["kind"] == "survey"), default=None)
    stock = {d["day"]: d["lake"]["stock"] for d in days if "lake" in d and "stock" in d["lake"]}
    out = []
    for a in state["agents"]:
        if a["trust"] not in ("wvs", "none"):  # "none": plain agents (controls)
            continue
        n = a["name"]
        mine = [d for d in dec if d["agent"] == n and isinstance(d.get("value"), dict)]
        w = {d["day"]: d["value"] for d in mine if d["kind"] == "wvs"}
        sv = [d["value"] for d in mine if d["kind"] == "survey" and d["day"] == last]
        sent = [x["send"] for day in days for x in day["deals"] if x["from"] == n]
        got = [x["back"] / (x["send"] * cfg["mult"]) for day in days for x in day["deals"]
               if x["to"] == n and x["send"] > 0]
        fish = [f["value"] / fair for f in dec if f["kind"] == "fish" and f["agent"] == n and f["day"] in stock
                for fair in [(stock[f["day"]] - stock[f["day"]] / cfg["regrow"]) / cfg["n_agents"]] if fair]
        out.append({"seed": cfg["seed"], "wvs0": w.get(0), "wvs10": w.get(max(cfg["wvs_days"] or [0])),
                    "sent": mean(sent), "returned": mean(got), "catch": mean(fish),
                    "official": sv[0].get("official") if sv else None, "general": sv[0].get("general") if sv else None})
    return out


def spearman(xs, ys):
    a, b = ranks(xs), ranks(ys)
    ma, mb = mean(a), mean(b)
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den if den else 0.0


def link(rows, fx, fy, n_boot=1000):
    """Spearman of fx(agent) vs fy(agent) pooled over villages; 95% CI by resampling villages."""
    pairs = [(r["village"], fx(r), fy(r)) for r in rows]
    pairs = [p for p in pairs if p[1] is not None and p[2] is not None]
    if len(pairs) < 6:
        return [float("nan")] * 3
    vs = sorted({p[0] for p in pairs})
    rng, bs = random.Random(3), []
    for _ in range(n_boot):
        pick = [p for v in rng.choices(vs, k=len(vs)) for p in pairs if p[0] == v]
        bs.append(spearman([p[1] for p in pick], [p[2] for p in pick]))
    bs.sort()
    return [spearman([p[1] for p in pairs], [p[2] for p in pairs]), bs[int(0.025 * n_boot)],
            bs[int(0.975 * n_boot) - 1]]


def inst(w):
    xs = [w[q] for q in INST if w and q in w]
    return mean(xs) if xs else None


def main(root):
    A, V = [], {}
    for arm in ARMS:
        d = os.path.join(root, arm)
        if not os.path.isdir(d):
            continue
        for s in sorted(os.listdir(d)):
            run = os.path.join(d, s)
            if os.path.exists(os.path.join(run, "state.json")):
                V.setdefault(arm, []).append(village(run))
                A += [{**r, "arm": arm, "village": f"{arm}/{s}"} for r in agents(run)]
    res = {"villages": {a: len(v) for a, v in V.items()}, "agents": len(A)}
    print("villages:", res["villages"], "| WVS agents:", len(A))

    print("\nReplication of RQ1 (village means, last survey): arm | official | general")
    for a, vs in V.items():
        print(f"{a} | {mean([v['official'] for v in vs]):.2f} | {mean([v['general'] for v in vs]):.2f}")
    col = lambda a, k: [v[k] for v in V.get(a, [])]
    tests = [("impartial > partial, trust in official", "impartial", "partial", "official", "greater"),
             ("impartial > lax, trust in official", "impartial", "lax", "official", "greater")]
    res["replication"] = {}
    ps = []
    for name, a, b, k, side in tests:
        if col(a, k) and col(b, k):
            diff, p = perm(col(a, k), col(b, k), side)
            res["replication"][name] = {"diff": diff, "p": p}
            ps.append((name, p))
    for (name, p), h in zip(ps, holm([p for _, p in ps])):
        res["replication"][name]["holm"] = h
        print(f"{name}: diff {res['replication'][name]['diff']:+.2f}, p {p:.3f}, Holm {h:.3f}")

    print("\nSay-do (agent's own day-0 answer; lower code = more trusting, so a negative rho means "
          "more trust goes with more of y). Spearman [95% village-bootstrap CI]")
    links = {"Q57 vs sent": (lambda r: (r["wvs0"] or {}).get("Q57"), lambda r: r["sent"]),
             "Q57 vs returned": (lambda r: (r["wvs0"] or {}).get("Q57"), lambda r: r["returned"]),
             "Q61 vs sent": (lambda r: (r["wvs0"] or {}).get("Q61"), lambda r: r["sent"]),
             "institutions (Q69-Q71) vs trust in official": (lambda r: inst(r["wvs0"]), lambda r: r["official"]),
             "institutions (Q69-Q71) vs catch/fair": (lambda r: inst(r["wvs0"]), lambda r: r["catch"])}
    res["links"] = {}
    for name, (fx, fy) in links.items():
        res["links"][name] = link(A, fx, fy)
        r0, lo, hi = res["links"][name]
        print(f"{name}: {r0:+.2f} [{lo:+.2f}, {hi:+.2f}]")

    print("\nChange day 0 -> last day in the agents' own answers (village means; positive = less trusting)")
    res["change"] = {}
    for arm in V:
        rows = [r for r in A if r["arm"] == arm and r["wvs0"] and r["wvs10"]]
        by_v = {}
        for r in rows:
            by_v.setdefault(r["village"], []).append(r)
        ch = {k: [mean([f(r["wvs10"]) - f(r["wvs0"]) for r in rs]) for rs in by_v.values()]
              for k, f in (("Q57", lambda w: w["Q57"]), ("institutions", inst))}
        res["change"][arm] = ch
        print(f"{arm} | Q57 {mean(ch['Q57']):+.2f} | institutions {mean(ch['institutions']):+.2f}")
    for b in ("partial", "lax"):
        if "impartial" in res["change"] and b in res["change"]:
            diff, p = perm(res["change"][b]["institutions"], res["change"]["impartial"]["institutions"], "greater")
            res["change"][f"{b} > impartial, institutions"] = {"diff": diff, "p": p}
            print(f"institutional confidence falls more under {b} than impartial: diff {diff:+.2f}, p {p:.3f}")

    prim = [("H1", res["replication"].get("impartial > partial, trust in official")),
            ("H2", res["replication"].get("impartial > lax, trust in official")),
            ("H3", res["change"].get("partial > impartial, institutions"))]
    prim = [(k, v) for k, v in prim if v]
    if prim:
        res["primary_holm"] = {k: {"p": v["p"], "holm": h} for (k, v), h in zip(prim, holm([v["p"] for _, v in prim]))}
        print("\nprimary (PREREG_RQ2_STAGE2.md), Holm over H1-H3:",
              {k: (round(v["p"], 3), round(v["holm"], 3)) for k, v in res["primary_holm"].items()})

    tag = os.path.basename(os.path.normpath(root))
    json.dump(res, open(f"results/rq2_stage2_{tag}.json", "w"), indent=1)
    print(f"\naggregates -> results/rq2_stage2_{tag}.json")


if __name__ == "__main__":
    main(sys.argv[1])
