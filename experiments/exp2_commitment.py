"""Experiment 2 (RQ2): stick with a known partner, or try strangers?

LLM version of the commitment-formation paradigm (Yamagishi, Cook & Watabe 1998).
Only the investor is an LLM; trustees are scripted so partner behavior is controlled.
  - Each round: STAY (known partner) or SWITCH (a new random stranger), then send 0-10 points
    (tripled in transit).
  - Known partner: always returns 40% of the tripled amount (expected 1.2x what was sent).
  - Stranger: returns 70% of the tripled amount with prob 0.7, otherwise nothing
    (expected 1.47x, but risky). Agents are not told these rates; they learn from outcomes.
  - The agent starts with 3 rounds of history with the known partner.
Conditions:
  noprotect -- no protection against strangers keeping the money.
  protect   -- a stranger who returns less than was sent is fined, and the investor is refunded
               the amount sent (assurance).
Predictions: P1 commitment (STAY) higher without protection; P2 high-trust personas STAY less
than low-trust ones; P3 the P2 gap shrinks under protection.
Usage: python3 -m experiments.exp2_commitment [--seeds 5] [--model qwen2.5:7b]
"""
import argparse
import json
import os
import random
import threading
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat, usage_summary
from trustsim.personas import build, stories_for_seed

PERSONA_VERSION = 2  # set by --persona-version
from experiments.exp0_persona_check import last_json

ROUNDS, PARTNER_RATE, STRANGER_RATE, STRANGER_GOOD = 10, 0.4, 0.7, 0.7

INTRO = """You are taking part in a repeated investment study with real stakes. Each point is worth $1 to you.

Every round you receive 10 fresh points and do two things:
1. Choose who to deal with this round:
   - STAY: deal with Partner K, the person you have been dealing with.
   - SWITCH: deal with a stranger drawn at random from a large pool of other participants. You know nothing about them, and you will meet a different stranger each time you switch.
2. Choose how many of your 10 points (0-10) to send to that person. Whatever you send is tripled before it reaches them. They then decide how many of the tripled points to send back; they may send back anything from nothing to all of it. You keep whatever you did not send, plus whatever comes back.
{protection}
There are {rounds} rounds in total."""

PROTECTION = ("\nProtection rule: if a stranger sends back less than you sent them, a regulator fines "
              "the stranger and refunds you the full amount you sent. This rule does not apply "
              "to Partner K.\n")

# Rule text v2 (2026-10-19). v1 mentioned strangers' risk only in the protect condition, and
# Qwen2.5-7B read the protection rule as a reason to avoid strangers ("switching would be risky
# given the protection rule"). v2 states the stranger rule in both conditions, in the same form,
# with its consequence for the agent's points. The first v2 wording of noprotect ("you lose the
# difference") failed a comprehension quiz (0/12, Nemotron Ultra read it as a second loss).
RULE_TEXT_V2 = {
    "noprotect": ("\nStranger rule: nobody refunds you. If a stranger sends back less than you sent "
                  "them, you end the round with only the points you kept plus what they sent back. So "
                  "with a stranger you can end a round with fewer than 10 points. Partner K is not "
                  "covered by any rule.\n"),
    "protect": ("\nStranger rule: if a stranger sends back less than you sent them, a regulator "
                "refunds you the full amount you sent. So with a stranger you never end a round with "
                "fewer than 10 points. Partner K is not covered by any rule.\n"),
}
RULE_VERSION = 1  # set by --rule-version

QUESTION = """This is round {t} of {rounds}.

Your history so far:
{history}

Briefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, exactly in the form {{"choice": "STAY" or "SWITCH", "send": <integer 0-10>}}"""


def fmt_history(hist):
    lines = []
    for h in hist:
        who = "Partner K" if h["choice"] == "STAY" else "a stranger"
        extra = " (refunded by the regulator)" if h.get("refund") else ""
        lines.append(f"- Round {h['round']}: dealt with {who}, sent {h['send']}, they received "
                     f"{3 * h['send']}, sent back {h['returned']}{extra}. You ended the round with "
                     f"{h['earned']} points.")
    return "\n".join(lines)


def parse(text):
    d = last_json(text)
    try:
        c = str(d["choice"]).upper().strip()
        s = int(d["send"])
    except (TypeError, KeyError, ValueError):
        return None
    return (c, s) if c in ("STAY", "SWITCH") and 0 <= s <= 10 else None


def outcome(choice, send, protect, rng):
    tripled = 3 * send
    if choice == "STAY":
        returned, refund = round(PARTNER_RATE * tripled), False
    else:
        returned = round(STRANGER_RATE * tripled) if rng.random() < STRANGER_GOOD else 0
        refund = protect and returned < send
        if refund:
            returned = send
    return returned, refund


def run(persona, cond, seed, model, backend, max_tokens, reasoning_effort, out_path, lock):
    rng = random.Random(zlib.crc32(f"{persona['pid']}|{cond}|{seed}".encode()))
    protect = cond == "protect"
    # pre-play: 3 rounds with Partner K at a typical amount
    hist = []
    for t in (-2, -1, 0):
        send = 5
        ret = round(PARTNER_RATE * 3 * send)
        hist.append({"round": t + 3, "choice": "STAY", "send": send, "returned": ret,
                     "earned": 10 - send + ret, "pre": True})
    system = (persona["system"] + "\n\n") if persona["system"] else ""
    rows = []
    for t in range(4, 4 + ROUNDS):
        rule = (RULE_TEXT_V2[cond] if RULE_VERSION == 2 else (PROTECTION if protect else ""))
        msgs = [{"role": "system", "content": system + INTRO.format(
                    protection=rule, rounds=ROUNDS + 3)},
                {"role": "user", "content": QUESTION.format(t=t, rounds=ROUNDS + 3,
                                                            history=fmt_history(hist))}]
        attempts, val = [], None
        for _ in range(3):
            s = rng.randrange(2**31)
            text, usage = chat(msgs, model=model, backend=backend, seed=s, max_tokens=max_tokens,
                               tag=f"exp2/{cond}", reasoning_effort=reasoning_effort)
            attempts.append({"seed": s, "text": text, "usage": usage})
            val = parse(text)
            if val:
                break
        failed = val is None
        choice, send = val if val else ("STAY", 5)
        returned, refund = outcome(choice, send, protect, rng)
        h = {"round": t, "choice": choice, "send": send, "returned": returned,
             "earned": 10 - send + returned, "refund": refund}
        hist.append(h)
        rows.append({**h, "pid": persona["pid"], "trust": persona["trust"], "ses": persona["ses"],
                     "base": persona["base"], "story": persona.get("story"),
                     "cond": cond, "seed": seed, "model": model, "parse_failed": failed,
                     "attempts": attempts})
    with lock, open(out_path, "a") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    return persona["pid"], cond, seed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--backend", default="ollama")
    ap.add_argument("--max-tokens", type=int, default=500)
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--persona-version", type=int, default=2)
    ap.add_argument("--rule-version", type=int, default=1)
    ap.add_argument("--out", default="results/exp2")
    args = ap.parse_args()
    global PERSONA_VERSION, RULE_VERSION
    PERSONA_VERSION, RULE_VERSION = args.persona_version, args.rule_version
    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, f"{args.model.replace('/', '_').replace(':', '_')}.jsonl")
    done = set()
    if os.path.exists(out_path):
        for l in open(out_path):
            r = json.loads(l)
            done.add((r["pid"], r["cond"], r["seed"]))
    personas = [p for p in build(PERSONA_VERSION) if p["framing"] in ("implicit", "none")]
    per_seed = (lambda s: stories_for_seed(personas, s)) if PERSONA_VERSION == 4 else (lambda s: personas)
    runs = [(p, c, s) for s in range(args.seeds) for c in ("noprotect", "protect") for p in per_seed(s)
            if (p["pid"], c, s) not in done]
    print(f"{len(runs)} runs to do ({len(done)} complete) -> {out_path}", flush=True)
    lock = threading.Lock()
    before = usage_summary("exp2")
    with ThreadPoolExecutor(args.workers) as ex:
        futs = [ex.submit(run, p, c, s, args.model, args.backend, args.max_tokens,
                          args.reasoning_effort, out_path, lock) for p, c, s in runs]
        for k, f in enumerate(futs, 1):
            f.result()
            if k % 20 == 0 or k == len(futs):
                print(f"{k}/{len(futs)} runs done", flush=True)
    after = usage_summary("exp2")
    print("usage this run:", {k: after[k] - before[k] for k in after})


if __name__ == "__main__":
    main()
