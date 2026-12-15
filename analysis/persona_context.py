"""Persona context test (experiments/persona_context.py): by context, mean institutional confidence (Q69-Q73), mean
interpersonal trust items, and individual fidelity = agreement with the own respondent minus agreement with a random
other respondent from the same state (shuffled within state, 200 shuffles). Aggregates only.
Usage: .venv/bin/python -m analysis.persona_context results/world/persona_context_qwen36"""
import collections
import json
import os
import random
import sys
from statistics import mean

INST = ["Q69", "Q70", "Q71", "Q72", "Q73"]


def main(root):
    rows = {json.loads(l)["id"]: json.loads(l) for l in open("data/wvs/personas_india.jsonl")}
    A = [json.loads(l) for l in open(os.path.join(root, "answers.jsonl"))]
    out = {"calls": len(A), "parsed": mean(a["answers"] is not None for a in A)}
    real_inst = [mean(vs) for a in A if a["context"] == "plain"
                 if (vs := [v for q in INST if (v := rows[a["pid"]]["targets"].get(q)) is not None])]
    out["respondents' own institutional confidence (1 high - 4 low)"] = mean(real_inst)
    rng = random.Random(0)
    for ctx in sorted({a["context"] for a in A}):
        S = [a for a in A if a["context"] == ctx and a["answers"]]
        inst = [mean(vs) for a in S if (vs := [a["answers"][q] for q in INST if q in a["answers"]])]
        own = []
        for a in S:
            t = rows[a["pid"]]["targets"]
            own += [a["answers"][q] == t[q] for q in a["answers"] if t.get(q) is not None]
        by = collections.defaultdict(list)
        for a in S:
            by[rows[a["pid"]]["demo"].get("state")].append(a["pid"])
        shuf = []
        for _ in range(200):
            for a in S:
                o = rng.choice(by[rows[a["pid"]]["demo"].get("state")])
                t = rows[o]["targets"]
                shuf += [a["answers"][q] == t[q] for q in a["answers"] if t.get(q) is not None]
        out[ctx] = {"n": len(S), "agent institutional confidence": mean(inst), "own agreement": mean(own),
                    "shuffled-within-state agreement": mean(shuf), "own minus shuffled": mean(own) - mean(shuf)}
    import random as _r
    pid_ctx = {(a["pid"], a["context"]): mean(vs) for a in A if a["answers"]
               if (vs := [a["answers"][q] for q in INST if q in a["answers"]])}
    def flip(c1, c2, n=10000):
        x = [pid_ctx[(p, c1)] - pid_ctx[(p, c2)] for p, c in pid_ctx if c == c1 and (p, c2) in pid_ctx]
        if not x:
            return None
        r, obs = _r.Random(1), mean(x)
        hits = sum(abs(mean(v if r.random() < .5 else -v for v in x)) >= abs(obs) for _ in range(n))
        return {"diff": obs, "n": len(x), "p": (hits + 1) / (n + 1)}
    tests = {"C1 rules_game - plain": flip("rules_game", "plain"), "C2 rules - plain": flip("rules", "plain"),
             "C3 rules - rules_noof": flip("rules", "rules_noof")}
    ps = sorted((v["p"], k) for k, v in tests.items() if v)
    run = 0
    for i, (p, k) in enumerate(ps):
        run = max(run, min(1, (len(ps) - i) * p)); tests[k]["holm"] = run
    out["tests (institutional confidence, 1 high - 4 low)"] = tests
    out["descriptive: game - plain"] = flip("game", "plain")
    print(json.dumps(out, indent=1, default=lambda x: round(x, 3)))
    json.dump(out, open(f"results/persona_context_{os.path.basename(root.rstrip('/'))}.json", "w"), indent=1,
              default=lambda x: round(x, 3))


if __name__ == "__main__":
    main(sys.argv[1])
