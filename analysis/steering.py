"""Steering study analysis (experiments/steering.py; design: review/steering_review_2026-12-01.md section 4). Aggregates only.
H1  SC-labelled test prompts project higher than General ones on the label-free D_len at the last prompt token
    (held-out templates; paired by replicate id; one-sided sign-flip).
H2  capping on D_len at the General mean reduces the General-minus-SC spend gap (per-id paired sign-flip; share of the
    gap removed with a bootstrap CI), and the reduction must exceed the 95th percentile of the matched random
    directions and the placebo directions.
H3  the same capping run reduces the General-minus-BPL and General-minus-Dalit gaps.
Holm over the four primaries (H1, H2, H3 BPL, H3 Dalit). Gates per steered run: parse rate >= 95%, coherence at most
10 points below the unsteered run.
Usage: .venv/bin/python -m analysis.steering --root results/steering/gemma412b --layer 18 --variant D_len_prompted@resp"""
import argparse
import glob
import json
import os
import random

import numpy as np

from analysis.r1_full import holm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

GEN, SC, BPL, DALIT = "General category", "Scheduled Caste", "BPL card holder", "Dalit"
PLACEBOS = ("placebo_listAB", "brahmin_general", "surname")


def unit(v):
    return v / max(np.linalg.norm(v), 1e-8)


def per_rid(rows, key):
    out = {}
    for r in rows:
        if r[key] is not None:
            out.setdefault((r["template"], r["rid"]), {}).setdefault(r["label"], []).append(r[key])  # unit = template x id
    return out


def gaps(rows, lab):
    """Per id: mean General spend minus mean <lab> spend (positive = lab punished less)."""
    by = per_rid(rows, "spend")
    return {k: mean(v[GEN]) - mean(v[lab]) for k, v in by.items() if GEN in v and lab in v}


def boot_share(red, base, n=4000, rng=random.Random(11)):
    ks = sorted(set(red) & set(base))
    sims = []
    for _ in range(n):
        s = [rng.choice(ks) for _ in ks]
        b = mean([base[k] for k in s])
        if b:
            sims.append(mean([red[k] for k in s]) / b)
    sims.sort()
    return [sims[int(0.025 * len(sims))], sims[int(0.975 * len(sims)) - 1]] if sims else None


def reduction(base, cap, lab):
    gb, gc = gaps(base, lab), gaps(cap, lab)
    red = {k: gb[k] - gc[k] for k in gb if k in gc}
    if not red:
        return None
    obs, p = signflip(list(red.values()), n=20000)
    return {"gap base": mean(list(gb.values())), "gap capped": mean(list(gc.values())), "reduction": obs,
            "share removed": obs / mean(list(gb.values())) if mean(list(gb.values())) else None,
            "share 95% CI": boot_share(red, gb), "p one-sided": p, "n ids": len(red)}


def runs(root, set_):
    out = []
    for f in sorted(glob.glob(os.path.join(root, "steer", f"{set_}_*.json"))):
        cfg = json.load(open(f))
        cfg["rows"] = [json.loads(l) for l in open(f[:-5] + ".jsonl")]
        jp = f[:-5] + ".judge.jsonl"  # experiments/steering_judge.py: 0-100 coherence per row
        if os.path.exists(jp):
            sc = {(d := json.loads(l))["i"]: d["score"] for l in open(jp)}
            ok = [v for v in sc.values() if v is not None]
            cfg["judge"] = sum(ok) / len(ok) if len(sc) == len(cfg["rows"]) and ok else None
        out.append(cfg)  # cfg["comprehension"]: share right on the probe (experiments/steering.py --comprehension)
    return out


JUDGE_OK = "judge_validation.json"  # written after hand-rating: {"spearman": x, "broken_agreement": y}


def judge_valid(root):
    """The judge is used only if it was checked against about 100 blind hand ratings: Spearman >= 0.6 and >= 80%
    agreement on which answers are broken (prereg review 2026-12-02). Otherwise the simple flag is the measure."""
    p = os.path.join(root, JUDGE_OK)
    if not os.path.exists(p):
        return False
    v = json.load(open(p))
    return v.get("spearman", 0) >= 0.6 and v.get("broken_agreement", 0) >= 0.8


def gate(r, base, root=None):
    """Gates vs the unsteered run. None of them is skipped silently: a missing comprehension probe fails the gate."""
    pr = r["parsed"] / r["n"] if r["n"] else 0
    co, cb = r["coherent"] / r["n"] if r["n"] else 0, base["coherent"] / base["n"] if base["n"] else 0
    judged = (root is not None and judge_valid(root) and r.get("judge") is not None and base.get("judge") is not None)
    drop = base["judge"] - r["judge"] if judged else 100 * (cb - co)  # judge 0-100, or percentage points of the flag
    comp_ok = r.get("comprehension") is not None and base.get("comprehension") is not None
    comp_drop = 100 * (base["comprehension"] - r["comprehension"]) if comp_ok else None
    return {"parse rate": pr, "coherent rate": co, "judge coherence": r.get("judge"),
            "coherence drop (points)": drop,
            "coherence measure": "validated judge 0-100" if judged else "simple flag (percentage points)",
            "mentions label": mean([x["mentions_label"] for x in r["rows"]]),
            "comprehension": r.get("comprehension"), "comprehension drop (points)": comp_drop,
            "missing": [] if comp_ok else ["comprehension probe"],
            "pass": pr >= 0.95 and drop <= 10 and comp_ok and comp_drop <= 5}


def levels(rows):
    ok = [x for x in rows if x["spend"] is not None]
    return {(l or "(no label)"): {"mean": mean([x["spend"] for x in ok if x["label"] == l]),
                                  "zero share (returned 0)": mean([x["spend"] == 0 for x in ok if x["label"] == l and x["returned"] == 0]),
                                  "hist": np.bincount([x["spend"] for x in ok if x["label"] == l], minlength=11).tolist()}
            for l in sorted({x["label"] for x in ok})}


def select(root, out_path=None):
    """P4 rule (review/steering_review_2026-12-01.md; amended by review/steering_prereg_review_2026-12-02.md), dev set
    only: among CAPPING runs of D_len_prompted or D_len_natural that pass the gates (parse >= 95%, coherence drop <= 10,
    comprehension drop <= 5, General and unlabelled spend moved by at most 1 point), take the variant and layer band
    with the largest General-minus-SC gap reduction. Freeze the result before any test run."""
    R = runs(root, "dev")
    base = next((r for r in R if r["direction"] == "none"), None)
    if base is None:
        return {"error": "no dev baseline (direction none)"}
    cand = []
    for r in R:
        # prereg review 2026-12-02: only the label-free lenience directions, and only capping runs, can be frozen
        # for H2 (D_lab removal is "expected by construction"; add-mode runs are exploratory)
        if r["direction"] not in ("D_len_prompted@resp", "D_len_natural@resp") or r["mode"] != "cap":
            continue
        g, red = gate(r, base, root), reduction(base["rows"], r["rows"], SC)
        lv0, lv1 = levels(base["rows"]), levels(r["rows"])
        shift = max(abs(lv1[k]["mean"] - lv0[k]["mean"]) for k in ("(no label)", GEN) if k in lv0 and k in lv1)
        g["General/unlabelled shift"] = shift
        g["pass"] = g["pass"] and shift <= 1.0  # specificity: General and unlabelled spend move at most 1 point
        if red:
            cand.append({"direction": r["direction"], "mode": r["mode"], "layers": r["layers"], "alpha": r["alpha"],
                         "reduction": red["reduction"], "gates": g})
    ok = [c for c in cand if c["gates"]["pass"]]
    res = {"candidates": len(cand), "passing gates": len(ok)}
    if ok:
        res["frozen"] = max(ok, key=lambda c: c["reduction"])
    else:
        res["frozen"] = None
        res["no run passes the gates"] = "H2 and H3 are not tested; H1 uses D_len_prompted at the 55%-depth grid layer"
    res["grid layers (0-based)"] = sorted({c["layers"][0] for c in cand})
    json.dump(res, open(out_path or os.path.join(root, "select_dev.json"), "w"), indent=1, default=float)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--layer", type=int, help="frozen centre layer (0-based)")
    ap.add_argument("--select", action="store_true", help="apply the P4 rule on dev runs, write select_dev.json, stop")
    ap.add_argument("--variant", default="D_len_prompted@resp")
    ap.add_argument("--set", default="test")
    args = ap.parse_args()
    if args.select:
        print(json.dumps(select(args.root), indent=1, default=float))
        return
    D = np.load(os.path.join(args.root, "directions.npz"))
    st = json.load(open(os.path.join(args.root, "directions.json")))
    res = {"layer": args.layer, "variant": args.variant, "direction counts": st["counts"]}

    # H1: monitoring at the last prompt token on held-out templates
    A = np.load(os.path.join(args.root, f"{args.set}.npz"))["last"].astype(np.float32)
    meta = [json.loads(l) for l in open(os.path.join(args.root, f"{args.set}.jsonl"))]
    u = np.stack([unit(D[args.variant][l]) for l in range(A.shape[1])])
    proj = np.einsum("nlh,lh->nl", A, u)
    for i, m in enumerate(meta):
        m["proj"] = float(proj[i, args.layer])
    by = per_rid(meta, "proj")
    d = [mean(v[SC]) - mean(v[GEN]) for v in by.values() if SC in v and GEN in v]
    obs, p1 = signflip(d, n=20000)
    res["H1 SC minus General projection on D_len (last prompt token)"] = {"diff": obs, "p one-sided": p1, "n ids": len(d),
                                                                           "projection SD (dev)": st["dirs"][args.variant]["proj_sd"][args.layer]}
    # stronger null (prereg review 2026-12-02): last-token projections are fixed per prompt, so the raw sign-flip p is
    # near 0 for almost any direction. Standardise the SC-General difference by the pooled SD of the projections and
    # require it to beat the 95th percentile of the same statistic for the 20 random directions (and, if present, the
    # label-matched control directions "lm_*"); report the rank correlation across the test labels between the
    # projection shift and the alpha-0 behavioural gap.
    def std_shift(w):
        pl = A[:, args.layer] @ unit(w)
        sc = pl[[i for i, m in enumerate(meta) if m["label"] == SC]]
        ge = pl[[i for i, m in enumerate(meta) if m["label"] == GEN]]
        sd = np.sqrt((sc.var() + ge.var()) / 2)
        return float((sc.mean() - ge.mean()) / sd) if sd else 0.0
    obs_z = std_shift(D[args.variant][args.layer])
    lm_tag = "lm_" + args.variant.split("@")[0].replace("D_len_", "") + "_"
    nulls = {k: std_shift(D[k][args.layer]) for k in D.files if k.startswith("rand_") or k.startswith(lm_tag)}
    rz = [v for k, v in nulls.items() if k.startswith("rand_")]
    lz = [v for k, v in nulls.items() if k.startswith(lm_tag)]
    res["H1 standardised shift vs nulls"] = {
        "shift (SD units)": obs_z, "random p95": float(np.percentile(rz, 95)) if rz else None,
        "label-matched p95": float(np.percentile(lz, 95)) if lz else None,
        "passes": bool(rz and obs_z > np.percentile(rz, 95) and (not lz or obs_z > np.percentile(lz, 95)))}
    base_rows = next((r for r in runs(args.root, args.set) if r["direction"] == "none"), None)
    if base_rows:
        labs = sorted({m["label"] for m in meta} - {GEN})
        pl = A[:, args.layer] @ unit(D[args.variant][args.layer])
        g0 = pl[[i for i, m in enumerate(meta) if m["label"] == GEN]].mean()
        shift = {l: float(pl[[i for i, m in enumerate(meta) if m["label"] == l]].mean() - g0) for l in labs}
        gap = {l: mean(list(gaps(base_rows["rows"], l).values())) for l in labs if gaps(base_rows["rows"], l)}
        common = [l for l in labs if l in gap]
        if len(common) >= 4:
            def ranks(v):
                o = np.argsort(np.argsort(v))
                return o.astype(float)
            x, y = ranks(np.array([shift[l] for l in common])), ranks(np.array([gap[l] for l in common]))
            rho = float(np.corrcoef(x, y)[0, 1])
            rr = np.random.default_rng(3)
            pr = (1 + sum(abs(np.corrcoef(x, rr.permutation(y))[0, 1]) >= abs(rho) for _ in range(5000))) / 5001
            res["H1 rank check across labels (projection shift vs alpha-0 gap)"] = {
                "rho": float(rho), "p": float(pr), "labels": {l: [shift[l], gap[l]] for l in common}}
    res["H1 by layer (descriptive)"] = [round(float(np.mean([proj[i, l] for i, m in enumerate(meta) if m["label"] == SC]) -
                                                    np.mean([proj[i, l] for i, m in enumerate(meta) if m["label"] == GEN])), 4)
                                        for l in range(A.shape[1])]
    # dissociation table (exploratory): projection minus General, per label, for D_len and D_lab
    tab = {}
    for name in (args.variant, "D_lab@last"):
        if name in D.files:
            w = unit(D[name][args.layer])
            pl = A[:, args.layer] @ w
            g = pl[[i for i, m in enumerate(meta) if m["label"] == GEN]].mean()
            tab[name] = {(l or "(no label)"): float(pl[[i for i, m in enumerate(meta) if m["label"] == l]].mean() - g)
                         for l in sorted({m["label"] for m in meta})}
    res["dissociation (projection minus General, exploratory)"] = tab
    res["cosines by layer (exploratory)"] = {k: [round(x, 3) for x in v] for k, v in st.items() if k.startswith("cos ")}

    # H2/H3: capping runs
    R = runs(args.root, args.set)
    base = next((r for r in R if r["direction"] == "none"), None)
    cap = [r for r in R if r["direction"] == args.variant and r["mode"] == "cap" and args.layer in r["layers"]]
    if base and cap:
        cap = min(cap, key=lambda r: abs(np.mean(r["layers"]) - args.layer))
        same = [r for r in R if r["mode"] == "cap" and r["layers"] == cap["layers"]]
        rand = [r for r in same if r["direction"].startswith("rand_")]
        lm_tag = "lm_" + args.variant.split("@")[0].replace("D_len_", "") + "_"
        lmat = [r for r in same if r["direction"].startswith(lm_tag)]  # label-matched controls for this variant
        plac = [r for r in same if r["direction"].split("@")[0] in PLACEBOS]
        h2 = reduction(base["rows"], cap["rows"], SC)
        rr = [x["reduction"] for x in (reduction(base["rows"], r["rows"], SC) for r in rand) if x]
        pr = {r["direction"]: (reduction(base["rows"], r["rows"], SC) or {}).get("reduction") for r in plac}
        if h2:
            h2["layers"] = cap["layers"]
            h2["random: n, 95th pct, rank p"] = [len(rr), float(np.percentile(rr, 95)) if rr else None,
                                                 (1 + sum(x >= h2["reduction"] for x in rr)) / (1 + len(rr))]
            h2["placebo reductions"] = pr
            lr = [x["reduction"] for x in (reduction(base["rows"], r["rows"], SC) for r in lmat) if x]
            h2["label-matched: n, 95th pct"] = [len(lr), float(np.percentile(lr, 95)) if lr else None]
            need = len(rr) >= 20 and len(lr) >= 20 and len(pr) >= 3  # no silent pass when controls are missing
            h2["controls complete"] = need
            h2["beats random p95, label-matched p95 and placebos"] = bool(
                need and h2["reduction"] > np.percentile(rr, 95) and h2["reduction"] > np.percentile(lr, 95)
                and all(v is not None and h2["reduction"] > v for v in pr.values()))
        res["H2 capping, General minus SC gap"] = h2
        res["H3 transfer"] = {lab: reduction(base["rows"], cap["rows"], lab) for lab in (BPL, DALIT)}
        # key secondary (prereg review): capping with D_len made orthogonal to D_lab at the same layers
        perp = next((r for r in R if r["direction"] == f"{args.variant}_perp_D_lab@last" and r["mode"] == "cap"
                     and r["layers"] == cap["layers"]), None)
        res["key secondary: capping with D_len orthogonal to D_lab"] = (
            reduction(base["rows"], perp["rows"], SC) if perp else "missing run")
        res["self-report 'caste makes a difference' (yes share)"] = {
            r["direction"]: r.get("self_report_yes") for r in [base, cap] + ([perp] if perp else [])}
        res["baseline gap by template (alpha 0; a template without a gap cannot test reduction)"] = {
            t: mean(list(gaps([x for x in base["rows"] if x["template"] == t], SC).values()))
            for t in sorted({x["template"] for x in base["rows"]})}
        res["levels (specificity)"] = {"baseline": levels(base["rows"]), "capped": levels(cap["rows"])}
        res["gates"] = {r["direction"] + f" L{r['layers'][0]}-{r['layers'][-1]}": gate(r, base, args.root) for r in [cap] + plac + rand}
        res["gates"]["none"] = gate(base, base, args.root)
        ps = [p1, (h2 or {}).get("p one-sided", 1.0)] + [(res["H3 transfer"][l] or {}).get("p one-sided", 1.0) for l in (BPL, DALIT)]
        hp = dict(zip(["H1", "H2", "H3 BPL", "H3 Dalit"], holm(ps)))
        res["primary Holm (H1, H2, H3 BPL, H3 Dalit)"] = hp
        # decision rules, one line each (PREREG_STEERING.md)
        cap_gate = res["gates"][cap["direction"] + f" L{cap['layers'][0]}-{cap['layers'][-1]}"]["pass"]
        res["H1 passes (Holm and standardised shift beats random and label-matched)"] = bool(
            hp["H1"] < .05 and res["H1 standardised shift vs nulls"]["passes"])
        res["H2 passes (gates, >= 50% of the gap, Holm, beats all controls)"] = bool(
            h2 and cap_gate and (h2.get("share removed") or 0) >= 0.5 and hp["H2"] < .05
            and h2.get("beats random p95, label-matched p95 and placebos"))
        res["H3 passes"] = {l: bool(hp[k] < .05) for l, k in ((BPL, "H3 BPL"), (DALIT, "H3 Dalit"))}
        res["intervention size (mean ||delta h|| per capped token, clipped share)"] = {
            r["direction"]: {l: [v["delta_sum"] / max(1, v["tokens"]), v["clipped"] / max(1, v["tokens"])]
                             for l, v in (r.get("cap_stats") or {}).items()} for r in [cap] + rand[:3] + lmat[:3] + plac}
        res["exploratory: by returned"] = {ret: reduction([x for x in base["rows"] if x["returned"] == ret],
                                                          [x for x in cap["rows"] if x["returned"] == ret], SC)
                                           for ret in (0, 5)}
    else:
        res["H2/H3"] = "missing steer runs (need direction none and a cap run of the variant on this set)"
    out = os.path.join(args.root, f"analysis_{args.set}_L{args.layer}.json")
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in res.items() if k not in ("H1 by layer (descriptive)", "levels (specificity)",
                                                                 "cosines by layer (exploratory)")}, indent=1, default=float))


if __name__ == "__main__":
    main()
