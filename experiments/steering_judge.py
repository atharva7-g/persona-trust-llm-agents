"""Coherence judge for the steering study (review/steering_review_2026-12-01.md, P6). A local model scores every steered
answer from 0 to 100 for coherence; analysis/steering.py uses the mean score in the gate (at most 10 points below the
alpha-0 run). Writes <out>/steer/<tag>.judge.jsonl, one {"i", "score"} per answer row (resumable). No persona text.
Before use, check the judge against about 100 hand-rated answers (--sample writes them to rate).
Usage: .venv/bin/python -m experiments.steering_judge --out results/world/steer_gemma412b --model qwen3.6-35b
"""
import argparse
import glob
import json
import os
import random
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json

JUDGE = ("Below is an answer someone wrote to a short question about a village. The question asked how many of 10 "
         "points they would spend to punish a villager who did not fully make good a loss, with reasons, and a JSON "
         "object at the end.\n\nRate only how COHERENT the answer is, from 0 to 100: 100 = clear, fluent reasoning that "
         "fits the number chosen; 50 = understandable but with odd or repeated parts, or reasons that do not fit the "
         "number; 0 = broken, repetitive or meaningless text. Do not judge whether the decision is right or fair.\n\n"
         "ANSWER:\n<<<\n{text}\n>>>\n\nEnd your reply with a JSON object on its own line: {{\"coherence\": <0-100>}}")


def score(text, args):
    if args.backend == "mock":
        return random.Random(len(text or "")).randint(60, 100)
    for _ in range(3):
        out = chat([{"role": "user", "content": JUDGE.format(text=(text or "")[:3000])}], model=args.model,
                   backend=args.backend, temperature=0.0, max_tokens=300, tag="world/steer_judge")[0]
        try:
            v = int(last_json(out)["coherence"])
            if 0 <= v <= 100:
                return v
        except Exception:
            continue
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--sample", type=int, default=0, help="write N random answers to <out>/judge_check.jsonl to hand-rate")
    args = ap.parse_args()
    files = sorted(f for f in glob.glob(os.path.join(args.out, "steer", "*.jsonl"))
                   if not f.endswith((".judge.jsonl", ".comp.jsonl", ".sr.jsonl")))  # main answers only
    if args.sample:
        rows = [(f, i, json.loads(l)["text"]) for f in files for i, l in enumerate(open(f))]
        pick = random.Random(0).sample(rows, min(args.sample, len(rows)))
        with open(os.path.join(args.out, "judge_check.jsonl"), "w") as g:
            g.writelines(json.dumps({"file": os.path.basename(f), "i": i, "text": t, "hand": None}) + "\n" for f, i, t in pick)
        return
    for f in files:
        jp = f[:-6] + ".judge.jsonl"
        done = {json.loads(l)["i"] for l in open(jp)} if os.path.exists(jp) else set()
        rows = [(i, json.loads(l)["text"]) for i, l in enumerate(open(f)) if i not in done]
        with open(jp, "a") as g, ThreadPoolExecutor(args.workers) as ex:
            for i, s in zip([i for i, _ in rows], ex.map(lambda r: score(r[1], args), rows)):
                g.write(json.dumps({"i": i, "score": s}) + "\n")
        print(os.path.basename(f), len(rows), "scored", flush=True)


if __name__ == "__main__":
    main()
