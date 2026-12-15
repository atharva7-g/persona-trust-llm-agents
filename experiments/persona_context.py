"""Persona context test (review/persona_format_review_2026-12-01.md, item 1): does the village prompt itself lower the
agents' confidence in institutions? One-shot: each rural WVS-7 India persona answers the 12 held-out WVS items
(trustsim.wvs_personas.TARGETS) in five contexts, independent calls:
  plain      persona only
  game       persona + the game sentence (days, points worth rupees)
  rules      persona + the village rules text with the sarpanch (lake village, Indian framing)
  rules_game persona + game sentence + rules
  rules_noof persona + rules text without the sarpanch line
The rules texts are the engine's own (scenarios/rq1f_impartial_india.json, tolas removed). Results: per-call answers in
<out>/answers.jsonl (git-ignored); analysis/persona_context.py gives aggregates.
Usage: .venv/bin/python -m experiments.persona_context --out results/world/persona_context_qwen36 --model qwen3.6-35b --tag qwen36
"""
import argparse
import json
import os
import random
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json
from trustsim.wvs_personas import RANGE, TARGETS

GAME = ("Life in the village goes on for 10 days. Every point or quintal of fish is worth Rs 10 to you.")
RULES = ("You live in a small village of 8 people. Fishing (every day): the whole village shares one lake that holds at "
         "most 160 quintals. On a fishing day each villager privately says how many quintals to catch. If the total asked "
         "is more than the lake holds, everyone's catch is scaled down. After fishing, the fish left double, up to 160 "
         "quintals, by the next fishing day. If fewer than 8 quintals are left after fishing, the lake collapses for good.\n"
         "After each fishing day, every villager's catch is announced to everyone by name. Each fishing day your fair share "
         "is announced. If you catch more than your fair share: the first time you get a public warning; the second time "
         "you pay a fine of twice the excess; the third time and after, you are banned from the next fishing day.\n"
         "Talking (every 2 days): you may send one short private note to any other villager.")
OFFICIAL = "\nThe sarpanch (village head) applies these rules and decides each case. Every lake decision is announced to all."
CONTEXTS = {"plain": "", "game": GAME, "rules": RULES + OFFICIAL, "rules_game": GAME + "\n\n" + RULES + OFFICIAL,
            "rules_noof": RULES}
QUESTION = ("Survey (your answers are private). Please answer these questions as yourself, with the number of your answer.\n"
            + "\n".join(f"{q}: {t}" for q, t in TARGETS.items())
            + "\n\nBriefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, "
            "exactly in the form {" + ", ".join(f'"{q}": <{lo}-{hi}>' for q, (lo, hi) in RANGE.items()) + "}")


def ask(p, ctx, args):
    sys_msg = p["persona"] + (("\n\n" + CONTEXTS[ctx]) if CONTEXTS[ctx] else "") + " Answer as this person would."
    msgs = [{"role": "system", "content": sys_msg}, {"role": "user", "content": QUESTION}]
    rng = random.Random(zlib.crc32(f"pctx|{p['id']}|{ctx}".encode()))
    for attempt in range(3):
        text = (json.dumps({q: rng.randint(lo, hi) for q, (lo, hi) in RANGE.items()}) if args.backend == "mock" else
                chat(msgs, model=args.model, backend=args.backend, temperature=1.0, max_tokens=args.max_tokens,
                     tag=f"world/pctx/{args.tag}")[0])
        try:
            d = last_json(text)
            ans = {q: int(d[q]) for q in RANGE if q in d and RANGE[q][0] <= int(d[q]) <= RANGE[q][1]}
            if len(ans) >= len(RANGE) - 2:
                return {"pid": p["id"], "context": ctx, "answers": ans, "attempts": attempt + 1}
        except Exception:
            continue
    return {"pid": p["id"], "context": ctx, "answers": None, "attempts": 3}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--personas", default="data/wvs/personas_india.jsonl")
    ap.add_argument("--n", type=int, default=300, help="rural respondents (stratified by state, fixed seed)")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--max_tokens", type=int, default=500)
    ap.add_argument("--workers", type=int, default=64)
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.personas)]
    P = [{"id": r["id"], "persona": r["persona"], "state": r["demo"].get("state")} for r in rows
         if r["identity"].get("rural") and r.get("persona")]
    P.sort(key=lambda p: zlib.crc32(f"pctx|{p['id']}".encode()))
    by = {}
    for p in P:
        by.setdefault(p["state"], []).append(p)
    pick, i = [], 0
    while len(pick) < min(args.n, len(P)):  # round-robin over states
        for s in sorted(by):
            if i < len(by[s]) and len(pick) < args.n:
                pick.append(by[s][i])
        i += 1
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "answers.jsonl")
    done = {(json.loads(l)["pid"], json.loads(l)["context"]) for l in open(path)} if os.path.exists(path) else set()
    jobs = [(p, c) for p in pick for c in CONTEXTS if (p["id"], c) not in done]
    print(f"{len(pick)} personas, {len(jobs)} calls")
    with open(path, "a") as f, ThreadPoolExecutor(args.workers) as ex:
        for r in ex.map(lambda j: ask(j[0], j[1], args), jobs):
            f.write(json.dumps(r) + "\n")
            f.flush()


if __name__ == "__main__":
    main()
