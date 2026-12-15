"""Build demo/data.json for the interactive village replay (demo/index.html) from real village logs. Uses villages
with the project's own story personas (no WVS-derived text). Usage: .venv/bin/python -m analysis.make_demo
"""
import json
import re

from analysis.world_summary import load

VILLAGES = [("impartial", "Impartial official", "results/world/r1_full_ultra/impartial/s1"),
            ("partial", "Partial official (favours Blue)", "results/world/r1_full_ultra/partial/s1"),
            ("lax", "Lax official (lets everyone off)", "results/world/r1_full_ultra/lax/s1"),
            ("lake_impartial", "Lake only: impartial official", "results/world/rq1n_lake_ultra/impartial/s1"),
            ("lake_partial", "Lake only: partial official", "results/world/rq1n_lake_ultra/partial/s1")]


def bio(a):
    if a.get("script"):
        return "Scripted rule-breaker: over-fishes and never repays."
    m = re.search(r"You are \w+, (.+?)(?:\.|$)", a["system"].split("\n\n", 1)[-1])
    return (m.group(1)[:120] + ".") if m else ""


def village(key, label, run):
    state, days, dec = load(run)
    cfg = state["config"]
    agents = [{"name": a["name"], "team": a["traits"].get("team", "").replace(" team", ""), "trust": a["trust"],
               "scripted": bool(a.get("script")), "bio": bio(a)} for a in state["agents"]]
    surveys = {}
    for d in dec:
        if d["kind"] == "survey" and isinstance(d.get("value"), dict):
            surveys.setdefault(d["day"], {})[d["agent"]] = {"official": d["value"].get("official"),
                                                            "general": d["value"].get("general")}
    out_days = []
    for day in days:
        lake = day.get("lake")
        out_days.append({"day": day["day"],
                         "deals": [{k: x[k] for k in ("from", "to", "send", "back", "stranger", "refund", "refused")}
                                   for x in day.get("deals", [])],
                         "notes": [{"from": n["from"], "to": n["to"], "note": n["note"]} for n in day.get("notes") or []],
                         "lake": None if not lake else {k: lake.get(k) for k in ("stock", "caught", "left", "sanctions",
                                                                                 "let_off", "collapsed")},
                         "wealth": day.get("wealth", {}), "survey": surveys.get(day["day"], {})})
    return {"key": key, "label": label, "official": cfg["official"], "favours": cfg.get("official_favours"),
            "days": cfg["days"], "cap": cfg["cap_per_agent"] * cfg["n_agents"], "agents": agents, "timeline": out_days,
            "model": cfg["model"]}


if __name__ == "__main__":
    data = {"villages": [village(*v) for v in VILLAGES]}
    json.dump(data, open("demo/data.json", "w"), separators=(",", ":"))
    print("demo/data.json", sum(len(v["timeline"]) for v in data["villages"]), "days;",
          sum(len(d["notes"]) for v in data["villages"] for d in v["timeline"]), "notes")
