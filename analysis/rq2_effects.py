"""RQ2: one table of effect sizes across all culture-village studies. Trust in the official on the last survey day,
impartial minus partial and impartial minus lax, village level: difference in means with a 95% bootstrap CI and
Hedges' g. Aggregates only (WVS licence). Usage: .venv/bin/python -m analysis.rq2_effects
"""
import json
import os
import random

from analysis.r1_full import village
from analysis.world_summary import mean

STUDIES = [  # name, root, {arm: folder}
    ("Haiku, survey personas (pilot)", "results/world/wvs_pilot_haiku", {"i": "impartial", "p": "partial", "l": "lax"}),
    ("Qwen, survey personas (15 seeds)", "results/world/wvs_qwen_all", {"i": "impartial", "p": "partial", "l": "lax"}),
    ("Qwen, no persona", "results/world/wvs_qwen_ctrl", {"i": "plain_impartial", "p": "plain_partial", "l": "plain_lax"}),
    ("Qwen, all trusting", "results/world/wvs_qwen_ctrl", {"i": "trusting_impartial", "p": "trusting_partial"}),
    ("Qwen, all careful", "results/world/wvs_qwen_ctrl", {"i": "careful_impartial", "p": "careful_partial"}),
    ("Qwen, new wording", "results/world/wvs_qwen_wording", {"i": "impartial", "p": "partial", "l": "lax"}),
    ("Qwen, record of official", "results/world/wvs_qwen_digest", {"i": "impartial", "p": "partial", "l": "lax"}),
    ("Qwen, 16 days, day 16", "results/world/wvs_qwen_repair", {"i": "II", "p": "PP"}),
]


def vals(root, arm):
    d = os.path.join(root, arm)
    return [village(os.path.join(d, s))["official"] for s in sorted(os.listdir(d))
            if os.path.exists(os.path.join(d, s, "state.json"))] if os.path.isdir(d) else []


def effect(a, b, n_boot=4000, rng=random.Random(5)):
    diff = mean(a) - mean(b)
    va = sum((x - mean(a)) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mean(b)) ** 2 for x in b) / (len(b) - 1)
    sp = (((len(a) - 1) * va + (len(b) - 1) * vb) / (len(a) + len(b) - 2)) ** 0.5
    g = diff / sp * (1 - 3 / (4 * (len(a) + len(b)) - 9)) if sp else float("nan")
    bs = sorted(mean(rng.choices(a, k=len(a))) - mean(rng.choices(b, k=len(b))) for _ in range(n_boot))
    return {"n": [len(a), len(b)], "diff": diff, "ci": [bs[int(0.025 * n_boot)], bs[int(0.975 * n_boot) - 1]], "g": g}


def main():
    res = {}
    print("study | impartial - partial [95% CI], g | impartial - lax [95% CI], g")
    for name, root, arms in STUDIES:
        row, I = {}, vals(root, arms["i"])
        for k in ("p", "l"):
            if k in arms and I and vals(root, arms[k]):
                row[k] = effect(I, vals(root, arms[k]))
        res[name] = row
        f = lambda e: f"{e['diff']:+.2f} [{e['ci'][0]:+.2f}, {e['ci'][1]:+.2f}], g {e['g']:.1f} (n {e['n'][0]}/{e['n'][1]})" if e else "-"
        print(f"{name} | {f(row.get('p'))} | {f(row.get('l'))}")
    json.dump(res, open("results/rq2_effects.json", "w"), indent=1)
    print("aggregates -> results/rq2_effects.json")


if __name__ == "__main__":
    main()
