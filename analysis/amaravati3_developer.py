"""Amaravati v3 amendment 1: private-developer control. Compares the conduct effect on the year-6 stated chance when
the state makes the offer (risky, threat cells of the main run) and when a licensed developer does (same seeds).
Usage: .venv/bin/python -m analysis.amaravati3_developer results/world/wvs_amaravati3_qwen36 results/world/wvs_amaravati3dev_qwen36"""
import json
import os
import random
import sys

from analysis.amaravati3 import village
from analysis.r1_full import perm
from analysis.rq2_controls import runs
from analysis.world_summary import load, mean


def chances(root, arm):
    return [v["chance"] for v in map(village, runs(os.path.join(root, arm))) if v["chance"] is not None]


def check(root, arm):
    out = []
    for r in runs(os.path.join(root, arm)):
        _, _, dec = load(r)
        out += [d["value"] == "developer" for d in dec if d["kind"] == "who" and d.get("value")]
    return mean(out) if out else None


def main(state_root, dev_root):
    c = {"on_state": chances(state_root, "on_time_risky_threat"), "st_state": chances(state_root, "stalled_risky_threat"),
         "on_dev": chances(dev_root, "on_time_developer_threat"), "st_dev": chances(dev_root, "stalled_developer_threat")}
    stat = lambda c: (mean(c["on_state"]) - mean(c["st_state"])) - (mean(c["on_dev"]) - mean(c["st_dev"]))
    obs, rng, k, n = stat(c), random.Random(0), 0, 100000
    for _ in range(n):
        s = {}
        for o in ("state", "dev"):
            xs = c[f"on_{o}"] + c[f"st_{o}"]
            rng.shuffle(xs)
            m = len(c[f"on_{o}"])
            s[f"on_{o}"], s[f"st_{o}"] = xs[:m], xs[m:]
        k += abs(stat(s)) >= abs(obs) - 1e-12
    res = {"villages": {k_: len(v) for k_, v in c.items()}, "means": {k_: mean(v) for k_, v in c.items()},
           "manipulation check: share answering 'developer'": {a: check(dev_root, a) for a in ("on_time_developer_threat", "stalled_developer_threat")},
           "D1 developer conduct effect (two-sided)": dict(zip(("diff", "p"), perm(c["on_dev"], c["st_dev"], "two"))),
           "D2 state minus developer conduct effect (two-sided)": {"diff": obs, "p": k / n}}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open("results/amaravati3_developer.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
