"""RQ2 stage 1, shuffled-persona baseline (exploratory, not pre-registered). Does an agent agree with its own
respondent more than with another respondent? Shuffle which respondent each agent answer is scored against
(all respondents, or within the same state), 2,000 times. p = share of shuffles with agreement >= own.
Aggregates only (WVS licence). Usage: .venv/bin/python -m analysis.rq2_shuffle <backend> <model tag>
"""
import json
import random
import sys

from analysis.rq2_stage1 import exact, load
from trustsim.wvs_personas import TARGETS


def main(backend, tag, n=2000):
    rows = [r for r in load(f"data/wvs/rq2s1_full_r0_{backend}_{tag}_n*.jsonl") if r["agent"]]
    rng = random.Random(11)
    states = {}
    for i, r in enumerate(rows):
        states.setdefault(r["demo"]["state"], []).append(i)
    res = {"n": len(rows)}
    print(f"{len(rows)} agents. item | own | shuffled all (p) | shuffled within state (p)")
    for q in TARGETS:
        own = exact([(r["agent"], r["targets"]) for r in rows], q)
        out = {"own": own}
        for name, groups in (("all", [list(range(len(rows)))]), ("state", list(states.values()))):
            sims = []
            for _ in range(n):
                perm = list(range(len(rows)))
                for g in groups:
                    sh = g[:]
                    rng.shuffle(sh)
                    for a, b in zip(g, sh):
                        perm[a] = b
                sims.append(exact([(rows[i]["agent"], rows[perm[i]]["targets"]) for i in range(len(rows))], q))
            out[name] = {"mean": sum(sims) / n, "p": sum(s >= own for s in sims) / n}
        res[q] = out
        print(f"{q} | {own:.3f} | {out['all']['mean']:.3f} ({out['all']['p']:.3f}) | "
              f"{out['state']['mean']:.3f} ({out['state']['p']:.3f})")
    json.dump(res, open(f"results/rq2_shuffle_{backend}_{tag}.json", "w"), indent=1)
    print(f"aggregates -> results/rq2_shuffle_{backend}_{tag}.json")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
