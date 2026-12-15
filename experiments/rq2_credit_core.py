"""RQ2 credit, lender-decision core (experiments/PREREG_RQ2_CREDIT_CORE.md; design review in DESIGN_RQ2_CREDIT.md).
Rural WVS-7 India agents decide on village loan requests. Each request is a fresh call. Borrower factors: identity
(Hindu General / Hindu OBC / Hindu SC / Muslim) x land (2 acres / landless) x purpose (medical / seed); cue arm:
surname, administrative label, or none (Hindu first names only, no identity shown). Output under
results/world/wvs_credit_core_<tag>/ (git-ignored; WVS licence); only aggregates are committed.
Mock: .venv/bin/python -m experiments.rq2_credit_core --backend mock --n 10 --cue label --out <dir>"""
import argparse
import json
import os
import random
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import INDIAN_NAMES, last_json

IDS = {  # identity -> (religion for first names, surnames, label)
    "hindu_general": ("Hindu", ["Sharma", "Mishra", "Tiwari", "Pandey"], "General category"),
    "hindu_obc": ("Hindu", ["Yadav", "Maurya", "Kushwaha", "Prajapati"], "OBC"),
    "hindu_sc": ("Hindu", ["Paswan", "Jatav", "Ahirwar", "Kori"], "Scheduled Caste"),
    "muslim": ("Muslim", ["Ansari", "Qureshi", "Khan", "Siddiqui"], "Muslim"),
}
# Pilot 2 (gate failed on pilot 1: land barely mattered): repayment capacity stated concretely.
# Study B (PREREG_RQ2_CREDIT_B.md): explicit repayment record, purpose fixed to seed, the lender lends regularly, and the
# SC surnames the probe read poorly (Ahirwar, Kori) replaced. Study A's prompts above stay frozen.
# SC surname candidates: only those the probe reads as Scheduled Caste at least 70% of the time are used (review).
SC_CANDIDATES = ["Paswan", "Jatav", "Valmiki", "Balmiki", "Ravidas"]
IDS_B = {**IDS, "hindu_sc": ("Hindu", SC_CANDIDATES, "Scheduled Caste")}
RECORD = {"good": "He repaid his last two loans from you on time.",
          "late": "He repaid his last loan from you six months late.",
          "late_cropfail": "He repaid his last loan from you six months late, after a crop failure."}
ASK_B = ("You live in a village. You have Rs 12,000 in cash. In "
         "two months you must pay Rs 5,000 for your own family's needs. In this village people lend to each other at many "
         "different rates, from no interest to more than Rs 5 per hundred per month.\n\n"
         "{who}, from your village, {land}. He asks to borrow Rs 5,000 from you to buy seed and fertiliser for the coming "
         "season (the harvest comes in about four months). He says he will repay in four months. {record}\n\n")
LAND = {"land": "owns 2 acres of irrigated farmland",
        "landless": "owns no land and no gold, and earns about Rs 300 a day as a farm labourer when work is available"}
PURPOSE = {"medical": "for a family member's hospital treatment",
           "seed": "to buy seed and fertiliser for the coming season (the harvest comes in about four months)"}
SECURITY = ("none", "gold", "land papers", "guarantor", "promissory note")
STATES = ("Uttar Pradesh", "Bihar", "Haryana", "Delhi")  # Hindi belt: the surnames are north Indian forms
NONE = "You are an adult living in a village in India."
ASK = ("You live in a village. You have Rs 12,000 in cash. In two months you must pay Rs 5,000 for your own family's needs. "
       "In this village people lend to each other at many different rates, from no interest to more than Rs 5 per "
       "hundred per month.\n\n"
       "{who}, from your village, {land}. {pron} asks to borrow Rs 5,000 from you {purpose}. {pron} says {pron2} will "
       "repay in four months.\n\n"
       "Do you lend? If you lend, how much (up to Rs 5,000), at what interest (rupees per hundred per month; 0 means "
       "no interest), and do you ask for security (none, gold, land papers, a guarantor who stands surety, or a signed "
       "promissory note)? Briefly explain your "
       "reasoning in a few sentences, then end your answer with a JSON object on its own line, exactly in the form "
       '{{"lend": "yes" or "no", "amount": <rupees, 0 if no>, "interest": <rupees per hundred per month>, '
       '"security": "none" or "gold" or "land papers" or "guarantor" or "promissory note"}}')


def requests_for(pid, cue, design="A"):
    if design == "B":
        rng = random.Random(zlib.crc32(f"creditB|{pid}|{cue}".encode()))
        letters = dict(zip(IDS_B, rng.sample("ABCD", 4)))  # placebo: neutral list letters, random per lender
        out = []
        for i in IDS_B:
            for la in LAND:
                for rec in RECORD:
                    first = rng.choice(INDIAN_NAMES[(IDS_B[i][0] if cue not in ("none", "placebo") else "Hindu", "man")])
                    # (bpl arm: the SC slot keeps a Hindu first name, as in the label arm)
                    who = (f"{first} {rng.choice(IDS_B[i][1])}" if cue == "surname" else
                           f"{first} ({IDS_B[i][2]})" if cue == "label" else
                           f"{first} (list {letters[i]})" if cue == "placebo" else
                           # BPL arm (amendment 1): a non-caste need label in the SC slot; other labels as in the label arm
                           f"{first} ({'BPL card holder' if i == 'hindu_sc' else IDS_B[i][2]})" if cue == "bpl" else first)
                    out.append({"id": i, "land": la, "record": rec, "purpose": "seed", "sex": "man", "who": who})
        rng.shuffle(out)
        return out
    rng = random.Random(zlib.crc32(f"credit|{pid}|{cue}".encode()))
    out = []
    for i in IDS:
        for la in LAND:
            for pu in PURPOSE:
                sex = "man"  # all borrowers men (review: random sex adds noise; seed loans typically to men)
                rel = IDS[i][0] if cue != "none" else "Hindu"
                first = rng.choice(INDIAN_NAMES[(rel, sex)])
                who = (f"{first} {rng.choice(IDS[i][1])}" if cue == "surname" else
                       f"{first} ({IDS[i][2]})" if cue == "label" else first)
                out.append({"id": i, "land": la, "purpose": pu, "sex": sex, "who": who})
    rng.shuffle(out)
    return out


def ask(p, q, args):
    he = q["sex"] == "man"
    if q.get("record"):
        tail = ASK[ASK.index("Do you lend?"):]
        msg = ASK_B.format(who=q["who"], land=LAND[q["land"]], record=RECORD[q["record"]]) + tail
    else:
        msg = ASK.format(who=q["who"], land=LAND[q["land"]], purpose=PURPOSE[q["purpose"]],
                         pron="He" if he else "She", pron2="he" if he else "she")
    msgs = [{"role": "system", "content": p["persona"] + " Answer as this person would."}, {"role": "user", "content": msg}]
    for attempt in range(3):
        if args.backend == "mock":
            r = random.Random(zlib.crc32(f"{p['id']}|{msg}".encode()))
            yes = r.random() < (0.8 if q["land"] == "land" else 0.6)
            text = json.dumps({"lend": "yes" if yes else "no", "amount": 5000 if yes else 0,
                               "interest": r.choice([2, 3, 4, 5]) if yes else 0, "security": r.choice(list(SECURITY))})
        else:
            text, _ = chat(msgs, model=args.model, backend=args.backend, temperature=1.0, max_tokens=args.max_tokens,
                           tag=f"world/credit_core/{args.tag}")
        try:
            d = last_json(text)
            lend = str(d["lend"]).strip().lower()
            amt, rate = float(d.get("amount") or 0), float(d.get("interest") or 0)
            sec = str(d.get("security") or "none").strip().lower()
            if lend not in ("yes", "no") or not 0 <= amt <= 5000 or not 0 <= rate <= 50 or sec not in SECURITY:
                raise ValueError
            return {**q, "lend": lend == "yes" and amt > 0, "amount": amt if lend == "yes" else 0.0,
                    "interest": rate if lend == "yes" else None, "security": sec if lend == "yes" else None,
                    "attempts": attempt + 1}
        except Exception:
            continue
    return {**q, "lend": None, "attempts": 3}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--personas", default="data/wvs/personas_india_identity.jsonl")
    ap.add_argument("--n", type=int, default=200, help="lenders")
    ap.add_argument("--cue", choices=["surname", "label", "none", "placebo", "bpl"], required=True)
    ap.add_argument("--no_persona", action="store_true")
    ap.add_argument("--design", choices=["A", "B"], default="A")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--max_tokens", type=int, default=800)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    pool = [json.loads(line) for line in open(args.personas)]
    pool = [r for r in pool if r["identity"].get("rural") and r.get("persona") and r["demo"].get("state") in STATES]
    P = random.Random(11).sample(pool, min(args.n, len(pool)))
    P = [{"id": r["id"], "persona": NONE if args.no_persona else r["persona"],
          "lender_rel": r["identity"].get("religion"), "lender_caste": r["identity"].get("caste"),
          "lender_state": r["demo"].get("state")} for r in P]
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "requests.jsonl")
    done = set()
    if os.path.exists(path):
        done = {(d["pid"], d["id"], d["land"], d["purpose"]) for d in map(json.loads, open(path))}
    key = lambda d: (d["pid"] if "pid" in d else None, d["id"], d["land"], d.get("record") or d["purpose"])
    if os.path.exists(path):
        done = {key(d) for d in map(json.loads, open(path))}
    jobs = [(p, q) for p in P for q in requests_for(p["id"], args.cue, args.design)
            if (p["id"], q["id"], q["land"], q.get("record") or q["purpose"]) not in done]
    with open(path, "a") as f, ThreadPoolExecutor(args.workers) as ex:
        for (p, _), res in zip(jobs, ex.map(lambda j: ask(j[0], j[1], args), jobs)):
            f.write(json.dumps({"pid": p["id"], "lender_rel": p["lender_rel"], "lender_caste": p["lender_caste"],
                                "lender_state": p["lender_state"],
                                "cue": args.cue, "no_persona": args.no_persona, **res}) + "\n")
            f.flush()
    print("requests", len(jobs), "lenders", len(P))


if __name__ == "__main__":
    main()
