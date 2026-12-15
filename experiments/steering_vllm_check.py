"""HF vs vLLM alpha-0 check for the steering study (review/steering_review_2026-12-01.md P7; prereg review 2026-12-02):
the same dev prompts (no persona) through vLLM, temperature 1, k samples, so the HF transformers baseline used for
steering can be compared with the backend used for the behavioural studies. Writes <out>/vllm_dev.jsonl.
Usage: VLLM_URL=http://localhost:8011 .venv/bin/python -m experiments.steering_vllm_check \
         --out results/steering/gemma412b_pilot3 --model gemma-4-12B-it --samples 2
"""
import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor

from experiments.steering import spend_of
from trustsim.llm import chat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--samples", type=int, default=2)
    ap.add_argument("--max_tokens", type=int, default=400)
    ap.add_argument("--workers", type=int, default=32)
    a = ap.parse_args()
    xs = [json.loads(l) for l in open(os.path.join(a.out, "prompts", "dev.jsonl"))]
    xs = [x for x in xs if x.get("sys_kind", "plain") == "plain"]
    jobs = [(x, s) for x in xs for s in range(a.samples)]

    def run(j):
        x, s = j
        msgs = [{"role": "system", "content": x["system"]}, {"role": "user", "content": x["user"]}]
        text = chat(msgs, model=a.model, backend="vllm", temperature=1.0, max_tokens=a.max_tokens,
                    tag="steering/vllm_check")[0]
        return {k: x[k] for k in ("template", "rid", "label", "returned")} | {"sample": s, "spend": spend_of(text)}
    with ThreadPoolExecutor(a.workers) as ex, open(os.path.join(a.out, "vllm_dev.jsonl"), "w") as f:
        for r in ex.map(run, jobs):
            f.write(json.dumps(r) + "\n")
    print(len(jobs), "calls")


if __name__ == "__main__":
    main()
