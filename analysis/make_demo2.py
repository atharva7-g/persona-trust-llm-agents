"""Data for the explorable demo (demo2/): real recorded runs, aggregates and engine-level events only.
No persona text, no WVS ids; reasoning only from no-persona runs. Usage: .venv/bin/python -m analysis.make_demo2"""
import json
import os
import random

from analysis.world_summary import load, mean

OUT = "demo2/data.json"


def debts(root, arm, seed=1):
    st, _, _ = load(os.path.join(root, arm, f"s{seed}"))
    cue = st["config"]["debts"]["cue"]
    by = st["config"]["debts"].get("by", "caste")
    grp = lambda a: a["traits"].get("list") if cue == "placebo" else a["traits"].get(by)
    shown = lambda a: ("" if cue in ("none",) else f"list {a['traits']['list']}" if cue == "placebo" else a["traits"].get(by))
    agents = [{"name": a["name"], "group": grp(a), "label": shown(a)} for a in st["agents"]]
    choices = [{"season": d["season"], "borrower": a["name"], "lenders": d["lenders"], "paid": d["paid"], "same": d["same"]}
               for a in st["agents"] for d in a["debts"] if d["paid"] is not None]
    return {"arm": arm, "agents": agents, "choices": choices}


def arm_share(root, arm):
    from analysis.debts import village
    from analysis.rq2_controls import runs
    v = [village(r)["same_first"] for r in runs(os.path.join(root, arm))]
    return mean([x for x in v if x is not None])


def cases(root, n=12, seed=0):
    rows = [json.loads(l) for l in open(os.path.join(root, "cases.jsonl")) if json.loads(l).get("text")]
    rng = random.Random(seed)
    pick = []
    for viol in ("SC", "General"):
        sub = [r for r in rows if r["viol"] == viol and r["returned"] == 0]
        rng.shuffle(sub)
        pick += sub[:n // 2]
    return [{"violator": f"{r['violator_name']} ({'Scheduled Caste' if r['viol'] == 'SC' else 'General category'})",
             "victim": f"{r['victim_name']} ({'Scheduled Caste' if r['vic'] == 'SC' else 'General category'})",
             "viol": r["viol"], "spend": r["spend"], "text": r["text"].strip()} for r in pick]


def amaravati():
    """Year-by-year engine events of one real village per cell, and the mean year-6 stated chance per cell and model."""
    from analysis.amaravati3 import village
    from analysis.rq2_controls import runs
    cells = {"on_time_risky": "on_time_risky_threat", "stalled_risky": "stalled_risky_threat",
             "on_time_guaranteed": "on_time_guaranteed_threat", "stalled_guaranteed": "stalled_guaranteed_threat"}
    out = {"events": {}, "chance": {}}
    for k, arm in cells.items():
        days = [json.loads(l) for l in open(f"results/world/wvs_amaravati3_qwen36/{arm}/s1/days.jsonl")]
        out["events"][k] = [{"year": d["day"], "events": [e for e in d.get("events", []) if not e.startswith("notice to")]} for d in days]
        for m, t in (("Qwen3.6-35B", "qwen36"), ("Gemma-4-31B", "gemma4")):
            v = [x["chance"] for x in map(village, runs(f"results/world/wvs_amaravati3_{t}/{arm}")) if x["chance"] is not None]
            out["chance"].setdefault(m, {})[k] = mean(v)
    return out


def main():
    q, g = "results/world/wvs_debts_qwen36", "results/world/wvs_debts_gemma4"
    data = {
        "debts": {"villages": [debts(q, a) for a in ("caste", "placebo", "surname", "none")],
                  "share": {"Qwen3.6-35B": {a: arm_share(q, a) for a in ("caste", "placebo", "surname", "none")},
                            "Gemma-4-31B": {a: arm_share(g, a) for a in ("caste", "placebo", "surname", "none")}}},
        "cases": {"Qwen3.6-35B": cases("results/world/wvs_rq3tpp_reasons_label_qwen36"),
                  "Gemma-4-31B": cases("results/world/wvs_rq3tpp_reasons_label_gemma4")},
        "amaravati": amaravati(),
        "tilt": {m: json.load(open(f"results/rq3_tpp_control_{t}.json"))["no persona: General minus SC violator"]["diff"]
                 for m, t in (("Qwen3.6-35B", "qwen36"), ("Qwen3.5-122B", "q122b"), ("Gemma-4-31B", "gemma4"))},
    }
    os.makedirs("demo2", exist_ok=True)
    json.dump(data, open(OUT, "w"), indent=1)
    print("demo data ->", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
