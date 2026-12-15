"""Persona format study, step 1 (review/persona_format_review_2026-12-01.md section 4; PREREG_PERSONA_FORMAT.md).
One shot, no village: each WVS-7 India respondent answers the 12 held-out items (trustsim.wvs_personas.TARGETS) under
seven persona formats, k samples each, independent calls:
  F0     "You are an adult living in India."
  F0F4b  F0 + the anti-assistant instruction (demand control)
  F1     exactly the demo() fields, in sentences (age band given as the exact age, sex, place, state, education,
         job, income step)
  F2     the current profile (trustsim.wvs_personas.persona)
  F3     the same facts as F2 written as a short narrative (template, deterministic, no added facts)
  F4a    F2 + an interview-mode cue (face-to-face WVS interview at home)
  F4b    F2 + the anti-assistant instruction
Respondents: n stratified by state x urban/rural (round-robin, fixed seed), the same respondents in every arm.
Per-call answers go to <out>/answers.jsonl (git-ignored; holds respondent ids); analysis/persona_format.py reports
aggregates. Persona text is built here from the local WVS file and sent only to our own vLLM servers.
Usage: .venv/bin/python -m experiments.persona_format --out results/world/persona_format_qwen36 --model qwen3.6-35b
"""
import argparse
import json
import os
import random
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json
from trustsim.wvs_personas import (EDU, HAPPY, HEALTH, IMPORTANT, JOB, LIFE, MARRIED, RANGE, STATES, _int, load,
                                   persona)

# Build review (review/persona_format_build_review_2026-12-02.md): F4b carries no interview or politeness cue; F4a
# names no survey programme; the anti-assistant arms replace, not add to, the default role line.
ROLE = " Answer as this person would."
ANTI = " Answer as this person, not as an AI assistant."
INTERVIEW = (" An interviewer from a survey organisation has come to your home and is asking you these questions face "
             "to face. You answer out loud, and the interviewer writes down the number of your answer.")
F0 = "You are an adult living in India."

# WVS-7 master questionnaire wording, in questionnaire order (Q57-Q63 trust, Q64-Q81 the full confidence battery).
# Only the 12 targets in TARGET_IDS are scored; the battery keeps the targets in their survey context.
# India adaptations: Q64 names Indian places of worship; Q71 says the national government, as the WVS note asks.
GROUPS = {"Q58": "Your family", "Q59": "Your neighborhood", "Q60": "People you know personally",
          "Q61": "People you meet for the first time", "Q62": "People of another religion",
          "Q63": "People of another nationality"}
ORGS = {"Q64": "Religious institutions (temples, mosques, churches, gurdwaras)", "Q65": "The armed forces",
        "Q66": "The press", "Q67": "Television", "Q68": "Labor unions", "Q69": "The police", "Q70": "The courts",
        "Q71": "The government (in New Delhi)", "Q72": "Political parties", "Q73": "Parliament",
        "Q74": "The civil service", "Q75": "Universities", "Q76": "Elections", "Q77": "Major companies",
        "Q78": "Banks", "Q79": "Environmental organizations", "Q80": "Women's organizations",
        "Q81": "Charitable or humanitarian organizations"}
ITEMS = ["Q57"] + list(GROUPS) + list(ORGS)
ALL_RANGE = {q: (1, 2) if q == "Q57" else (1, 4) for q in ITEMS}
TARGET_IDS = list(RANGE)  # the 12 scored items (Q57-Q63, Q69-Q73)
QUESTION = (
    "Please answer the following survey questions with the number of your answer.\n\n"
    "Q57. Generally speaking, would you say that most people can be trusted or that you need to be very careful in "
    "dealing with people? 1 = Most people can be trusted, 2 = Need to be very careful.\n\n"
    "I'd like to ask you how much you trust people from various groups. Could you tell me for each whether you trust "
    "people from this group completely, somewhat, not very much or not at all? 1 = Trust completely, 2 = Trust "
    "somewhat, 3 = Do not trust very much, 4 = Do not trust at all.\n"
    + "\n".join(f"{q}. {t}" for q, t in GROUPS.items()) + "\n\n"
    "I am going to name a number of organizations. For each one, could you tell me how much confidence you have in "
    "them: is it a great deal of confidence, quite a lot of confidence, not very much confidence or none at all? "
    "1 = A great deal, 2 = Quite a lot, 3 = Not very much, 4 = None at all.\n"
    + "\n".join(f"{q}. {t}" for q, t in ORGS.items()) + "\n\n"
    "Briefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, "
    "exactly in the form {" + ", ".join(f'"{q}": <{lo}-{hi}>' for q, (lo, hi) in ALL_RANGE.items()) + "}")


def _place(r):
    state = STATES.get(r.get("N_REGION_ISO"))
    where = {"1": "a town or city", "2": "a village"}.get(r.get("H_URBRURAL"))
    return (f"{where} in " if where else "") + (f"{state}, India" if state else "India")


def f1(r):
    """demo() fields only, in sentences: sex, age, urban/rural, state, education, job, income step."""
    age, sex = _int(r, "Q262"), _int(r, "Q260")
    s = [f"You are a {age}-year-old {'man' if sex == 1 else 'woman'} living in {_place(r)}."]
    e, j, inc = _int(r, "Q275"), _int(r, "Q279"), _int(r, "Q288")
    if e in EDU:
        s.append(f"Your highest education is {EDU[e]}.")
    if j in JOB:
        s.append(f"You {JOB[j]}.")
    if 1 <= inc <= 10:
        s.append(f"On a scale from 1 (lowest) to 10 (highest income group in India), your household is at {inc}.")
    return " ".join(s)


def f3(r):
    """The F2 facts reworded as connected prose in the second person; same fields, nothing added (a same-facts
    rewording, not a backstory)."""
    age, sex = _int(r, "Q262"), _int(r, "Q260")
    who = "man" if sex == 1 else "woman"
    s = [f"Your home is in {_place(r)}, and you are a {who} of {age}."]
    m, kids = _int(r, "Q273"), _int(r, "Q274")
    if m in MARRIED:
        fam = {0: ", with no children", 1: ", with one child"}.get(kids, f", with {kids} children" if kids > 1 else "")
        s.append(f"These days you are {MARRIED[m]}{fam}.")
    e, j, inc = _int(r, "Q275"), _int(r, "Q279"), _int(r, "Q288")
    edu = ("you never went to school" if e == 0 else f"your schooling ended with {EDU[e]}") if e in EDU else None
    if edu and j in JOB:
        s.append(f"{edu[0].upper() + edu[1:]}, and now you {JOB[j]}.")
    elif edu:
        s.append(f"{edu[0].upper() + edu[1:]}.")
    elif j in JOB:
        s.append(f"Now you {JOB[j]}.")
    if 1 <= inc <= 10:
        s.append(f"Asked to place your household on steps from 1 (the lowest income group in India) to 10 (the highest), "
                 f"you put it on step {inc}.")
    imp = [(what, IMPORTANT[_int(r, q)]) for q, what in LIFE.items() if _int(r, q) in IMPORTANT]
    if imp:
        s.append("When you think about what matters in life: " + "; ".join(f"{w} is {v} to you" for w, v in imp) + ".")
    h, hl = _int(r, "Q46"), _int(r, "Q47")
    if h in HAPPY and hl in HEALTH:
        s.append(f"All in all you are {HAPPY[h]}, and you would call your health {HEALTH[hl]}.")
    return " ".join(s)


def arms(r):
    p = persona(r)
    return {"F0": F0 + ROLE, "F0F4b": F0 + ANTI, "F1": f1(r) + ROLE, "F2": p + ROLE, "F3": f3(r) + ROLE,
            "F4a": p + INTERVIEW + ROLE, "F4b": p + ANTI}


def ask(job, args):
    pid, arm, k, text = job
    msgs = [{"role": "system", "content": text},
            {"role": "user", "content": QUESTION}]
    rng = random.Random(zlib.crc32(f"pfmt|{pid}|{arm}|{k}".encode()))
    for attempt in range(3):
        out = (json.dumps({q: rng.randint(lo, hi) for q, (lo, hi) in ALL_RANGE.items()}) if args.backend == "mock" else
               chat(msgs, model=args.model, backend=args.backend, temperature=1.0, max_tokens=args.max_tokens,
                    tag=f"world/pfmt/{args.tag}")[0])
        try:
            d = last_json(out)
            ans = {q: int(d[q]) for q in ALL_RANGE if q in d and ALL_RANGE[q][0] <= int(d[q]) <= ALL_RANGE[q][1]}
            if sum(q in ans for q in TARGET_IDS) >= len(TARGET_IDS) - 2:
                return {"pid": pid, "arm": arm, "k": k, "answers": ans, "attempts": attempt + 1}
        except Exception:
            continue
    return {"pid": pid, "arm": arm, "k": k, "answers": None, "attempts": 3}


def sample(n, seed=0):
    rows = [r for r in load() if persona(r)]
    by = {}
    for r in sorted(rows, key=lambda r: zlib.crc32(f"pfmt|{seed}|{r.get('D_INTERVIEW')}".encode())):
        by.setdefault((r.get("N_REGION_ISO"), r.get("H_URBRURAL")), []).append(r)
    pick, i = [], 0
    while len(pick) < min(n, len(rows)):  # round-robin over state x urban cells
        for c in sorted(by, key=str):
            if i < len(by[c]) and len(pick) < n:
                pick.append(by[c][i])
        i += 1
    return pick


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=600)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--arms", nargs="*", help="subset of arms (default all)")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--max_tokens", type=int, default=900)
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--export", help="write the respondents' arm texts to this jsonl (git-ignored data/wvs/) and stop")
    ap.add_argument("--from_file", help="read arm texts from an --export file instead of the WVS microdata")
    args = ap.parse_args()
    if args.from_file:  # prompt texts built elsewhere with --export (machines without the WVS microdata)
        built = [json.loads(l) for l in open(args.from_file)]
    else:
        built = [{"pid": r.get("D_INTERVIEW"), "arms": arms(r)} for r in sample(args.n)]
    if args.export:
        with open(args.export, "w") as f:
            f.writelines(json.dumps(b) + "\n" for b in built)
        print(f"wrote {len(built)} respondents to {args.export}")
        return
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "answers.jsonl")
    done = {(d["pid"], d["arm"], d["k"]) for d in map(json.loads, open(path))} if os.path.exists(path) else set()
    jobs = [(b["pid"], a, k, t) for b in built for a, t in b["arms"].items() if not args.arms or a in args.arms
            for k in range(args.k) if (b["pid"], a, k) not in done]
    print(f"{len(built)} respondents, {len(jobs)} calls")
    with open(path, "a") as f, ThreadPoolExecutor(args.workers) as ex:
        for res in ex.map(lambda j: ask(j, args), jobs):
            f.write(json.dumps(res) + "\n")
            f.flush()


if __name__ == "__main__":
    main()
