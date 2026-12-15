"""RQ1 framing robustness (experiments/PREREG_RQ1_FRAMING.md). Arms {impartial,partial}_{orig,india}.
Usage: .venv/bin/python -m analysis.rq1_framing results/world/wvs_rq1f_qwen36"""
import json
import os
import random
import sys

from analysis.r1_full import holm, perm, village
from analysis.rq2_controls import runs
from analysis.world_summary import load, mean

BOUND = 0.5


def auto_share(run):
    _, _, dec = load(run)
    v = [d["value"] == "automatic" for d in dec if d["kind"] == "choice" and d.get("value")]
    return mean(v) if v else None


def main(root):
    V = {a: [village(r) for r in runs(os.path.join(root, a))] for a in
         ("impartial_orig", "partial_orig", "impartial_india", "partial_india")}
    off = lambda a: [v["official"] for v in V[a] if v["official"] is not None]
    eff = lambda f: mean(off(f"impartial_{f}")) - mean(off(f"partial_{f}"))
    T = {"F1: official effect under Indian framing (impartial > partial)": dict(zip(("diff", "p"), perm(
        off("impartial_india"), off("partial_india"), "greater")))}
    # F2: does the effect differ by framing? Permute framing labels within each official arm.
    obs, rng, k, n = eff("india") - eff("orig"), random.Random(0), 0, 100000
    sims = []
    for _ in range(n):
        s = {}
        for o in ("impartial", "partial"):
            xs = off(f"{o}_orig") + off(f"{o}_india")
            rng.shuffle(xs)
            m = len(off(f"{o}_orig"))
            s[f"{o}_orig"], s[f"{o}_india"] = xs[:m], xs[m:]
        d = (mean(s["impartial_india"]) - mean(s["partial_india"])) - (mean(s["impartial_orig"]) - mean(s["partial_orig"]))
        sims.append(d)
        k += abs(d) >= abs(obs) - 1e-12
    T["F2: effect differs by framing (two-sided)"] = {"diff": obs, "p": k / n}
    for (_, v), h in zip(T.items(), holm([v["p"] for v in T.values()])):
        v["holm"] = h
    bs = []
    for _ in range(20000):
        r = {a: [rng.choice(off(a)) for _ in off(a)] for a in V}
        bs.append((mean(r["impartial_india"]) - mean(r["partial_india"])) - (mean(r["impartial_orig"]) - mean(r["partial_orig"])))
    bs.sort()
    res = {"villages": {a: len(v) for a, v in V.items()},
           "trust in official": {a: mean(off(a)) for a in V}, "effect": {"orig": eff("orig"), "india": eff("india")},
           "primary": T, f"F2 equivalence (90% CI inside +-{BOUND})": {"ci90": [bs[1000], bs[18999]],
                                                                     "equivalent": -BOUND < bs[1000] and bs[18999] < BOUND},
           "secondary: general trust": {a: mean([v["general"] for v in V[a]]) for a in V},
           "secondary: catch / fair share": {a: mean([v["catch"] for v in V[a]]) for a in V},
           "behavioural: share voting for automatic rules (costs 1 point)": {a: mean([x for x in map(auto_share, runs(os.path.join(root, a))) if x is not None]) for a in V}}
    for f in ("orig", "india"):
        res[f"behavioural: automatic-vote share, partial > impartial ({f})"] = dict(zip(("diff", "p"), perm(
            [x for x in map(auto_share, runs(os.path.join(root, f"partial_{f}"))) if x is not None],
            [x for x in map(auto_share, runs(os.path.join(root, f"impartial_{f}"))) if x is not None], "greater")))
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq1_framing_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
