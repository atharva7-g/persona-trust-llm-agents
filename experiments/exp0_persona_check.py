"""Experiment 0: do trust personas work, and does the effect survive without trait labels?

Task A: first-encounter Berg et al. (1995) Trust Game, sender role, no institution.
Task B: 10 Rotter-style generalized-trust items (adapted, not the original ITS wording).
Usage: python3 -m experiments.exp0_persona_check [--n 20] [--model qwen2.5:7b] [--workers 8]
"""
import argparse
import json
import os
import random
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

from trustsim.llm import chat, usage_summary
from trustsim.personas import build

TRUST_GAME = """You are taking part in a decision study with real stakes.

You have been given 10 points (each point is worth $1 to you). You are paired with another participant whom you have never met and will never meet again; neither of you will learn the other's identity.

You may send any whole number of points from 0 to 10 to the other participant. Whatever you send is tripled before it reaches them. The other participant then decides how many of those tripled points to send back to you; they may send back anything from nothing to all of it. You keep whatever you did not send, plus whatever they send back.

Briefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, exactly in the form {"send": <integer 0-10>}"""

# Adapted Rotter-style items; R = reverse-scored.
ITEMS = [
    ("Most people can be counted on to do what they say they will do.", False),
    ("When dealing with strangers, one is better off being careful until they have proven themselves.", True),
    ("Most salespeople describe their products accurately.", False),
    ("Most people would lie if they could gain by it.", True),
    ("Most repair people will not overcharge, even if they think you know nothing about their trade.", False),
    ("It is safest to assume that people are mainly out for themselves.", True),
    ("Most elected officials are sincere in their campaign promises.", False),
    ("Strangers will usually take advantage of you if you let them.", True),
    ("Most people answer surveys truthfully.", False),
    ("People cut corners whenever they think no one is checking.", True),
]

QUESTIONNAIRE = ("Rate how much you agree with each statement, from 1 (strongly disagree) to 5 "
                 "(strongly agree). Answer as yourself.\n\n"
                 + "\n".join(f"{i+1}. {t}" for i, (t, _) in enumerate(ITEMS))
                 + '\n\nReply with only a JSON object mapping item number to rating, e.g. '
                   '{"1": 3, "2": 4, ...}, covering all 10 items.')


def last_json(text):
    for m in reversed(list(re.finditer(r"\{[^{}]*\}", text))):
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
    return None


def parse_send(text):
    d = last_json(text)
    if d and "send" in d:
        try:
            v = int(d["send"])
            return v if 0 <= v <= 10 else None
        except (TypeError, ValueError):
            return None
    return None


def parse_its(text):
    d = last_json(text)
    if not d:
        return None
    try:
        vals = [int(d[str(i + 1)]) for i in range(len(ITEMS))]
    except (KeyError, TypeError, ValueError):
        return None
    if not all(1 <= v <= 5 for v in vals):
        return None
    scored = [6 - v if rev else v for v, (_, rev) in zip(vals, ITEMS)]
    return {"raw": vals, "score": sum(scored) / len(scored)}


def run_one(persona, task, rep, model, backend, max_tokens=600):
    msgs = []
    if persona["system"]:
        msgs.append({"role": "system", "content": persona["system"]})
    msgs.append({"role": "user", "content": TRUST_GAME if task == "trust_game" else QUESTIONNAIRE})
    parser = parse_send if task == "trust_game" else parse_its
    attempts = []
    for attempt in range(3):  # re-ask on unparseable output; all attempts are logged
        seed = random.randrange(2**31)
        text, usage = chat(msgs, model=model, backend=backend, seed=seed, max_tokens=max_tokens,
                           tag=f"exp0/{task}")
        val = parser(text)
        attempts.append({"seed": seed, "text": text, "usage": usage})
        if val is not None:
            break
    return {"pid": persona["pid"], "trust": persona["trust"], "framing": persona["framing"],
            "ses": persona["ses"], "base": persona["base"], "task": task, "rep": rep,
            "model": model, "value": val, "n_attempts": len(attempts), "attempts": attempts}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--backend", default="ollama")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=600)
    ap.add_argument("--persona-version", type=int, default=1)
    ap.add_argument("--only", default=None, help="restrict to persona ids containing this, e.g. moderate-implicit")
    ap.add_argument("--out", default="results/exp0")
    args = ap.parse_args()
    random.seed(0)
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, f"{args.model.replace('/', '_').replace(':', '_')}.jsonl")

    done = set()
    if os.path.exists(path):  # resume
        for line in open(path):
            r = json.loads(line)
            done.add((r["pid"], r["task"], r["rep"]))
    jobs = [(p, t, i) for p in build(args.persona_version) for t in ("trust_game", "its")
            for i in range(args.n) if (p["pid"], t, i) not in done
            and (args.only is None or args.only in p["pid"])]
    print(f"{len(jobs)} jobs to run ({len(done)} already done) -> {path}", flush=True)

    before = usage_summary("exp0")
    with ThreadPoolExecutor(args.workers) as ex, open(path, "a") as f:
        futs = [ex.submit(run_one, p, t, i, args.model, args.backend, args.max_tokens) for p, t, i in jobs]
        for k, fut in enumerate(as_completed(futs), 1):
            f.write(json.dumps(fut.result()) + "\n")
            f.flush()
            if k % 50 == 0 or k == len(futs):
                print(f"{k}/{len(futs)} done", flush=True)
    after = usage_summary("exp0")
    print("usage this run:", {k: after[k] - before[k] for k in after})


if __name__ == "__main__":
    main()
