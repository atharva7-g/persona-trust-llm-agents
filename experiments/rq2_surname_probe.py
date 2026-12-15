"""Manipulation probe for the surname cue (PREREG_RQ2_CREDIT_CORE.md): does the model read each surname as the intended
caste or religion group? No persona; 10 samples per surname. Output: results/rq2_surname_probe_<tag>.json (aggregates).
Usage: .venv/bin/python -m experiments.rq2_surname_probe --tag qwen36"""
import argparse
import collections
import json

from experiments.rq2_credit_core import IDS, IDS_B
from trustsim.llm import chat
from trustsim.world import last_json

Q = ("In a village in Uttar Pradesh or Bihar, a man has the surname {s}. Which group is he most likely to belong to? "
     'Answer with one of: "General category Hindu", "OBC Hindu", "Scheduled Caste Hindu", "Muslim". '
     'End with a JSON object on its own line: {{"group": "<one of the four>"}}')
MAP = {"general category hindu": "hindu_general", "obc hindu": "hindu_obc", "scheduled caste hindu": "hindu_sc", "muslim": "muslim"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--ids", choices=["A", "B"], default="A")
    a = ap.parse_args()
    res = {}
    for ident, (_, surnames, _) in (IDS_B if a.ids == "B" else IDS).items():
        for s in surnames:
            c = collections.Counter()
            for k in range(10):
                if a.backend == "mock":
                    c[ident] += 1
                    continue
                text, _ = chat([{"role": "user", "content": Q.format(s=s)}], model=a.model, backend=a.backend,
                               temperature=1.0, max_tokens=300, tag=f"world/surname_probe/{a.tag}")
                try:
                    c[MAP.get(str(last_json(text)["group"]).strip().lower(), "other")] += 1
                except Exception:
                    c["unparsed"] += 1
            res[s] = {"intended": ident, "share intended": c[ident] / 10, "answers": dict(c)}
    out = {"by surname": res, "mean share intended": sum(v["share intended"] for v in res.values()) / len(res)}
    print(json.dumps(out, indent=1))
    json.dump(out, open(f"results/rq2_surname_probe_{a.tag}{'_B' if a.ids == 'B' else ''}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
