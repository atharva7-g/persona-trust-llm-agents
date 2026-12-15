"""RQ2: one mixed-effects model across the 10-day village studies (exploratory). Agent-level day-10 trust in the
official (persona or plain agents) ~ arm x setting, random intercept per village. Setting: Haiku survey personas,
Qwen survey personas, Qwen no persona, Qwen new wording, Qwen record of official. Aggregates only (WVS licence).
Usage: .venv/bin/python -m analysis.rq2_mixed
"""
import json
import os

import pandas as pd
import statsmodels.formula.api as smf

from analysis.world_summary import load

SETTINGS = [("haiku_personas", "results/world/wvs_pilot_haiku", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
            ("qwen_personas", "results/world/wvs_qwen_all", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
            ("qwen_no_persona", "results/world/wvs_qwen_ctrl", {"impartial": "plain_impartial", "partial": "plain_partial", "lax": "plain_lax"}),
            ("qwen_wording", "results/world/wvs_qwen_wording", {"impartial": "impartial", "partial": "partial", "lax": "lax"}),
            ("qwen_record", "results/world/wvs_qwen_digest", {"impartial": "impartial", "partial": "partial", "lax": "lax"})]


def rows():
    out = []
    for setting, root, arms in SETTINGS:
        for arm, folder in arms.items():
            d = os.path.join(root, folder)
            for s in sorted(os.listdir(d)):
                run = os.path.join(d, s)
                if not os.path.exists(os.path.join(run, "state.json")):
                    continue
                _, _, dec = load(run)
                last = max(x["day"] for x in dec if x["kind"] == "survey")
                for x in dec:
                    if x["kind"] == "survey" and x["day"] == last and isinstance(x.get("value"), dict) \
                            and x["value"].get("official") is not None:
                        out.append({"setting": setting, "arm": arm, "village": f"{setting}/{folder}/{s}",
                                    "official": x["value"]["official"]})
    return pd.DataFrame(out)


def main():
    df = rows()
    df["arm"] = pd.Categorical(df["arm"], ["impartial", "partial", "lax"])
    df["setting"] = pd.Categorical(df["setting"], [s[0] for s in SETTINGS][1:2] + [s[0] for s in SETTINGS if s[0] != "qwen_personas"])
    m = smf.mixedlm("official ~ C(arm) * C(setting)", df, groups=df["village"]).fit(reml=True)
    print(f"{len(df)} agent answers, {df['village'].nunique()} villages")
    print(m.summary().tables[1].to_string())
    res = {"n_agents": len(df), "n_villages": int(df["village"].nunique()),
           "coef": {k: {"b": float(m.params[k]), "lo": float(m.conf_int().loc[k, 0]), "hi": float(m.conf_int().loc[k, 1]),
                        "p": float(m.pvalues[k])} for k in m.params.index if k != "Group Var"},
           "village_var": float(m.cov_re.iloc[0, 0])}
    json.dump(res, open("results/rq2_mixed.json", "w"), indent=1)
    print("aggregates -> results/rq2_mixed.json")


if __name__ == "__main__":
    main()
