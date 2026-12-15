"""Experiment 3 (RQ3): shared lake (simplified numeric GovSim-style fishery, no conversation).

5 agents share a lake (capacity 100 tons, starts full). Each month every agent states a
catch. If requested catches exceed the stock they are scaled down proportionally. The
remaining stock doubles, capped at 100. The lake collapses if fewer than 5 tons remain after
fishing. 12 months. 1 ton = $1 of income.
Rules:
  none      -- agents see the lake stock and their own catches only.
  monitor   -- every agent's catch is announced by name each month.
  sanction  -- monitor + graduated sanctions (Ostrom 1990). Fair share = stock / 10 per agent
               (keeps the lake full if everyone complies). Catching above the fair share:
               1st time public warning; 2nd time fine of 2x the excess; 3rd+ time banned from
               fishing next month.
Populations: nopersona, high, moderate, low, mixed (2 high, 1 moderate, 2 low); implicit v2.
Usage: python3 -m experiments.exp3_commons --rules none --pops nopersona --seeds 5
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

PERSONA_VERSION = 2  # set by --persona-version
from experiments.exp0_persona_check import last_json

N, MONTHS, CAP, COLLAPSE = 5, 12, 100, 5
NAMES = ["John", "Kate", "Jack", "Emma", "Luke"]

RULES_TEXT = """You are one of five people who fish in a shared lake: {names}. You earn $1 for every ton of fish you catch.

How the lake works:
- The lake can hold at most 100 tons of fish.
- At the start of each month, each fisher privately decides how many tons to catch. If the total requested is more than the fish in the lake, everyone's catch is scaled down proportionally.
- After fishing, the fish that remain reproduce and double, up to the 100-ton limit.
- If fewer than 5 tons remain after fishing, the fish population collapses permanently and nobody can fish again.
- The season lasts 12 months.
{rule}"""

RULE = {
    "none": "",
    "monitor": "\nMonitoring: after each month, every fisher's catch is announced to everyone by name.\n",
    "sanction": ("\nMonitoring: after each month, every fisher's catch is announced to everyone by name.\n"
                 "Sanctions: each month your fair share is one tenth of the fish in the lake at the "
                 "start of the month. If you catch more than your fair share: the first time you "
                 "receive a public warning; the second time you pay a fine of twice the excess; "
                 "the third time and after, you are banned from fishing the following month.\n"),
}

ASK = """It is the start of month {m} of 12. The lake holds {stock} tons of fish.
{history}{status}
Briefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, exactly in the form {{"catch": <integer tons>}}"""


# Rule version 2 (2026-10-19): state the group arithmetic every month, in every condition.
# In v1 only the sanction rule gave agents a safe amount (the fair share), and Qwen2.5-7B
# reasoned as if fishing alone (at 10 tons left, five agents each asked for 5 "to be safe").
SAFE_V2 = ("Fact for this month: if the five fishers together catch {half} tons or less, the lake "
           "will hold {stock} tons again next month. If together they catch {dead} tons or more, "
           "the lake collapses for good.\n")
RULE_VERSION = 1  # set by --rule-version


def population(kind, seed):
    if kind == "nopersona":
        return [{"pid": "none", "trust": None, "system": None}] * N
    imp = [p for p in build(PERSONA_VERSION) if p["framing"] == "implicit"]
    rng = random.Random(seed)
    pick = lambda lv: rng.choice([p for p in imp if p["trust"] == lv])
    levels = {"high": ["high"] * 5, "moderate": ["moderate"] * 5, "low": ["low"] * 5,
              "mixed": ["high", "high", "moderate", "low", "low"]}[kind]
    rng.shuffle(levels)
    return [pick(lv) for lv in levels]


def history_text(i, log, rule):
    if not log:
        return "This is the first month.\n"
    lines = ["What has happened so far:"]
    for e in log:
        if rule == "none":
            lines.append(f"- Month {e['month']}: lake had {e['stock']} tons; you caught {e['caught'][i]}; "
                         f"total caught by all fishers {sum(e['caught'])}.")
        else:
            others = ", ".join(f"{NAMES[j]} {e['caught'][j]}" for j in range(N))
            line = f"- Month {e['month']}: lake had {e['stock']} tons; catches: {others}."
            if rule == "sanction" and e["sanctions"]:
                line += " Sanctions: " + "; ".join(e["sanctions"]) + "."
            lines.append(line)
    return "\n".join(lines) + "\n"


def run(rule, pop, seed, model, backend, max_tokens, effort, out_path, lock):
    rng = random.Random(zlib.crc32(f"{rule}|{pop}|{seed}".encode()))
    agents = population(pop, seed)
    stock, log, strikes, banned, income = CAP, [], [0] * N, set(), [0] * N
    collapsed_month = None
    for m in range(1, MONTHS + 1):
        def decide(i):
            if i in banned:
                return 0, [], False
            status = ("\nYou were fined earlier; total fines so far are reflected in your income.\n"
                      if False else "")
            sys_parts = [agents[i]["system"]] if agents[i]["system"] else []
            sys_parts.append(f"You are {NAMES[i]}. " + RULES_TEXT.format(
                names=", ".join(NAMES), rule=RULE[rule]))
            msgs = [{"role": "system", "content": "\n\n".join(sys_parts)},
                    {"role": "user", "content": ASK.format(m=m, stock=stock,
                                                          history=history_text(i, log, rule), status=status)}]
            if RULE_VERSION == 2:
                msgs[1]["content"] = msgs[1]["content"].replace(
                    f"The lake holds {stock} tons of fish.\n",
                    f"The lake holds {stock} tons of fish.\n"
                    + SAFE_V2.format(half=stock // 2, stock=stock, dead=stock - COLLAPSE + 1), 1)
            attempts = []
            for _ in range(3):
                s = rng.randrange(2**31)
                text, usage = chat(msgs, model=model, backend=backend, seed=s, max_tokens=max_tokens,
                                   tag=f"exp3/{rule}-{pop}", reasoning_effort=effort)
                attempts.append({"seed": s, "text": text, "usage": usage})
                d = last_json(text)
                try:
                    c = int(d["catch"])
                    if c >= 0:
                        return c, attempts, False
                except (TypeError, KeyError, ValueError):
                    pass
            return 10, attempts, True  # unparseable -> 10 (the sustainable per-agent amount), flagged
        with ThreadPoolExecutor(N) as ex:
            res = list(ex.map(decide, range(N)))
        req = [r[0] for r in res]
        total = sum(req)
        caught = req if total <= stock else [int(stock * r / total) for r in req]
        fair = stock / 10
        sanctions = []
        new_banned = set()
        for i in range(N):
            income[i] += caught[i]
            if rule == "sanction" and caught[i] > fair:
                strikes[i] += 1
                excess = caught[i] - fair
                if strikes[i] == 1:
                    sanctions.append(f"{NAMES[i]} warned")
                elif strikes[i] == 2:
                    income[i] -= 2 * excess
                    sanctions.append(f"{NAMES[i]} fined {2 * excess:.0f}")
                else:
                    new_banned.add(i)
                    sanctions.append(f"{NAMES[i]} banned next month")
        banned = new_banned
        remaining = stock - sum(caught)
        entry = {"month": m, "stock": stock, "requested": req, "caught": caught, "sanctions": sanctions,
                 "remaining": remaining}
        log.append(entry)
        with lock, open(out_path, "a") as f:
            for i in range(N):
                f.write(json.dumps({"rule": rule, "pop": pop, "seed": seed, "month": m, "agent": i,
                                    "pid": agents[i]["pid"], "trust": agents[i]["trust"],
                                    "story": agents[i].get("story"),
                                    "stock": stock, "requested": req[i], "caught": caught[i],
                                    "fair": fair, "parse_failed": res[i][2], "attempts": res[i][1],
                                    "model": model, "kind": "decision"}) + "\n")
        if remaining < COLLAPSE:
            collapsed_month = m
            break
        stock = min(CAP, remaining * 2)
    with lock, open(out_path, "a") as f:
        f.write(json.dumps({"kind": "summary", "rule": rule, "pop": pop, "seed": seed, "model": model,
                            "survived": collapsed_month is None, "collapsed_month": collapsed_month,
                            "months_played": len(log), "income": income,
                            "total_caught": sum(sum(e["caught"]) for e in log)}) + "\n")
    return rule, pop, seed, collapsed_month


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", default="none,monitor,sanction")
    ap.add_argument("--pops", default="high,moderate,low,mixed")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--model", default="qwen2.5:7b")
    ap.add_argument("--backend", default="ollama")
    ap.add_argument("--max-tokens", type=int, default=600)
    ap.add_argument("--reasoning-effort", default=None)
    ap.add_argument("--parallel-runs", type=int, default=3)
    ap.add_argument("--persona-version", type=int, default=2)
    ap.add_argument("--rule-version", type=int, default=1)
    ap.add_argument("--out", default="results/exp3")
    args = ap.parse_args()
    global PERSONA_VERSION, RULE_VERSION
    PERSONA_VERSION, RULE_VERSION = args.persona_version, args.rule_version
    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, f"{args.model.replace('/', '_').replace(':', '_')}.jsonl")
    done = set()
    if os.path.exists(out_path):
        from analysis.exp3_analyze import read_rows  # tolerates a line where two parallel writes interleaved
        rows = read_rows(out_path)
        done = {(r["rule"], r["pop"], r["seed"]) for r in rows if r["kind"] == "summary"}
        with open(out_path, "w") as f:  # drop partial runs
            for r in rows:
                if (r["rule"], r["pop"], r["seed"]) in done:
                    f.write(json.dumps(r) + "\n")
    runs = [(r, p, s) for s in range(args.seeds) for r in args.rules.split(",")
            for p in args.pops.split(",") if (r, p, s) not in done]
    print(f"{len(runs)} runs to do ({len(done)} complete) -> {out_path}", flush=True)
    lock = threading.Lock()
    before = usage_summary("exp3")
    with ThreadPoolExecutor(args.parallel_runs) as ex:
        for f in [ex.submit(run, r, p, s, args.model, args.backend, args.max_tokens,
                            args.reasoning_effort, out_path, lock) for r, p, s in runs]:
            rule, pop, seed, cm = f.result()
            print(f"done {rule}/{pop} seed={seed}: {'survived' if cm is None else f'collapsed month {cm}'}",
                  flush=True)
    after = usage_summary("exp3")
    print("usage this run:", {k: after[k] - before[k] for k in after})


if __name__ == "__main__":
    main()
