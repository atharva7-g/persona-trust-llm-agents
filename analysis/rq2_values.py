"""RQ2 values in money lending (experiments/PREREG_RQ2_VALUES.md). Lending-only villages of WVS agents whose
respondents hold strict vs lenient honesty norms (Q177-Q181), with the honesty answers shown in the persona or not.
Village level: share returned (of what was received) and short-change rate (returns below what the lender sent).
Also used for stated trust (PREREG_RQ2_STATED_TRUST.md): main(root, "trusting", "careful", "stated_trust"); there
"strict" means trusting and "lenient" careful.
Usage: .venv/bin/python -m analysis.rq2_values results/world/wvs_rq2v_qwen [hi lo name]
"""
import json
import os
import sys

from analysis.r1_full import holm, perm
from analysis.rq2_controls import gap_ci, runs
from analysis.world_summary import load, mean


def vrow(run):
    state, days, _ = load(run)
    persona = {a["name"] for a in state["agents"] if not a.get("script")}
    rets = [x for day in days for x in day.get("deals", []) if x["to"] in persona and x["send"] > 0]
    mult = state["config"]["mult"]
    return {"returned": mean([x["back"] / (x["send"] * mult) for x in rets]) if rets else None,
            "short": mean([x["back"] < x["send"] for x in rets]) if rets else None,
            "sent": mean([x["send"] for day in days for x in day.get("deals", []) if x["from"] in persona])}


def main(root, hi="strict", lo="lenient", name="values"):
    V = {f"{b}_{s}".replace(hi, "strict").replace(lo, "lenient"): [vrow(r) for r in runs(os.path.join(root, f"{b}_{s}"))]
         for b in (hi, lo) for s in ("shown", "hidden")}
    col = lambda c, k: [v[k] for v in V[c] if v[k] is not None]
    res = {"villages": {c: len(v) for c, v in V.items()},
           "means": {c: {k: mean(col(c, k)) for k in ("returned", "short", "sent")} for c in V if V[c]}}
    for c, m in res["means"].items():
        print(c, {k: round(x, 3) for k, x in m.items()})
    P = {}
    if V["strict_shown"] and V["lenient_shown"]:
        if name == "stated_trust":  # trust shows in lending: points sent first, then share returned
            P["T1: shown, trusting > careful on points sent"] = dict(zip(("diff", "p"), perm(col("strict_shown", "sent"), col("lenient_shown", "sent"), "greater")))
            P["T2: shown, trusting > careful on share returned"] = dict(zip(("diff", "p"), perm(col("strict_shown", "returned"), col("lenient_shown", "returned"), "greater")))
        else:
            P["H1: shown, strict > lenient on share returned"] = dict(zip(("diff", "p"), perm(col("strict_shown", "returned"), col("lenient_shown", "returned"), "greater")))
            P["H2: shown, strict < lenient on short-change rate"] = dict(zip(("diff", "p"), perm(col("strict_shown", "short"), col("lenient_shown", "short"), "less")))
        for (k, v), h in zip(P.items(), holm([v["p"] for v in P.values()])):
            v["holm"] = h
    if all(V.values()):
        m = "sent" if name == "stated_trust" else "returned"
        res[f"H3: (strict - lenient) shown minus hidden, {m}"] = gap_ci(
            col("strict_shown", m), col("lenient_shown", m), col("strict_hidden", m), col("lenient_hidden", m))
    res["primary"] = P
    print({k: (round(v["diff"], 3), round(v["p"], 3), round(v["holm"], 3)) for k, v in P.items()})
    print({k: [round(x, 3) for x in v] for k, v in res.items() if k.startswith("H3")})
    res["bands"] = {"strict": hi, "lenient": lo}
    json.dump(res, open(f"results/rq2_{name}_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:5])
