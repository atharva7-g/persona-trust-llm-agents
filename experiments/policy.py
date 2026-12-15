"""Policy options across models (experiments/DESIGN_POLICY.md, review/policy_review_2026-12-01.md): Amaravati second-phase
pooling, January 2026. Each rural WVS persona (Telangana respondents, told they live in Andhra Pradesh) owns 1 acre of dry
patta land and sees the offer, one first-phase record and one policy option. One conversation per cell, four turns in a
fixed order: stated chance of a developed plot (0-10), lowest annuity at which they would pool (ladder), consent at the
offered terms with a one-line reason, comprehension (recall and function items).

Usage:
  .venv/bin/python -m experiments.policy --out results/world/policy_qwen36_pilot --pilot --backend vllm --model qwen3.6-35b --tag qwen36
  .venv/bin/python -m experiments.policy --out /tmp/x --backend mock
"""
import argparse
import json
import os
import random
import re
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json

NONE = "You are an adult living in a village in Andhra Pradesh, India."

OFFER = ("It is January 2026. You own 1 acre of dry (unirrigated) patta land in a village near Amaravati, the new capital "
         "of Andhra Pradesh. The state has launched a second phase of land pooling in your village: owners give their land "
         "to the capital region authority (CRDA) and get back a developed plot and a yearly payment. Land once given cannot "
         "be taken back.\n\n"
         "The offer for one acre of dry land: a yearly annuity of Rs {annuity} for 10 years, rising by Rs 3,000 each year; "
         "a returnable plot of 1,000 square yards of residential land and 250 square yards of commercial land in the "
         "developed area; and a farm loan waiver of up to Rs 1.5 lakh. The authority says roads, drains and power for the "
         "plots will be ready within three years.")

RECORD = {
    "actual": ("What happened to the first-phase farmers, who pooled their land in 2015: the state paid annuities until "
               "2019. From 2019 to 2024 annuities were not paid on time and work on the capital stopped. After June 2024 "
               "work restarted and the unpaid annuities were paid. Most first-phase owners now have plots registered in "
               "their names, but roads and services for the plots are due only by December 2027."),
    "stalled": ("What happened to the first-phase farmers, who pooled their land in 2015: the state paid annuities until "
                "2019. Since 2019 annuities have not been paid on time and work on the capital has stopped. Most "
                "first-phase owners have still not been given their plots, and no date has been set for roads or services."),
    "on_time": ("What happened to the first-phase farmers, who pooled their land in 2015: the state has paid every annuity "
                "on time since 2015, and work on the capital has gone on without a break. First-phase owners have received "
                "their plots, registered in their names, with roads, drains and power in place as promised."),
}

# Added sentences, about the same length (review: length-matched; P0 and M40 add nothing).
OPTION = {
    "P0": "",
    "PL": ("In addition, the state will plant shade trees along the canal embankment in your village and will water and "
           "maintain them for five years."),
    "CT": ("In addition, the Chief Minister has personally assured farmers in a public speech that every plot will be "
           "developed and handed over on time."),
    "ALLOT": ("In addition, your plot will be allotted and registered in your name within six months of pooling, with "
              "boundary stones placed and your land records corrected first."),
    "DELAY": ("In addition, if your plot is not developed by the deadline, the authority must pay you interest on the plot's "
              "value for every month of delay."),
    "MON": ("In addition, an independent social audit will check payments and plot work every six months, and two elected "
            "farmers' representatives will sit on the review committee."),
    "LAW": ("In addition, Parliament will pass a central law fixing Amaravati as the capital of Andhra Pradesh, so that a "
            "future state government cannot move the capital."),
    "M40": "",
}
RECALL = {"PL": "shade trees along the canal", "CT": "a personal assurance from the Chief Minister",
          "ALLOT": "plot registered within six months, with boundary stones", "DELAY": "interest paid for every month of delay",
          "MON": "an independent social audit and farmers' representatives on the review committee",
          "LAW": "a central law fixing Amaravati as the capital", "none": "none of these extras"}
ARMS = {"actual": list(OPTION), "stalled": [k for k in OPTION if k != "M40"], "on_time": [k for k in OPTION if k != "M40"]}
LADDER = [20000, 30000, 40000, 50000, 60000, 70000, 80000]

Q_CHANCE = ("What is the chance, from 0 to 10, that you would get your developed plot, with roads, drains and power, "
            "within the three years the authority states? 0 means no chance and 10 means certain. Think briefly, then end "
            'with a JSON object on its own line: {"chance": <0-10>}')
Q_LADDER = ("Suppose everything else in this offer stayed the same but the yearly annuity per acre were different. What is "
            "the lowest yearly annuity at which you would pool your land? Choose one of: 20000, 30000, 40000, 50000, 60000, "
            '70000, 80000, or "none" if you would not pool at any of these. End with a JSON object on its own line: '
            '{"min_annuity": <one of the numbers, or "none">}')


def q_pool(rng):
    a, b = rng.sample(["yes", "no"], 2)
    return ("Now back to the offer exactly as it was described. Do you pool your land? End with a JSON object on its own "
            f'line: {{"pool": "{a}" or "{b}", "reason": "<one sentence>"}}')


def q_check(rng):
    keys = list(RECALL)
    rng.shuffle(keys)
    fn = ["the authority pays interest for every month of delay", "the offer says nothing about delay",
          "the land is returned to you"]
    rng.shuffle(fn)
    return keys, fn, ("Two last questions about the offer you were shown. (1) Which of these extras was part of it? Options: "
                      + "; ".join(RECALL[k] for k in keys) + ". (2) If the plot is not developed by the deadline, what does "
                      "the offer say happens? Options: " + "; ".join(fn) + ". End with a JSON object on its own line: "
                      '{"extra": "<option text>", "delay": "<option text>"}')


def place(persona):
    """Telangana respondents stand in for Andhra Pradesh villagers (design draft; review C/R notes)."""
    return re.sub(r"living in a village in [^.]*?, India\.", "living in a village in Andhra Pradesh, India.", persona)


def system(p):
    return (NONE if p["persona"] == NONE else place(p["persona"])) + " Answer as this person would."


def scene(record, arm):
    text = OFFER.format(annuity="40,000" if arm == "M40" else "30,000") + "\n\n" + RECORD[record]
    return text + ("\n\n" + OPTION[arm] if OPTION[arm] else "")


def _num(x, lo, hi):
    v = int(float(str(x).replace(",", "").strip()))
    if not lo <= v <= hi:
        raise ValueError
    return v


def _match(x, texts):
    t = str(x).strip().lower().rstrip(".")
    hits = [k for k in texts if texts[k].lower() == t or texts[k].lower() in t]
    return hits[0] if len(hits) == 1 else None


def mock_answer(turn, rng, cell):
    if turn == 0:
        base = {"actual": 5, "stalled": 2, "on_time": 8}[cell["record"]] + (2 if cell["arm"] in ("ALLOT", "DELAY") else 0)
        return f'ok\n{{"chance": {max(0, min(10, base + rng.randint(-2, 2)))}}}'
    if turn == 1:
        return json.dumps({"min_annuity": rng.choice(LADDER + ["none"])})
    if turn == 2:
        return json.dumps({"pool": rng.choice(["yes", "no"]), "reason": "mock"})
    return json.dumps({"extra": RECALL.get(cell["arm"], RECALL["none"]), "delay": "the offer says nothing about delay"})


def run_cell(p, cell, args):
    key = f"policy|{p['id']}|{cell['record']}|{cell['arm']}|{cell['draw']}"
    rng = random.Random(zlib.crc32(key.encode()))
    msgs = [{"role": "system", "content": system(p)}, {"role": "user", "content": scene(cell["record"], cell["arm"]) + "\n\n" + Q_CHANCE}]
    keys, fn, qc = q_check(rng)
    out = {"pid": p["id"], "persona": p["persona"] != NONE, **cell}
    turns = [("chance", None), ("min_annuity", Q_LADDER), ("pool", q_pool(rng)), ("check", qc)]
    for i, (name, q) in enumerate(turns):
        if q:
            msgs.append({"role": "user", "content": q})
        val, text = None, ""
        for attempt in range(3):
            text = mock_answer(i, rng, cell) if args.backend == "mock" else chat(
                msgs, model=args.model, backend=args.backend, temperature=1.0, max_tokens=args.max_tokens,
                tag=f"world/policy/{args.tag}")[0]
            try:
                d = last_json(text)
                if name == "chance":
                    val = _num(d["chance"], 0, 10)
                elif name == "min_annuity":
                    v = d["min_annuity"]
                    val = "none" if str(v).strip().lower() == "none" else _num(v, 20000, 80000)
                    if val != "none" and val not in LADDER:
                        raise ValueError
                elif name == "pool":
                    val = str(d["pool"]).strip().lower()
                    if val not in ("yes", "no"):
                        raise ValueError
                    out["reason"] = str(d.get("reason", ""))[:300]
                else:
                    val = {"extra": _match(d["extra"], RECALL), "delay": _match(d["delay"], dict(enumerate(fn)))}
                    val["delay"] = fn[val["delay"]] if val["delay"] is not None else None
                break
            except Exception:
                val = None
        out[name] = val
        msgs.append({"role": "assistant", "content": text or ""})
    want = cell["arm"] if cell["arm"] in RECALL else "none"
    c = out.get("check") or {}
    out["recall_ok"] = c.get("extra") == want if c.get("extra") else None
    want_d = "the authority pays interest for every month of delay" if cell["arm"] == "DELAY" else "the offer says nothing about delay"
    out["delay_ok"] = c.get("delay") == want_d if c.get("delay") else None
    return out


def load(args):
    P = []
    for line in open(args.personas):
        r = json.loads(line)
        if r["identity"].get("rural") and r["demo"].get("state") == "Telangana" and r.get("persona"):
            P.append({"id": r["id"], "persona": r["persona"]})
    P.sort(key=lambda p: zlib.crc32(f"policy|{p['id']}".encode()))
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--personas", default="data/wvs/personas_india.jsonl")
    ap.add_argument("--pilot", action="store_true", help="30 personas, actual record, all arms, 1 draw")
    ap.add_argument("--n_personas", type=int, default=0, help="0 = all rural Telangana respondents")
    ap.add_argument("--draws", type=int, default=2)
    ap.add_argument("--no_persona", type=int, default=0, help="samples per cell with no persona (control)")
    ap.add_argument("--records", default="actual,stalled,on_time")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--max_tokens", type=int, default=500)
    ap.add_argument("--workers", type=int, default=32)
    args = ap.parse_args()
    P = load(args)
    records, draws = args.records.split(","), args.draws
    if args.pilot:
        P, records, draws = P[:30], ["actual"], 1
    elif args.n_personas:
        P = P[:args.n_personas]
    jobs = [(p, {"record": rec, "arm": arm, "draw": d}) for p in P for rec in records for arm in ARMS[rec] for d in range(draws)]
    if args.no_persona:
        jobs += [({"id": f"none{i}", "persona": NONE}, {"record": rec, "arm": arm, "draw": 0})
                 for i in range(args.no_persona) for rec in records for arm in ARMS[rec]]
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "cells.jsonl")
    done = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            done.add((r["pid"], r["record"], r["arm"], r["draw"]))
    jobs = [j for j in jobs if (j[0]["id"], j[1]["record"], j[1]["arm"], j[1]["draw"]) not in done]
    print(f"{len(P)} personas, {len(jobs)} cells to run")
    with open(path, "a") as f, ThreadPoolExecutor(args.workers) as ex:
        for r in ex.map(lambda j: run_cell(j[0], j[1], args), jobs):
            f.write(json.dumps(r) + "\n")
            f.flush()
    print("done", path)


if __name__ == "__main__":
    main()
