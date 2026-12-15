"""RQ1 re-analysis of existing villages (exploratory, not pre-registered; queue items 2 and 3).
(a) Favoured vs other team under a partial official: trust in the official (last survey), village level.
(b) Spillover: does a partial or lax official also lower general trust and the share of trades with strangers?
Aggregates only. Usage: .venv/bin/python -m analysis.rq1_spillover
"""
import json
import os

from analysis.r1_full import perm, village
from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean

SETS = [("Nemotron, story personas", "results/world/r1_full_ultra", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
        ("Haiku, survey personas", "results/world/wvs_pilot_haiku", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
        ("Qwen, survey personas", "results/world/wvs_qwen_all", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
        ("Qwen, no persona", "results/world/wvs_qwen_ctrl", {"impartial": "plain_impartial", "partial": "plain_partial", "lax": "plain_lax"}),
        ("Qwen, new wording", "results/world/wvs_qwen_wording", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
        ("Qwen, record of official", "results/world/wvs_qwen_digest", {"impartial": "impartial", "partial": "partial", "lax": "lax"})]


def runs(d):
    return [os.path.join(d, s) for s in sorted(os.listdir(d)) if os.path.exists(os.path.join(d, s, "state.json"))] \
        if os.path.isdir(d) else []


def stranger_share(run):
    _, days, _ = load(run)
    deals = [x for day in days for x in day.get("deals", [])]
    return mean([x["stranger"] for x in deals]) if deals else None


def main():
    res = {}
    for name, root, arms in SETS:
        V = {arm: [{**village(r), "stranger": stranger_share(r)} for r in runs(os.path.join(root, folder))]
             for arm, folder in arms.items()}
        if not V["partial"]:
            continue
        out = {}
        fav = [v["official_fav"] - v["official_oth"] for v in V["partial"]
               if v["official_fav"] is not None and v["official_oth"] is not None]
        out["partial: favoured minus other team, trust in official"] = dict(zip(("diff", "p"), signflip(fav))) | {"n": len(fav)}
        for k in ("general", "stranger"):
            for b in ("partial", "lax"):
                a_, b_ = [v[k] for v in V["impartial"] if v[k] is not None], [v[k] for v in V[b] if v[k] is not None]
                if a_ and b_:
                    out[f"impartial > {b}, {k}"] = dict(zip(("diff", "p"), perm(a_, b_, "greater")))
        out["means"] = {arm: {k: mean([v[k] for v in vs if v[k] is not None]) for k in ("official", "general", "stranger")}
                        for arm, vs in V.items() if vs}
        res[name] = out
        print(f"\n{name}: n = {', '.join(f'{a} {len(v)}' for a, v in V.items())}")
        for k, v in out.items():
            if k == "means":
                for arm, m in v.items():
                    print(f"  {arm:9s} official {m['official']:.2f} | general {m['general']:.2f} | stranger share {m['stranger']:.3f}")
            else:
                print(f"  {k}: {v['diff']:+.3f}, p {v['p']:.3f}")
    json.dump(res, open("results/rq1_spillover.json", "w"), indent=1)
    print("\naggregates -> results/rq1_spillover.json")


if __name__ == "__main__":
    main()
