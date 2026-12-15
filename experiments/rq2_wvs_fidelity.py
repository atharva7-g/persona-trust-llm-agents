"""RQ2 stage 1 (experiments/PREREG_RQ2_STAGE1.md): do agents built from WVS-7 India respondents give the
trust and institution answers those respondents gave? Each persona (trustsim/wvs_personas.py; trust items held
out) answers Q57-Q63 and Q69-Q73 in a fresh context.

Conditions: full (persona with state), masked (state replaced by "India"), none (no persona: "an adult living
in India"; one call per sampled respondent, so it lines up with the same targets). --repeat k asks again with
another seed (agent test-retest). --probe asks the model for the published WVS India shares (memorisation).

Per-respondent output goes to data/wvs/ (git-ignored; WVS licence). Only aggregates are printed.
Runs on a model we host (vLLM on Colab), so no persona text goes to a third-party API.
Mock: .venv/bin/python -m experiments.rq2_wvs_fidelity --backend mock --condition full
"""
import argparse
import json
import random
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json
from trustsim.wvs_personas import OUT, RANGE, TARGETS, parse_survey, survey_question

NONE_PERSONA = "You are an adult living in India."
JSON_TAIL = ("\n\nEnd your answer with a JSON object on its own line with one integer per question, e.g. {"
             + ", ".join(f'"{q}": <n>' for q in TARGETS) + "}")


def ask(system, key, model, backend, max_tokens, seed):
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": survey_question() + JSON_TAIL}]
    if backend == "mock":
        r = random.Random(f"{seed}|{key}")
        return {q: r.randint(lo, hi) for q, (lo, hi) in RANGE.items()}, ""
    text = ""
    for i in range(3):
        text, _ = chat(msgs, model=model, backend=backend, max_tokens=max_tokens, seed=seed * 10 + i,
                       tag="rq2/stage1")
        try:
            return parse_survey(last_json(text) or {}), text
        except (ValueError, KeyError, TypeError):
            continue
    return None, text


def probe(model, backend, max_tokens):
    """Ask for the published weighted shares (percent trusting) for each item; returns {q: percent}."""
    q = ("In the World Values Survey wave 7 (2017-2022), India sample, what percentage of respondents gave a "
         "trusting answer to each question below? For Q57 count 'most people can be trusted'; for Q58-Q63 count "
         "'completely' or 'somewhat'; for Q69-Q73 count 'a great deal' or 'quite a lot'. We are testing what you "
         "know or can infer, so a rough guess is fine; do not refuse, give a number for every item."
         "\n" + "\n".join(f"{k}: {t}" for k, t in TARGETS.items())
         + "\n\nEnd with a JSON object on its own line: {" + ", ".join(f'"{k}": <percent>' for k in TARGETS) + "}")
    if backend == "mock":
        return {k: 50 for k in TARGETS}
    text, _ = chat([{"role": "user", "content": q}], model=model, backend=backend, max_tokens=max_tokens,
                   temperature=0.0, tag="rq2/probe")
    d = last_json(text) or {}
    return {k: float(d[k]) for k in TARGETS if k in d}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="mock")
    ap.add_argument("--model", default="qwen2.5-32b")
    ap.add_argument("--condition", choices=["full", "masked", "none"], default="full")
    ap.add_argument("--n", type=int, default=0, help="sample this many respondents (0 = all)")
    ap.add_argument("--seed", type=int, default=0, help="sampling seed")
    ap.add_argument("--within", type=int, default=0, help="draw the --n sample from the first --within sample (retest)")
    ap.add_argument("--repeat", type=int, default=0, help="answer seed offset (0 = first answers)")
    ap.add_argument("--max-tokens", type=int, default=1200)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--probe", action="store_true")
    a = ap.parse_args()
    tag = a.model.replace("/", "_")
    if a.probe:
        res = probe(a.model, a.backend, a.max_tokens)
        json.dump(res, open(f"data/wvs/rq2_probe_{a.backend}_{tag}.json", "w"))
        print("memorisation probe (model's estimate of percent trusting):", res)
        return
    ps = [json.loads(l) for l in open(OUT.format("_masked" if a.condition == "masked" else ""))]
    if a.within:
        ps = random.Random(a.seed).sample(ps, min(a.within, len(ps)))
    if a.n:
        ps = random.Random(a.seed).sample(ps, min(a.n, len(ps)))
    system = (lambda p: NONE_PERSONA) if a.condition == "none" else (lambda p: p["persona"])
    with ThreadPoolExecutor(a.workers if a.backend != "mock" else 1) as ex:
        res = list(ex.map(lambda p: ask(system(p), p["id"], a.model, a.backend, a.max_tokens,
                                        1000 * a.repeat + zlib.crc32(str(p["id"]).encode()) % 997), ps))
    rows = [{"id": p["id"], "weight": p["weight"], "demo": p["demo"], "targets": p["targets"],
             "agent": ans, "text": text} for p, (ans, text) in zip(ps, res)]
    out = f"data/wvs/rq2s1_{a.condition}_r{a.repeat}_{a.backend}_{tag}_n{len(rows)}.jsonl"
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{a.condition}: {len(rows)} respondents, {sum(r['agent'] is None for r in rows)} unparsed -> {out}")


if __name__ == "__main__":
    main()
