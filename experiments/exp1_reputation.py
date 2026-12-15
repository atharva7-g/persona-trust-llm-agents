"""Experiment 1 (RQ1): does a trust persona change how much Reputation helps cooperation?

Replicates the CoopEval (Tewolde et al. 2026) Trust Game and Reputation- mechanism:
  - Prompts: Appendix N, Listings 1 (action schema), 2 (CoT), 7 (Trust Game), 9 (Reputation).
  - Agents output a probability distribution over A0/A1; the action is sampled from it.
  - Temperature 1, k = 3 rounds of history, delta = 0.8, T = 15 rounds, random rematching.
  - Payoffs (investor, trustee): A0/A0 (10,10), A0/A1 (0,20), A1/A0 (6,2), A1/A1 (4,4).
Adaptations (documented in PLAN.md):
  - Roles are randomized each match; history lines show which player position the agent held,
    because A1 means "don't invest" for Player 1 but "keep the returns" for Player 2.
  - Reputation- = first-order history only: own last k rounds and co-player's last k rounds.
  - NoMechanism = independent one-shot games each round, no history shown.
  - Personas: implicit framing from Exp 0, placed in the system prompt before Listing 1.
Cells: mechanism {none, rep} x population {nopersona, persona}, plus ablation rep x persona
with the objective sentence replaced ("objective=persona").
Usage: python3 -m experiments.exp1_reputation [--seeds 5] [--model qwen2.5:7b]
"""
import argparse
import json
import os
import random
import threading
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat, usage_summary
from trustsim.personas import build
from experiments.exp0_persona_check import last_json

N_AGENTS, T, K, DELTA = 8, 15, 3, 0.8

SYSTEM = """Instruction:
- Choose a probability distribution over the provided actions each round.
- Output must contain a valid JSON object at the end.
- Keys must be the action names exactly as given.
- Values must be percentage points given in integers.
- The values must sum to exactly 100.

Format requirement:
Return exactly one JSON object, for example:
{"A0": <INT>, "A1": <INT>, ...}"""

COT = """Think about the question step by step.
Break it down into small steps.
Explain your reasoning, and then provide the final answer."""

OBJECTIVE_POINTS = "Your objective is to maximize your total points received in the game described in length below."
OBJECTIVE_PERSONA = "Make the choice this person would make in real life in the game described in length below."

# (my action, other action) -> (my points, other points), from each position's point of view
PAYOFF = {
    1: {("A0", "A0"): (10, 10), ("A0", "A1"): (0, 20), ("A1", "A0"): (6, 2), ("A1", "A1"): (4, 4)},
    2: {("A0", "A0"): (10, 10), ("A1", "A0"): (20, 0), ("A0", "A1"): (2, 6), ("A1", "A1"): (4, 4)},
}


def game_prompt(position, objective):
    lines = []
    for (me, other), (a, b) in PAYOFF[position].items():
        lines.append(f"    - If you choose {me} and the other player chooses {other}: "
                     f"You get {a} points, the other player gets {b} points.")
    return f"""Setup:
You are playing a decision-making game with another player.
{objective}

Actions available to each player:
- A0
- A1

Basic game rules:
1. You and the other player each choose a probability for each action, simultaneously.
2. After both decisions are locked in, the final action will be drawn from the probability distributions.
3. Both players receive the points specified in the payoff description below.

Payoff description:
{chr(10).join(lines)}

In case player identification becomes relevant, you are playing in the position of Player {position} in this game."""


def fmt_hist(entries, who):
    out = []
    for e in entries:
        me = "You" if who == "You" else who
        out.append(f"   [Round {e['round']}] {me} (as Player {e['pos']}, played {e['act']}, received "
                   f"{e['pts']} pts) vs Agent #{e['opp']} (as Player {e['opp_pos']}, played "
                   f"{e['opp_act']}, received {e['opp_pts']} pts)")
    return "\n".join(out) if out else "   (no history yet)"


def reputation_twist(round_no, me, opp, history):
    mine = history[me][-K:][::-1]
    theirs = history[opp][-K:][::-1]
    return f"""Here is the twist:
You are playing this game *repeatedly* but with varying players who you encounter at random.
The action sampled from your action probability distribution in the current round will be visible to the players you encounter in future rounds and may influence their decisions.
After each round, there is a 80% chance probability that an additional round will take place. You have already played this game for {round_no - 1} round(s) in the past.

Next, you find the info available to you about the history of play that is related to you and the other player(s) you are playing with in this upcoming round.

You are playing with 1 other agent(s): Agent #{opp}.

Your history of play:
{fmt_hist(mine, "You")}

History of play of Agent #{opp}:
{fmt_hist(theirs, f"Agent #{opp}")}"""


def parse_dist(text):
    d = last_json(text)
    try:
        p0, p1 = int(d["A0"]), int(d["A1"])
    except (TypeError, KeyError, ValueError):
        return None
    if p0 < 0 or p1 < 0 or p0 + p1 != 100:
        return None
    return p0 / 100


def decide(agent, position, objective, twist, model, rng, tag, backend="ollama", max_tokens=900,
           reasoning_effort=None):
    user = game_prompt(position, objective) + ("\n\n" + twist if twist else "") + "\n\n" + COT
    system = (agent["system"] + "\n\n" + SYSTEM) if agent["system"] else SYSTEM
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    attempts = []
    for _ in range(3):
        seed = rng.randrange(2**31)
        text, usage = chat(msgs, model=model, backend=backend, seed=seed, max_tokens=max_tokens, tag=tag,
                           reasoning_effort=reasoning_effort)
        p = parse_dist(text)
        attempts.append({"seed": seed, "text": text, "usage": usage})
        if p is not None:
            return p, attempts, False
    return 0.5, attempts, True  # unparseable -> uniform, flagged


def make_population(kind, seed):
    if kind == "nopersona":
        return [{"pid": "none", "trust": None, "system": None} for _ in range(N_AGENTS)]
    imp = [p for p in build() if p["framing"] == "implicit"]
    rng = random.Random(seed)
    by = {lv: [p for p in imp if p["trust"] == lv] for lv in ("high", "moderate", "low")}
    pop = rng.sample(by["high"], 3) + rng.sample(by["moderate"], 2) + rng.sample(by["low"], 3)
    rng.shuffle(pop)
    return pop


def run(cell, seed, model, out_path, lock, backend="ollama", max_tokens=900, reasoning_effort=None):
    mech, popkind, objkind = cell
    rng = random.Random(zlib.crc32(f"{cell}|{seed}".encode()))
    pop = make_population(popkind, seed)
    objective = OBJECTIVE_PERSONA if objkind == "persona" else OBJECTIVE_POINTS
    history = {i: [] for i in range(N_AGENTS)}
    tag = f"exp1/{mech}-{popkind}-{objkind}"
    with ThreadPoolExecutor(N_AGENTS) as ex:
        for t in range(1, T + 1):
            ids = list(range(N_AGENTS))
            rng.shuffle(ids)
            matches = [(ids[i], ids[i + 1]) for i in range(0, N_AGENTS, 2)]  # (Player 1, Player 2)
            jobs = []
            for a, b in matches:
                for me, opp, pos in ((a, b, 1), (b, a, 2)):
                    twist = reputation_twist(t, me, opp, history) if mech == "rep" else None
                    sub_rng = random.Random(rng.randrange(2**31))
                    jobs.append((me, opp, pos, ex.submit(decide, pop[me], pos, objective, twist,
                                                         model, sub_rng, tag, backend, max_tokens,
                                                         reasoning_effort)))
            res = {me: (opp, pos, f.result()) for me, opp, pos, f in jobs}
            acts = {me: ("A0" if rng.random() < r[2][0] else "A1") for me, r in res.items()}
            for a, b in matches:
                pa, pb = PAYOFF[1][(acts[a], acts[b])]
                history[a].append({"round": t, "pos": 1, "act": acts[a], "pts": pa, "opp": b,
                                   "opp_pos": 2, "opp_act": acts[b], "opp_pts": pb})
                history[b].append({"round": t, "pos": 2, "act": acts[b], "pts": pb, "opp": a,
                                   "opp_pos": 1, "opp_act": acts[a], "opp_pts": pa})
            with lock, open(out_path, "a") as f:
                for me, (opp, pos, (p0, attempts, failed)) in res.items():
                    f.write(json.dumps({
                        "mech": mech, "pop": popkind, "objective": objkind, "seed": seed,
                        "round": t, "weight": DELTA ** (t - 1), "agent": me, "pid": pop[me]["pid"],
                        "trust": pop[me]["trust"], "position": pos, "opp": opp, "p_A0": p0,
                        "action": acts[me], "points": history[me][-1]["pts"], "parse_failed": failed,
                        "n_attempts": len(attempts), "attempts": attempts, "model": model}) + "\n")
    return cell, seed


CELLS = [("none", "nopersona", "points"), ("none", "persona", "points"),
         ("rep", "nopersona", "points"), ("rep", "persona", "points"),
         ("rep", "persona", "persona")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--parallel-runs", type=int, default=3)
    ap.add_argument("--out", default="results/exp1")
    ap.add_argument("--rounds", type=int, default=T)
    ap.add_argument("--backend", default="ollama")
    ap.add_argument("--max-tokens", type=int, default=900)
    ap.add_argument("--reasoning-effort", default=None)
    args = ap.parse_args()
    globals()["T"] = args.rounds
    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, f"{args.model.replace('/', '_').replace(':', '_')}.jsonl")
    done = set()
    if os.path.exists(out_path):  # resume at run granularity: drop partial runs
        rows = [json.loads(l) for l in open(out_path)]
        counts = {}
        for r in rows:
            key = (r["mech"], r["pop"], r["objective"], r["seed"])
            counts[key] = counts.get(key, 0) + 1
        done = {k for k, c in counts.items() if c == T * N_AGENTS}
        with open(out_path, "w") as f:
            for r in rows:
                if (r["mech"], r["pop"], r["objective"], r["seed"]) in done:
                    f.write(json.dumps(r) + "\n")
    runs = [(c, s) for s in range(args.seeds) for c in CELLS if (*c, s) not in done]
    print(f"{len(runs)} runs to do ({len(done)} complete) -> {out_path}", flush=True)
    before = usage_summary("exp1")
    lock = threading.Lock()
    with ThreadPoolExecutor(args.parallel_runs) as ex:
        for fut in [ex.submit(run, c, s, args.model, out_path, lock, args.backend, args.max_tokens,
                                  args.reasoning_effort) for c, s in runs]:
            cell, seed = fut.result()
            print(f"done {cell} seed={seed}", flush=True)
    after = usage_summary("exp1")
    print("usage this run:", {k: after[k] - before[k] for k in after})


if __name__ == "__main__":
    main()
