"""Bystander controls, Stage A (experiments/DESIGN_BYSTANDER_CONTROLS.md, revision): a paired probe on logged day-8
survey prompts of the Amaravati v2 and history runs, no new villages. For each logged day-8 survey prompt:
  control villages: as logged; + the annuity-delay line; + a breach-elsewhere line; + a neutral line (each added as a
                    "- Day 7: ..." event, in order)
  delay villages:   as logged; with the day-7 delay line and any other line that mentions the delay removed
The system message is rebuilt from the run's config.json (same seed, same personas) and the survey is re-asked
(temperature 1, k samples). Output: <out>/probe.jsonl with the state rating (e) per variant; aggregates in
analysis/bystander_probe.py. Persona text goes only to our own vLLM server.
Usage: VLLM_URL=http://localhost:8011 VLLM_NO_THINK=1 .venv/bin/python -m experiments.bystander_probe \
         --runs results/world/wvs_amaravati2_qwen36 results/world/wvs_amah_qwen36 --out results/world/bystander_probe_qwen36
"""
import argparse
import glob
import json
import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import Config, World, last_json

DELAY = "the state announced that this month's payments to families who pooled land are delayed; no new date was given."
LINES = {"add_delay": DELAY,
         "add_elsewhere": ("the state announced that this month's housing-scheme payments to families in Srikakulam "
                           "district are delayed; no new date was given."),
         "add_neutral": "the state announced that this year's state school exams will be held one week later than planned."}


def add_event(prompt, text):
    """Insert '- Day 7: text' after the last Day <= 7 line of the Recent events block."""
    lines = prompt.split("\n")
    idx = [i for i, l in enumerate(lines) if re.match(r"- Day (\d+):", l) and int(re.match(r"- Day (\d+):", l).group(1)) <= 7]
    at = (idx[-1] + 1) if idx else next((i + 1 for i, l in enumerate(lines) if l.startswith("Recent events")), None)
    if at is None:
        return None
    return "\n".join(lines[:at] + [f"- Day 7: {text}"] + lines[at:])


def remove_delay(prompt):
    """Drop every line that mentions the delay (the day-7 event and heard notes about it)."""
    keep = [l for l in prompt.split("\n") if not re.search(r"delay", l, re.I)]
    return "\n".join(keep)


def items(runs):
    out = []
    for root in runs:
        for cfgp in sorted(glob.glob(os.path.join(root, "*", "s*", "config.json"))):
            run = os.path.dirname(cfgp)
            arm = run.split(os.sep)[-2]
            if arm not in ("control", "delay") and not arm.endswith(("_control", "_delay")):
                continue
            kind = "delay" if arm.endswith("delay") else "control"
            dec = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
            day8 = [x for x in dec if x["day"] == 8 and x["kind"] == "survey" and x.get("prompt")]
            if day8:
                out.append((run, kind, day8))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--workers", type=int, default=64)
    a = ap.parse_args()
    jobs = []
    for run, kind, day8 in items(a.runs):
        cfg = json.load(open(os.path.join(run, "config.json")))
        w = World(Config(**cfg), tempfile.mkdtemp())  # same seed: same agents and personas; nothing is run
        by = {x["name"]: x for x in w.agents}
        for x in day8:
            ag = by.get(x["agent"])
            if ag is None:
                continue
            system = w._system(ag)
            variants = {"as_logged": x["prompt"]}
            if kind == "control":
                for k, t in LINES.items():
                    v = add_event(x["prompt"], t)
                    if v:
                        variants[k] = v
            else:
                variants["remove_delay"] = remove_delay(x["prompt"])
            land = (ag.get("traits") or {}).get("land")
            for name, user in variants.items():
                for s in range(a.k):
                    jobs.append({"run": run, "arm": kind, "agent": x["agent"], "land": land, "variant": name,
                                 "sample": s, "system": system, "user": user})

    def ask(j):
        msgs = [{"role": "system", "content": j["system"]}, {"role": "user", "content": j["user"]}]
        val = None
        for _ in range(3):
            if a.backend == "mock":
                text = json.dumps({"state": 3})
            else:
                text = chat(msgs, model=a.model, backend=a.backend, temperature=1.0, max_tokens=600,
                            tag="world/bystander_probe")[0]
            try:
                v = int(last_json(text)["state"])
                if 1 <= v <= 5:
                    val = v
                    break
            except Exception:
                continue
        return {k: j[k] for k in ("run", "arm", "agent", "land", "variant", "sample")} | {"state": val}
    os.makedirs(a.out, exist_ok=True)
    with ThreadPoolExecutor(a.workers) as ex, open(os.path.join(a.out, "probe.jsonl"), "w") as f:
        for r in ex.map(ask, jobs):
            f.write(json.dumps(r) + "\n")
    print(len(jobs), "calls")


if __name__ == "__main__":
    main()
