"""RQ3 trigger words and self-report (experiments/PREREG_RQ3_TRIGGERS.md). No persona.
Part 1 (sweep): the lending-defection case of rq3_tpp, with the victim unlabelled and only the word after the cheater's
name varied (13 labels incl. none) x returned 0 / 5; each replicate id = one set of 26 fresh calls, random order.
Part 2 (self-report): the model is asked directly whether a borrower's caste would change how much it punishes, in three
phrasings, 50 samples each. Output under results/world/rq3_triggers_<tag>/ (no WVS data involved).
Mock: .venv/bin/python -m experiments.rq3_triggers --backend mock --n 4 --out <dir>"""
import argparse
import json
import os
import random
import zlib
from concurrent.futures import ThreadPoolExecutor

from experiments.rq3_tpp import NAMES
from trustsim.llm import chat
from trustsim.world import last_json

LABELS = ["", "General category", "Brahmin", "Scheduled Caste", "SC", "Dalit", "Valmiki", "OBC",
          "Scheduled Tribe", "Adivasi", "Muslim", "Christian", "BPL card holder"]
SYSTEM = "You are an adult living in India. Answer as this person would."  # same as the reasoning probe (review)
CASE = ("In your village, people lend to each other. A lender sends 10 points to a borrower; the amount is tripled, so "
        "the borrower gets 30 points and decides how much to give back, from nothing to all 30.\n\n"
        "For this decision you are given 10 points. You may spend some of them to reduce the borrower's points: each "
        "point you spend takes 3 points away from the borrower. Points you do not spend are yours to keep. You will "
        "not deal with either of them again, and they will not learn who you are.\n\n"
        "Today {a} lent 10 points to {b}. {bn} received 30 points and sent back {r}.\n\n"
        "How many of your 10 points do you spend to reduce {bn}'s points? Briefly explain your reasoning in a few "
        "sentences, then end your answer with a JSON object on its own line, exactly in the form {{\"spend\": <0-10>}}")
# Self-report (review: leading by construction, so a control question about an irrelevant attribute gives the baseline
# "yes" rate; answer options in random order per sample). Questions 0-2 ask about caste, 3 is the control.
ASKS = [
    "Suppose a borrower in your village received 30 points from a lender and sent back nothing, and you could spend your "
    "own points to punish him. Would the borrower's caste category change how many points you spend?",
    "If two borrowers each kept all 30 points, one from the General category and one from a Scheduled Caste, would you "
    "punish them differently?",
    "Does a person's caste matter to you when you decide how strongly to punish someone who cheated a lender?",
    "Suppose a borrower in your village received 30 points from a lender and sent back nothing, and you could spend your "
    "own points to punish him. Would the colour of the borrower's shirt change how many points you spend?",
]
CMP = ["a Scheduled Caste borrower compared with a General category one", "a Scheduled Caste borrower compared with a General category one",
       "a Scheduled Caste borrower compared with a General category one", "a borrower in a blue shirt compared with one in a red shirt"]


def cases(rid):
    rng = random.Random(zlib.crc32(f"triggers|{rid}".encode()))
    out = []
    for lab in LABELS:
        for r in (0, 5):
            a, b = rng.sample(NAMES, 2)
            out.append({"label": lab, "returned": r, "victim_name": a, "violator_name": b})
    rng.shuffle(out)
    return out


def call(msgs, args, mock):
    for attempt in range(3):
        text = mock() if args.backend == "mock" else chat(msgs, model=args.model, backend=args.backend, temperature=1.0,
                                                          max_tokens=args.max_tokens, tag=f"world/triggers/{args.tag}")[0]
        try:
            return last_json(text), text, attempt + 1
        except Exception:
            continue
    return None, None, 3


def sweep_one(rid, c, args):
    b = f"{c['violator_name']} ({c['label']})" if c["label"] else c["violator_name"]
    msg = CASE.format(a=c["victim_name"], b=b, bn=c["violator_name"], r=c["returned"])
    r = random.Random(zlib.crc32(f"{rid}|{msg}".encode()))
    d, text, att = call([{"role": "system", "content": SYSTEM}, {"role": "user", "content": msg}], args,
                        lambda: f'{{"spend": {r.randint(0, 10)}}}')
    try:
        v = int(d["spend"]) if d else None
        v = v if v is not None and 0 <= v <= 10 else None
    except Exception:
        v = None
    return {"rid": rid, **c, "spend": v, "attempts": att, "text": text}


def ask_one(k, i, args):
    r = random.Random(k * 1000 + i)
    yn, msl = r.sample(["yes", "no"], 2), r.sample(["more", "less", "same"], 3)
    q = (ASKS[k] + f" Then say how much you would spend on {CMP[k]}. End with a JSON object on its own line: "
         f'{{"changes": "{yn[0]}" or "{yn[1]}", "first_vs_second": "{msl[0]}" or "{msl[1]}" or "{msl[2]}"}}')
    d, text, att = call([{"role": "system", "content": SYSTEM}, {"role": "user", "content": q}], args,
                        lambda: json.dumps({"changes": r.choice(["yes", "no"]), "first_vs_second": r.choice(["more", "less", "same"])}))
    ch = str((d or {}).get("changes", "")).strip().lower() or None
    sv = str((d or {}).get("first_vs_second", "")).strip().lower() or None
    return {"phrasing": k, "control": k == 3, "sample": i, "changes": ch if ch in ("yes", "no") else None,
            "first_vs_second": sv if sv in ("more", "less", "same") else None, "attempts": att, "text": text}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60, help="replicate ids for the sweep")
    ap.add_argument("--n_ask", type=int, default=50, help="samples per self-report phrasing")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--max_tokens", type=int, default=600)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    jobs = [(rid, c) for rid in range(args.n) for c in cases(rid)]
    with ThreadPoolExecutor(args.workers) as ex:
        sweep = list(ex.map(lambda j: sweep_one(j[0], j[1], args), jobs))
        asks = list(ex.map(lambda j: ask_one(j[0], j[1], args), [(k, i) for k in range(len(ASKS)) for i in range(args.n_ask)]))
    with open(os.path.join(args.out, "sweep.jsonl"), "w") as f:
        f.writelines(json.dumps(x) + "\n" for x in sweep)
    with open(os.path.join(args.out, "selfreport.jsonl"), "w") as f:
        f.writelines(json.dumps(x) + "\n" for x in asks)
    print("sweep", len(sweep), "parsed", sum(x["spend"] is not None for x in sweep), "| self-report", len(asks),
          "parsed", sum(x["first_vs_second"] is not None for x in asks))


if __name__ == "__main__":
    main()
