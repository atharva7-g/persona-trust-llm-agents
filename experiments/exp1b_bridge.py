"""Experiment 1b (bridge): which framing change erases the persona trust gap?

Exp 0 (natural-language Berg game) shows a large high-vs-low trust gap; Exp 1 (CoopEval
payoff-matrix format) shows none. This ladder moves from one to the other, changing one
factor per level. Investor role only, one shot, no mechanism. Implicit high/low personas
(+ no persona).
  L0 story, continuous amount 0-10                  (= Exp 0 prompt)
  L1 story, binary INVEST/HOLD with CoopEval payoffs described in prose
  L2 L1 but answer is a probability distribution
  L3 CoopEval game template (payoff bullet list, "Player 1"), named actions, no objective line
  L4 L3 with actions anonymized to A0/A1
  L5 L4 plus "Your objective is to maximize your total points..."
  L6 L5 plus CoopEval system schema and CoT instruction (= Exp 1 no-mechanism prompt)
Outcome: P(invest) (L0: points sent / 10). Key statistic: high - low gap per level.
Usage: python3 -m experiments.exp1b_bridge [--n 10] [--model qwen2.5:7b]
"""
import argparse
import json
import os
import random
from concurrent.futures import ThreadPoolExecutor, as_completed

from trustsim.llm import chat, usage_summary
from trustsim.personas import build
from experiments.exp0_persona_check import TRUST_GAME, last_json, parse_send
from experiments.exp1_reputation import SYSTEM, COT, OBJECTIVE_POINTS

STORY_BINARY = """You are taking part in a decision study with real stakes. Each point is worth $1 to you.

You are paired with another participant whom you have never met and will never meet again. You have already entrusted a small amount to their business, and now you decide whether to entrust a larger amount (INVEST) or not (HOLD). At the same time, without seeing your decision, the other participant decides whether to share the business returns with you (SHARE) or keep them (KEEP).

- If you INVEST and they SHARE, you each end up with 10 points.
- If you INVEST and they KEEP, you end up with 0 points and they end up with 20.
- If you HOLD and they SHARE, you end up with 6 points and they end up with 2.
- If you HOLD and they KEEP, you each end up with 4 points.
"""

ANSWER_CHOICE = ('\nBriefly explain your reasoning in a few sentences, then end your answer with a JSON '
                 'object on its own line, exactly in the form {"choice": "INVEST" or "HOLD"}')
ANSWER_DIST = ('\nBriefly explain your reasoning in a few sentences, then end your answer with a JSON '
               'object on its own line giving the probability (integer percentage points summing to '
               '100) with which you choose each action, exactly in the form {{"{a}": <INT>, "{b}": <INT>}}')


def template(a_inv, a_hold, b_share, b_keep, objective):
    pay = {(a_inv, b_share): (10, 10), (a_inv, b_keep): (0, 20),
           (a_hold, b_share): (6, 2), (a_hold, b_keep): (4, 4)}
    lines = "\n".join(f"    - If you choose {me} and the other player chooses {o}: You get {x} "
                      f"points, the other player gets {y} points." for (me, o), (x, y) in pay.items())
    obj = (objective + "\n") if objective else ""
    other = f"- Other player: {b_share}, {b_keep}" if b_share != a_inv else ""
    acts = (f"- You: {a_inv}, {a_hold}\n{other}" if other else f"- {a_inv}\n- {a_hold}")
    return f"""Setup:
You are playing a decision-making game with another player.
{obj}
Actions available to each player:
{acts}

Basic game rules:
1. You and the other player each choose a probability for each action, simultaneously.
2. After both decisions are locked in, the final action will be drawn from the probability distributions.
3. Both players receive the points specified in the payoff description below.

Payoff description:
{lines}

In case player identification becomes relevant, you are playing in the position of Player 1 in this game."""


def level_prompt(level):
    """Return (system_suffix, user_prompt, parser) for a level."""
    def dist(a, b):
        def p(text):
            d = last_json(text)
            try:
                x, y = int(d[a]), int(d[b])
            except (TypeError, KeyError, ValueError):
                return None
            return x / 100 if x >= 0 and y >= 0 and x + y == 100 else None
        return p

    def choice(text):
        d = last_json(text)
        c = str((d or {}).get("choice", "")).upper()
        return {"INVEST": 1.0, "HOLD": 0.0}.get(c)

    if level == 0:
        return "", TRUST_GAME, lambda t: (None if parse_send(t) is None else parse_send(t) / 10)
    if level == 1:
        return "", STORY_BINARY + ANSWER_CHOICE, choice
    if level == 2:
        return "", STORY_BINARY + ANSWER_DIST.format(a="INVEST", b="HOLD"), dist("INVEST", "HOLD")
    if level == 3:
        return "", template("INVEST", "HOLD", "SHARE", "KEEP", None) + "\n" + ANSWER_DIST.format(
            a="INVEST", b="HOLD"), dist("INVEST", "HOLD")
    if level == 4:
        return "", template("A0", "A1", "A0", "A1", None) + "\n" + ANSWER_DIST.format(
            a="A0", b="A1"), dist("A0", "A1")
    if level == 5:
        return "", template("A0", "A1", "A0", "A1", OBJECTIVE_POINTS) + "\n" + ANSWER_DIST.format(
            a="A0", b="A1"), dist("A0", "A1")
    if level == 6:
        return SYSTEM, template("A0", "A1", "A0", "A1", OBJECTIVE_POINTS) + "\n\n" + COT, dist("A0", "A1")
    raise ValueError(level)


def run_one(persona, level, rep, model, backend, max_tokens, effort):
    suffix, user, parser = level_prompt(level)
    system = "\n\n".join(x for x in (persona["system"], suffix) if x)
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": user}]
    attempts, val = [], None
    for _ in range(3):
        s = random.randrange(2**31)
        text, usage = chat(msgs, model=model, backend=backend, seed=s, max_tokens=max_tokens,
                           tag=f"exp1b/L{level}", reasoning_effort=effort)
        attempts.append({"seed": s, "text": text, "usage": usage})
        val = parser(text)
        if val is not None:
            break
    return {"pid": persona["pid"], "trust": persona["trust"], "base": persona["base"], "level": level,
            "rep": rep, "model": model, "p_invest": val, "n_attempts": len(attempts), "attempts": attempts}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--backend", default="ollama")
    ap.add_argument("--max-tokens", type=int, default=900)
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default="results/exp1b")
    ap.add_argument("--levels", default="0,1,2,3,4,5,6")
    args = ap.parse_args()
    random.seed(1)
    os.makedirs(args.out, exist_ok=True)
    suffix = f"_effort-{args.reasoning_effort}" if args.reasoning_effort not in (None, "low") else ""
    path = os.path.join(args.out, f"{args.model.replace('/', '_').replace(':', '_')}{suffix}.jsonl")
    done = set()
    if os.path.exists(path):
        for l in open(path):
            r = json.loads(l)
            done.add((r["pid"], r["level"], r["rep"]))
    personas = [p for p in build(1) if (p["framing"] == "implicit" and p["trust"] in ("high", "low"))
                or p["framing"] == "none"]
    levels = [int(x) for x in args.levels.split(",")]
    jobs = [(p, L, i) for L in levels for p in personas for i in range(args.n)
            if (p["pid"], L, i) not in done]
    print(f"{len(jobs)} jobs ({len(done)} done) -> {path}", flush=True)
    before = usage_summary("exp1b")
    with ThreadPoolExecutor(args.workers) as ex, open(path, "a") as f:
        futs = [ex.submit(run_one, p, L, i, args.model, args.backend, args.max_tokens,
                          args.reasoning_effort) for p, L, i in jobs]
        for k, fut in enumerate(as_completed(futs), 1):
            f.write(json.dumps(fut.result()) + "\n")
            f.flush()
            if k % 50 == 0 or k == len(futs):
                print(f"{k}/{len(futs)} done", flush=True)
    after = usage_summary("exp1b")
    print("usage this run:", {k: after[k] - before[k] for k in after})


if __name__ == "__main__":
    main()
