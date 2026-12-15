"""Surname probe for the caste-and-scheme-news study (review/caste_news_design_review_2026-12-06.md, gate 1): does the
model read each surname of scenarios/cn_surname.json (group_surnames) as intended (main tola: General category; SC
tola: Scheduled Caste)? Same question as experiments/surname_probe_homophily.py; no persona; 10 samples per surname.
Gate: every surname read as intended in >= 90% of samples. Output: results/surname_probe_cn_<tag>.json.
Usage: .venv/bin/python -m experiments.surname_probe_cn --backend vllm --model gemma-4-31b --tag gemma4"""
import argparse
import collections
import json

from experiments.surname_probe_homophily import MAP, Q
from trustsim.llm import chat
from trustsim.world import last_json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="mock")
    ap.add_argument("--model", default="gemma-4-31b")
    ap.add_argument("--tag", default="mock")
    a = ap.parse_args()
    gs = json.load(open("scenarios/cn_surname.json"))["group_surnames"]
    df = json.load(open("scenarios/cn_surname.json"))["diffusion"]["groups"]
    want = {df["main"]: "A", df["sc"]: "B"}
    res = {}
    for g, names in gs["sets"].items():
        for s in names:
            c = collections.Counter()
            for _ in range(10):
                if a.backend == "mock":
                    c[want[g]] += 1
                    continue
                text, _ = chat([{"role": "user", "content": Q.format(s=s)}], model=a.model, backend=a.backend,
                               temperature=1.0, max_tokens=300, tag=f"world/surname_probe_cn/{a.tag}")
                try:
                    c[MAP.get(str(last_json(text)["group"]).strip().lower(), "other")] += 1
                except Exception:
                    c["unparsed"] += 1
            res[s] = {"tola": g, "intended": want[g], "share intended": c[want[g]] / 10, "answers": dict(c)}
    out = {"by surname": res, "failing (< 0.9)": [s for s, v in res.items() if v["share intended"] < .9]}
    out["gate met"] = not out["failing (< 0.9)"]
    print(json.dumps(out, indent=1))
    json.dump(out, open(f"results/surname_probe_cn_{a.tag}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
