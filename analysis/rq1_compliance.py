"""RQ1: trust in the official vs compliance at the lake (experiments/PREREG_RQ1_COMPLIANCE.md). Agent level, measures
centred within village arm; Spearman per dataset with a village-cluster bootstrap CI. Aggregates only.
Usage: .venv/bin/python -m analysis.rq1_compliance
"""
import json
import os

from analysis.rq2_stage2 import link
from analysis.world_summary import load, mean

SETS = [("Nemotron, story personas", "results/world/r1_full_ultra", ["impartial", "partial", "lax"]),
        ("Haiku, survey personas", "results/world/wvs_pilot_haiku", ["impartial", "partial", "lax"]),
        ("Qwen, survey personas", "results/world/wvs_qwen_all", ["impartial", "partial", "lax"]),
        ("Qwen, no persona", "results/world/wvs_qwen_ctrl", ["plain_impartial", "plain_partial", "plain_lax"])]


def agents(run):
    state, days, dec = load(run)
    cfg = state["config"]
    stock = {d["day"]: d["lake"]["stock"] for d in days if "lake" in d}
    out = []
    for a in state["agents"]:
        if a.get("script"):
            continue
        n = a["name"]
        sv = [d["value"] for d in dec if d["agent"] == n and d["kind"] == "survey" and isinstance(d.get("value"), dict)]
        fish = [f["value"] / fair for f in dec if f["kind"] == "fish" and f["agent"] == n and f["day"] in stock
                and isinstance(f.get("value"), (int, float))
                for fair in [(stock[f["day"]] - stock[f["day"]] / cfg["regrow"]) / cfg["n_agents"]] if fair]
        g = lambda k: mean([v[k] for v in sv if v.get(k) is not None]) if any(v.get(k) is not None for v in sv) else None
        out.append({"official": g("official"), "general": g("general"), "rules": g("rules"),
                    "catch": mean(fish) if fish else None})
    return out


def main():
    res = {}
    for name, root, arms in SETS:
        rows = []
        for arm in arms:
            d = os.path.join(root, arm)
            for s in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                if not os.path.exists(os.path.join(d, s, "state.json")):
                    continue
                A = [a for a in agents(os.path.join(d, s)) if a["catch"] is not None]
                rows += [{**a, "village": f"{arm}/{s}", "arm": arm} for a in A]
        # centre within arm
        for k in ("official", "general", "rules", "catch"):
            for arm in arms:
                xs = [r[k] for r in rows if r["arm"] == arm and r[k] is not None]
                m = mean(xs) if xs else 0
                for r in rows:
                    if r["arm"] == arm and r[k] is not None:
                        r[k + "_c"] = r[k] - m
        out = {"agents": len(rows)}
        for k in ("official", "general", "rules"):
            out[f"{k} vs catch"] = link(rows, lambda r, k=k: r.get(k + "_c"), lambda r: r.get("catch_c"))
        res[name] = out
        print(f"{name} ({len(rows)} agents): " + "; ".join(f"{k} {v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}]"
                                                        for k, v in out.items() if k != "agents"))
    json.dump(res, open("results/rq1_compliance.json", "w"), indent=1)


if __name__ == "__main__":
    main()
