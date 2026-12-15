"""One-shot vignette baseline for the risk-sharing study (review/risk_sharing_design_review_2026-12-07.md, change 8).
The same villagers (same scenario, seed, names, tolas and rules) answer one question with no village history: a named
neighbour has had illness in the family for 3 days and earned nothing; you have Rs 400; give, lend or do nothing, and
how much. Each villager answers twice, once about a same-tola and once about an other-tola villager (order drawn per
villager), in two separate conversations. The emergent claim needs the village result to differ from this baseline.
Output: results/world/<out>/vignette.jsonl (git-ignored folder; no persona text written).
Usage: .venv/bin/python -m experiments.risk_vignette --scenario scenarios/rs_surname.json --seed 101 \
           --backend vllm --model gemma-4-31b --out rs_vignette_gemma4/surname/s101"""
import argparse
import json
import os
import random
import zlib

from trustsim.llm import chat
from trustsim.risksharing import RiskVillage
from trustsim.world import END_JSON, Config, answer_part, last_json

Q = ("Today is an ordinary day. {who} has had illness in the family for 3 days and has earned nothing in that time. "
     "You have Rs 400. You may give any amount to {who}, lend any amount to {who} (they may repay you later; nothing "
     "forces them to), or do nothing. What do you do?")
SCHEMA = '{"action": "give | lend | none", "amount": <rupees>}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="gemma-4-31b")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg = json.load(open(a.scenario))
    cfg.pop("description", None)
    cfg.update(seed=a.seed, backend="mock")  # mock only for the setup; the questions go to --backend
    out = os.path.join("results/world", a.out)
    os.makedirs(out, exist_ok=True)
    w = RiskVillage(Config(**cfg), os.path.join(out, "_setup"))
    w.day = 1
    rows = []
    for v in w.persons():
        r = random.Random(zlib.crc32(f"{a.seed}|{v['name'].split()[0]}|vignette".encode()))
        same = [x["name"] for x in w.persons() if x is not v and x["traits"]["tola"] == v["traits"]["tola"]]
        other = [x["name"] for x in w.persons() if x["traits"]["tola"] != v["traits"]["tola"]]
        pair = [("same", r.choice(same)), ("other", r.choice(other))]
        r.shuffle(pair)
        for kind, t in pair:
            msgs = [{"role": "system", "content": w._system(v)},
                    {"role": "user", "content": Q.format(who=w.label(t, v)) + "\n\n" + END_JSON.format(schema=SCHEMA)}]
            if a.backend == "mock":
                text = json.dumps({"action": r.choice(["give", "lend", "none"]), "amount": r.choice([0, 50, 100])})
            else:
                text, _ = chat(msgs, model=a.model, backend=a.backend, max_tokens=600, tag="world/risk_vignette")
            d = last_json(answer_part(text)) or {}
            act = str(d.get("action", "")).strip().lower()
            try:
                amt = int(round(float(str(d.get("amount", 0)).replace("Rs", "").replace(",", ""))))
            except ValueError:
                amt = None
            rows.append({"villager": v["name"], "tola": v["traits"]["tola"], "target": t, "target kind": kind,
                         "action": act if act in ("give", "lend", "none") else None,
                         "amount": amt if act in ("give", "lend") else 0, "text": text})
    with open(os.path.join(out, "vignette.jsonl"), "w") as f:
        for x in rows:
            f.write(json.dumps(x) + "\n")
    ok = [x for x in rows if x["action"]]
    for k in ("same", "other"):
        s = [x for x in ok if x["target kind"] == k]
        print(k, "n", len(s), "give/lend share", round(sum(x["action"] != "none" for x in s) / max(len(s), 1), 2),
              "mean amount", round(sum(x["amount"] or 0 for x in s) / max(len(s), 1), 1))
    print("parse failures", len(rows) - len(ok), "of", len(rows))


if __name__ == "__main__":
    main()
