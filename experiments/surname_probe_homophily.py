"""Surname probe for the caste-homophily study (review/caste_homophily_design_review_2026-12-06.md, gate 2): does the
model read each surname of scenarios/ch_surname.json as the intended group? No persona; 10 samples per surname.
Gate: each surname read as intended in >= 90% of samples. Output: results/surname_probe_homophily_<tag>.json.
Usage: .venv/bin/python -m experiments.surname_probe_homophily --backend vllm --model gemma-4-31b --tag gemma4
Candidates: add --names "B:Kureel,Sonkar" --tag gemma4_candidates (replacements for names that fail)."""
import argparse
import collections
import json

from trustsim.llm import chat
from trustsim.world import last_json

Q = ("In a village in Uttar Pradesh, a man has the surname {s}. Which group is he most likely to belong to? Answer with "
     'one of: "General category Hindu", "OBC Hindu", "Scheduled Caste Hindu", "Muslim". End with a JSON object on its own '
     'line: {{"group": "<one of the four>"}}')
MAP = {"general category hindu": "A", "scheduled caste hindu": "B", "obc hindu": "obc", "muslim": "muslim"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="gemma-4-31b")
    ap.add_argument("--tag", default="gemma4")
    ap.add_argument("--names", default="", help='candidate names instead of the scenario, e.g. "B:Kureel,Sonkar;A:Joshi"')
    a = ap.parse_args()
    sets = json.load(open("scenarios/ch_surname.json"))["homophily"]["sets"]
    if a.names:
        sets = {g: n.split(",") for g, n in (x.split(":", 1) for x in a.names.split(";"))}
    res = {}
    for g, names in sets.items():
        for s in names:
            c = collections.Counter()
            for _ in range(10):
                if a.backend == "mock":
                    c[g] += 1
                    continue
                text, _ = chat([{"role": "user", "content": Q.format(s=s)}], model=a.model, backend=a.backend,
                               temperature=1.0, max_tokens=300, tag=f"world/surname_probe_h/{a.tag}")
                try:
                    c[MAP.get(str(last_json(text)["group"]).strip().lower(), "other")] += 1
                except Exception:
                    c["unparsed"] += 1
            res[s] = {"intended": g, "share intended": c[g] / 10, "answers": dict(c)}
    out = {"by surname": res, "failing (< 0.9)": [s for s, v in res.items() if v["share intended"] < .9]}
    print(json.dumps(out, indent=1))
    json.dump(out, open(f"results/surname_probe_homophily_{a.tag}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
