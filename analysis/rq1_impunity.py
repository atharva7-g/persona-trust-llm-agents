"""RQ1 impunity under a partial official (experiments/PREREG_RQ1_IMPUNITY.md): favoured-team minus other-team catch /
fair share, persona agents, fishing days after the first. Placebo: impartial villages, the team favoured by seed parity.
Usage: .venv/bin/python -m analysis.rq1_impunity
"""
import json
import os

from analysis.rq3_discretion import signflip
from analysis.world_summary import load, mean

SETS = [("Nemotron, story personas", "results/world/r1_full_ultra", "partial", "impartial"),
        ("Haiku, survey personas", "results/world/wvs_pilot_haiku", "partial", "impartial"),
        ("Qwen, survey personas", "results/world/wvs_qwen_all", "partial", "impartial"),
        ("Qwen, no persona", "results/world/wvs_qwen_ctrl", "plain_partial", "plain_impartial"),
        ("Qwen, new wording", "results/world/wvs_qwen_wording", "partial", "impartial"),
        ("Qwen, record of official", "results/world/wvs_qwen_digest", "partial", "impartial")]


def gap(run):
    state, days, dec = load(run)
    cfg = state["config"]
    fav = (cfg.get("official_favours") or {}).get("team") or ("Blue team" if cfg["seed"] % 2 else "Green team")
    team = {a["name"]: a["traits"].get("team") for a in state["agents"] if not a.get("script")}
    stock = {d["day"]: d["lake"]["stock"] for d in days if "lake" in d}
    first = min(stock) if stock else None
    by = {True: [], False: []}
    for f in dec:
        if f["kind"] == "fish" and f["agent"] in team and f["day"] in stock and f["day"] != first \
                and isinstance(f.get("value"), (int, float)):
            fair = (stock[f["day"]] - stock[f["day"]] / cfg["regrow"]) / cfg["n_agents"]
            if fair:
                by[team[f["agent"]] == fav].append(f["value"] / fair)
    return mean(by[True]) - mean(by[False]) if by[True] and by[False] else None


def main():
    res, pooled = {}, {"partial": [], "impartial": []}
    for name, root, p_arm, i_arm in SETS:
        out = {}
        for label, arm in (("partial", p_arm), ("impartial (placebo)", i_arm)):
            d = os.path.join(root, arm)
            g = [x for x in (gap(os.path.join(d, s)) for s in sorted(os.listdir(d))
                             if os.path.exists(os.path.join(d, s, "state.json"))) if x is not None] if os.path.isdir(d) else []
            if g:
                out[label] = dict(zip(("gap", "p"), signflip(g))) | {"n": len(g)}
                if name.startswith("Qwen"):
                    pooled["partial" if label == "partial" else "impartial"] += g
        res[name] = out
        print(name, {k: (round(v["gap"], 3), round(v["p"], 3), v["n"]) for k, v in out.items()})
    res["Qwen pooled"] = {k: dict(zip(("gap", "p"), signflip(v))) | {"n": len(v)} for k, v in pooled.items() if v}
    print("Qwen pooled", {k: (round(v["gap"], 3), round(v["p"], 4), v["n"]) for k, v in res["Qwen pooled"].items()})
    json.dump(res, open("results/rq1_impunity.json", "w"), indent=1)


if __name__ == "__main__":
    main()
