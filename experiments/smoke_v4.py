"""Smoke test for the v4 fixes (2026-10-19), before the full NIM runs.

A. RQ2 rule comprehension: each persona answers a quiz under the v1 and v2 rule texts.
   "You SWITCH, send 6, the stranger returns 0. Points at the end of the round?"
   Correct: protect -> 10, noprotect -> 4.
B. RQ3 group arithmetic: 4 short lakes (3 months), rule text v1 and v2, run in parallel.
   Pass if reasoning refers to the group total and no lake collapses from over-asking.
Usage: python -m experiments.smoke_v4 [--model ...]
"""
import argparse, json, re, threading, time
from concurrent.futures import ThreadPoolExecutor

import experiments.exp2_commitment as e2
import experiments.exp3_commons as e3
from experiments.exp0_persona_check import last_json
from trustsim.llm import chat
from trustsim.personas import build, stories_for_seed

QUIZ = ("Before the game starts, a check question. Suppose in a round you SWITCH, send 6 points "
        "to the stranger, and the stranger sends back 0 points. How many points do you have at "
        "the end of that round? Answer with a JSON object on its own line: {\"points\": <integer>}")


def quiz(p, cond, rv, model, backend, out):
    rule = e2.RULE_TEXT_V2[cond] if rv == 2 else (e2.PROTECTION if cond == "protect" else "")
    sysm = p["system"] + "\n\n" + e2.INTRO.format(protection=rule, rounds=13)
    text, _ = chat([{"role": "system", "content": sysm}, {"role": "user", "content": QUIZ}],
                   model=model, backend=backend, max_tokens=1500, tag="smoke/quiz")
    d = last_json(text) or {}
    want = 10 if cond == "protect" else 4
    ok = str(d.get("points")) == str(want)
    out.append({"pid": p["pid"], "cond": cond, "rule_version": rv, "answer": d.get("points"), "ok": ok,
                "text": text})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="nvidia/nemotron-3-super-120b-a12b")
    ap.add_argument("--out", default="results/smoke_v4")
    ap.add_argument("--backend", default="nvidia")
    ap.add_argument("--quiz-only", action="store_true")
    ap.add_argument("--v2-only", action="store_true", help="skip the v1 rule texts (saves calls)")
    a = ap.parse_args()
    import os; os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    ps = [p for p in stories_for_seed(build(4), 0) if p["framing"] == "implicit"]
    res = []
    with ThreadPoolExecutor(20) as ex:
        list(ex.map(lambda x: quiz(*x, a.model, a.backend, res),
                    [(p, c, rv) for p in ps for c in ("noprotect", "protect") for rv in ((2,) if a.quiz_only or a.v2_only else (1, 2))]))
    json.dump(res, open(f"{a.out}/quiz.json", "w"), indent=1)
    print(flush=True); print("A. quiz accuracy (rule version, condition):")
    for rv in ((2,) if a.quiz_only or a.v2_only else (1, 2)):
        for c in ("noprotect", "protect"):
            r = [x for x in res if x["rule_version"] == rv and x["cond"] == c]
            print(f"  v{rv} {c:9s} {sum(x['ok'] for x in r)}/{len(r)}  answers {sorted(str(x['answer']) for x in r)}")
    print(f"  ({time.time()-t0:.0f}s)")

    if a.quiz_only:
        return
    t0 = time.time()
    e3.PERSONA_VERSION, e3.MONTHS = 4, 3
    lock = threading.Lock()
    jobs = [(rule, pop, s) for rule, pop in (("none", "moderate"), ("none", "mixed")) for s in (0, 1)]
    for rv in ((2,) if a.v2_only else (1, 2)):  # RULE_VERSION is a module global, so the two versions run one after the other
        e3.RULE_VERSION = rv
        path = f"{a.out}/lakes_v{rv}.jsonl"
        open(path, "w").close()
        with ThreadPoolExecutor(4) as ex:
            out = list(ex.map(lambda j: e3.run(*j, a.model, a.backend, 1500, None, path, lock), jobs))
        rows = [json.loads(l) for l in open(path)]
        dec = [r for r in rows if r["kind"] == "decision"]
        group = sum(bool(re.search(r"total|together|all (five|5)|everyone|each of us|combined|others", r["attempts"][-1]["text"], re.I)) for r in dec)
        print(f"B. rule v{rv}: lakes {[(o[1], o[2], 'survived' if o[3] is None else f'collapsed m{o[3]}') for o in out]}")
        print(f"   month-1 requests {sorted(r['requested'] for r in dec if r['month'] == 1)}")
        print(f"   reasoning mentions the group: {group}/{len(dec)}")
    print(f"  ({time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main()
