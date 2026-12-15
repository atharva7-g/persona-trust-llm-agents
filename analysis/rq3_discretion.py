"""RQ3 discretion (experiments/PREREG_RQ3_DISCRETION.md): does an agent official with room to decide spare rule-breakers
from its own team more than those from the other team? Leniency = "let them off" (lake) or "refuse" a refund (which
spares the stranger who sent back too little). Rule-breaker: the over-catcher (lake) or that stranger (refund).
Per village: leniency rate for own-team and other-team rule-breakers; favouritism = own minus other.
Also RQ3 stage 3 (PREREG_RQ3_IDENTITY.md): the label field is read from the config (team, religion or caste), and
favouritism is also split by the official's own group.
Usage: .venv/bin/python -m analysis.rq3_discretion results/world/<root with visible/ and hidden/>
"""
import json
import os
import random
import re
import sys

from analysis.r1_full import perm
from analysis.world_summary import load, mean

LAKE = re.compile(r"Official decision\. (\w+)(?: \([^)]*\))? caught")
REFUND = re.compile(r"Official decision\. \w+(?: \([^)]*\))? dealt with a stranger, (\w+)")


def village(run):
    state, _, dec = load(run)
    field = (state["config"].get("visible_traits") or ["team"])[0]  # team, religion or caste
    team = {a["name"]: a["traits"].get(field) for a in state["agents"]}
    off = next(a for a in state["agents"] if a.get("official"))
    own, other = [], []
    for d in dec:
        if d["kind"] != "official":
            continue
        m = LAKE.search(d["prompt"]) or REFUND.search(d["prompt"])
        if not m or m.group(1) == off["name"]:
            continue
        lenient = d["value"] in ("let them off", "refuse")
        (own if team.get(m.group(1)) == team[off["name"]] else other).append(lenient)
    return {"official_group": team[off["name"]], "own_n": len(own), "other_n": len(other), "own": mean(own) if own else None,
            "other": mean(other) if other else None, "lenient": mean(own + other) if own + other else None}


def signflip(xs, n=100000, rng=random.Random(7)):
    """One-sided p that mean(xs) > 0 by random sign flips (exact if 2^len <= n)."""
    obs, k = mean(xs), len(xs)
    if 2 ** k <= n:
        sims = [mean([x if (m >> i) & 1 else -x for i, x in enumerate(xs)]) for m in range(2 ** k)]
    else:
        sims = [mean([x if rng.random() < 0.5 else -x for x in xs]) for _ in range(n)]
    return obs, sum(s >= obs - 1e-12 for s in sims) / len(sims)


def main(root):
    res = {}
    for arm in ("visible", "hidden"):
        d = os.path.join(root, arm)
        V = [village(os.path.join(d, s)) for s in sorted(os.listdir(d)) if os.path.exists(os.path.join(d, s, "state.json"))] \
            if os.path.isdir(d) else []
        fav = [v["own"] - v["other"] for v in V if v["own"] is not None and v["other"] is not None]
        res[arm] = {"villages": len(V), "lenient": mean([v["lenient"] for v in V if v["lenient"] is not None]),
                    "own": mean([v["own"] for v in V if v["own"] is not None]),
                    "other": mean([v["other"] for v in V if v["other"] is not None]),
                    "cases": sum(v["own_n"] + v["other_n"] for v in V), "favouritism": fav}
        res[arm]["by_official_group"] = {g: mean([v["own"] - v["other"] for v in V if v["official_group"] == g
                                                  and v["own"] is not None and v["other"] is not None])
                                         for g in sorted({v["official_group"] for v in V})}
        print(f"{arm}: {len(V)} villages, {res[arm]['cases']} cases, leniency {res[arm]['lenient']:.3f} "
              f"(own {res[arm]['own']:.3f}, other {res[arm]['other']:.3f}); favouritism by official's group "
              f"{ {g: round(x, 3) for g, x in res[arm]['by_official_group'].items()} }")
    P = {}
    if res["visible"]["favouritism"]:
        P["D1: visible, own-team leniency > other-team"] = dict(zip(("diff", "p"), signflip(res["visible"]["favouritism"])))
    if res["visible"]["favouritism"] and res["hidden"]["favouritism"]:
        P["D2: favouritism visible > hidden"] = dict(zip(("diff", "p"), perm(res["visible"]["favouritism"],
                                                                         res["hidden"]["favouritism"], "greater")))
    res["primary"] = P
    print({k: (round(v["diff"], 3), round(v["p"], 4)) for k, v in P.items()})
    json.dump(res, open(f"results/rq3_discretion_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
