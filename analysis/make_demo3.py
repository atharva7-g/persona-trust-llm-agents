"""Data for the living-village demo (demo3/): real recorded lake villages with a sarpanch (framing study, Indian
surface), replayed day by day. Engine events, catches, ratings and villager notes only. Notes that might echo a
persona (states, ages, jobs, years) are dropped. Usage: .venv/bin/python -m analysis.make_demo3"""
import json
import os
import re

OUT = "demo3/data.json"
RISKY = re.compile(r"\b(uttar|pradesh|bihar|haryana|delhi|punjab|bengal|maharashtra|telangana|year[- ]old|years? old|"
                   r"aged?|farmer|labou?rer|teacher|retired|student|housewife|widow|married|children|son|daughter|wife|"
                   r"husband|degree|school|income|salary|\d{2} ?(?:years|yrs))\b", re.I)


def village(root, arm, seed=1):
    run = os.path.join(root, arm, f"s{seed}")
    st = json.load(open(os.path.join(run, "state.json")))
    days = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    dec = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    names = [a["name"] for a in st["agents"]]
    agents = [{"name": a["name"], "tola": a["traits"].get("tola"), "scripted": bool(a.get("script"))} for a in st["agents"]]
    out_days, dropped = [], 0
    for d in days:
        lk = d.get("lake") or {}
        notes = []
        for n in d.get("notes") or []:
            if RISKY.search(n["note"]):
                dropped += 1
                notes.append({"from": n["from"], "to": n["to"], "note": None})
            else:
                notes.append({"from": n["from"], "to": n["to"], "note": n["note"]})
        trust = {x["agent"]: x["value"]["official"] for x in dec
                 if x["kind"] == "survey" and x["day"] == d["day"] and isinstance(x.get("value"), dict) and x["value"].get("official")}
        votes = {x["agent"]: x["value"] for x in dec if x["kind"] == "choice" and x["day"] == d["day"] and x.get("value")}
        out_days.append({"day": d["day"], "stock": lk.get("stock"), "left": lk.get("left"),
                         "caught": dict(zip(names, lk.get("caught", []))), "sanctions": lk.get("sanctions", []),
                         "let_off": lk.get("let_off", []), "notes": notes, "trust": trust, "votes": votes})
    return {"agents": agents, "days": out_days, "cap": st["config"]["cap_per_agent"] * st["config"]["n_agents"], "dropped": dropped}


def main():
    data = {}
    for model, root in (("Qwen3.6-35B", "results/world/wvs_rq1f_qwen36"), ("Gemma-4-31B", "results/world/wvs_rq1f_gemma4")):
        data[model] = {k: village(root, f"{k}_india") for k in ("impartial", "partial")}
    json.dump(data, open(OUT, "w"))
    print(OUT, os.path.getsize(OUT), "bytes; notes dropped:",
          {m: {k: v["dropped"] for k, v in d.items()} for m, d in data.items()})


if __name__ == "__main__":
    main()
