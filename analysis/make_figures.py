"""Figures for the slide deck (static PNG, light surface). Run with .venv/bin/python.

Palette: validated default categorical slots 1-3 (blue, orange, aqua) on light surface;
aqua is below 3:1 contrast, so every aqua mark carries a direct label.
Usage: .venv/bin/python -m analysis.make_figures
"""
import json
import os
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

for _f in ("Regular", "Medium", "SemiBold", "Bold"):
    _p = f"/usr/share/fonts/opentype/inter/Inter-{_f}.otf"
    if os.path.exists(_p):
        font_manager.fontManager.addfont(_p)

from analysis import exp0_analyze, exp1b_analyze  # noqa: E402

OUT = "slides/fig"
BLUE, ORANGE, AQUA, VIOLET = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"
INK, INK2, MUTED, GRID, SURF = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e1", "#fcfcfb"
MODELS = [("openai_gpt-oss-20b", "gpt-oss-20b"), ("qwen2.5_7b", "Qwen2.5-7B")]

plt.rcParams.update({
    "font.family": "Inter", "font.size": 13, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "figure.facecolor": SURF,
    "axes.facecolor": SURF, "savefig.facecolor": SURF, "legend.frameon": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
})


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(f"{OUT}/{name}.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def fig_exp0():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, (fname, label) in zip(axes, MODELS):
        _, data, _ = exp0_analyze.load(f"results/exp0/{fname}.jsonl")
        x = [0, 1, 2]
        for fr, color, name, dx in (("implicit", BLUE, "Trust implied by life events", -0.08),
                                    ("explicit", ORANGE, "Trust stated outright", 0.08)):
            ys = [exp0_analyze.cell_mean(data[("trust_game", fr, lv)]) for lv in ("high", "moderate", "low")]
            ax.plot([i + dx for i in x], ys, "-o", color=color, lw=2, ms=9, mec=SURF, mew=2, label=name)
            for i, y in zip(x, ys):
                ax.annotate(f"{y:.1f}", (i + dx, y), textcoords="offset points", ha="center",
                            xytext=(-14 if dx < 0 else 14, 9), fontsize=11, color=INK2)
        none = exp0_analyze.cell_mean(data[("trust_game", "none", None)])
        ax.axhline(none, color=MUTED, lw=1.5, ls="--", label=f"No persona ({none:.1f})")
        ax.legend(loc="upper right", fontsize=10.5)
        ax.set_xticks(x, ["High trust", "Moderate (v1)", "Low trust"])
        ax.set_xlim(-0.4, 2.4)
        ax.set_ylim(-0.3, 10.3)
        ax.set_title(label, loc="left", fontsize=14, fontweight="semibold")
    axes[0].set_ylabel("Points sent to a stranger (of 10)")
    save(fig, "exp0")


def fig_bridge():
    fig, ax = plt.subplots(figsize=(9.6, 3.9))
    labels = ["Story,\namount", "Story,\nyes/no", "Story,\nprobability", "Payoff list,\nnamed actions",
              "Payoff list,\nA0/A1", "+ 'maximize\npoints'", "+ schema &\nCoT (bench)"]
    for (fname, label), color, dx in zip(MODELS, (BLUE, ORANGE), (-0.07, 0.07)):
        out, _, _ = exp1b_analyze.gaps(f"results/exp1b/{fname}.jsonl")
        xs = [o["level"] + dx for o in out]
        ax.vlines(xs, [o["lo"] for o in out], [o["hi"] for o in out], color=color, lw=2, alpha=0.45)
        ax.plot(xs, [o["gap"] for o in out], "-o", color=color, lw=2, ms=9, mec=SURF, mew=2, label=label)
    ax.axhline(0, color=INK2, lw=1)
    ax.axvspan(3.5, 6.5, color=GRID, alpha=0.5, lw=0)
    ax.text(3.6, 0.82, "Benchmark-style framing", fontsize=11, color=INK2)
    ax.set_xticks(range(7), labels, fontsize=10)
    ax.set_ylabel("High − low trust gap\nin P(invest)")
    ax.set_ylim(-0.4, 0.95)
    ax.legend(loc="lower left", fontsize=11)
    save(fig, "bridge")


def fig_robust():
    settings = [("qwen2.5_7b", "Qwen2.5-7B"), ("openai_gpt-oss-20b", "gpt-oss-20b, low effort"),
                ("openai_gpt-oss-20b_effort-medium", "gpt-oss-20b, medium effort"),
                ("openai_gpt-oss-20b_effort-high", "gpt-oss-20b, high effort")]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    for i, (fname, label) in enumerate(settings):
        out = {o["level"]: o for o in exp1b_analyze.gaps(f"results/exp1b/{fname}.jsonl")[0]}
        y = len(settings) - 1 - i
        for L, color, name, dy in ((0, BLUE, "Story game", 0.13), (6, ORANGE, "Benchmark prompt", -0.13)):
            o = out[L]
            ax.hlines(y + dy, o["lo"], o["hi"], color=color, lw=2, alpha=0.45)
            ax.plot(o["gap"], y + dy, "o", color=color, ms=10, mec=SURF, mew=2, label=name if i == 0 else None)
            ax.annotate(f"{o['gap']:+.2f}", (o["gap"], y + dy), textcoords="offset points", xytext=(0, 8),
                        ha="center", fontsize=10.5, color=INK2)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_yticks(range(len(settings)), [l for _, l in settings][::-1])
    ax.set_xlabel("High − low trust gap in P(invest), 95% CI")
    ax.set_ylim(-0.6, len(settings) - 0.3)
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=11)
    save(fig, "robust")


def fig_exp1():
    from analysis.exp1_analyze import run_metrics
    rows = [json.loads(l) for l in open("results/exp1/openai_gpt-oss-20b.jsonl")]
    runs = {}
    for r in rows:
        runs.setdefault((r["mech"], r["pop"], r["objective"], r["seed"]), []).append(r)
    cell = {}
    for (m, p, o, s), rs in runs.items():
        cell.setdefault((m, p, o), []).append(run_metrics(rs)["welfare_prob"])
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    groups = [("none", "No reputation"), ("rep", "Reputation")]
    w = 0.34
    for gi, (m, gname) in enumerate(groups):
        for k, (p, color, name) in enumerate((("nopersona", ORANGE, "No persona"), ("persona", BLUE, "Persona"))):
            v = st.mean(cell[(m, p, "points")])
            x = gi + (k - 0.5) * w
            ax.bar(x, v, w - 0.04, color=color, label=name if gi == 0 else None)
            ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=12, color=INK)
    v = st.mean(cell[("rep", "persona", "persona")])
    ax.bar(2, v, w - 0.04, color=AQUA)
    ax.text(2, v + 0.02, f"{v:.2f}", ha="center", fontsize=12, color=INK)
    ax.set_xticks([0, 1, 2], ["No reputation", "Reputation", "Reputation, persona,\nno 'maximize points'"])
    ax.set_ylabel("Cooperation (0 = none, 1 = full)")
    ax.set_ylim(0, 1)
    ax.legend(loc="upper left", fontsize=11)
    save(fig, "exp1")


def fig_exp2(src="results/exp2", out="exp2"):
    from analysis.exp2_analyze import load, boot, sel
    _, M = load(f"{src}/qwen2.5_7b.jsonl")
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    levels = [("high", "High"), ("moderate", "Moderate"), ("low", "Low"), (None, "No persona")]
    w = 0.36
    for k, (cond, color, name) in enumerate((("noprotect", BLUE, "No protection"), ("protect", ORANGE, "Cheaters fined"))):
        for i, (lv, _) in enumerate(levels):
            m, lo, hi = boot(sel(M, "stay_rate", cond=cond, trust=lv))
            x = i + (k - 0.5) * w
            ax.bar(x, m, w - 0.04, color=color, label=name if i == 0 else None)
            ax.vlines(x, lo, hi, color=INK2, lw=1.5)
            ax.text(x, hi + 0.02, f"{m:.2f}", ha="center", fontsize=11)
    ax.set_xticks(range(4), [n for _, n in levels])
    ax.set_ylabel("Share of rounds staying\nwith known partner")
    ax.set_ylim(0, 1.1)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=11, ncol=2)
    save(fig, out)


def fig_exp3(src="results/exp3", out="exp3"):
    from analysis.exp3_analyze import summary, RULES, POPS
    s = summary(f"{src}/qwen2.5_7b.jsonl")
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    rule_names = {"none": "No rules", "monitor": "Monitoring", "sanction": "+ Sanctions"}
    pop_style = {"high": (BLUE, "All high"), "moderate": (AQUA, "All moderate"),
                 "low": (ORANGE, "All low"), "mixed": (VIOLET, "Mixed")}
    for pi, pop in enumerate(POPS):
        color, name = pop_style[pop]
        ys = [s["cells"].get((r, pop), {}).get("survival") for r in RULES]
        xs = [i + (pi - 1.5) * 0.06 for i in range(3)]
        ax.plot(xs, ys, "-o", color=color, lw=2, ms=9, mec=SURF, mew=2, label=name)
    ax.set_xticks(range(3), [rule_names[r] for r in RULES])
    ax.set_ylabel("Share of runs where\nthe lake survives 12 months")
    ax.set_ylim(-0.05, 1.08)
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.04), fontsize=10.5)
    save(fig, out)


def fig_exp0_v3():
    import random
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    levels = [("high", "High"), ("moderate", "Moderate"), ("low", "Low")]
    w = 0.36
    for k, (src, color, lab) in enumerate((("results/exp0", MUTED, "First stories"),
                                           ("results/exp0_v3", BLUE, "New stories"))):
        _, data, _ = exp0_analyze.load(f"{src}/qwen2.5_7b.jsonl")
        for i, (lv, _) in enumerate(levels):
            cell = data[("trust_game", "implicit", lv)]
            m = exp0_analyze.cell_mean(cell)
            rng = random.Random(0)
            bs = sorted(exp0_analyze.boot_mean(cell, rng) for _ in range(2000))
            lo, hi = bs[50], bs[1949]
            x = i + (k - 0.5) * w
            ax.bar(x, m, w - 0.04, color=color, label=lab if i == 0 else None)
            ax.vlines(x, lo, hi, color=INK2, lw=1.5)
            ax.text(x, hi + 0.15, f"{m:.1f}", ha="center", fontsize=12)
    ax.set_xticks(range(3), [n for _, n in levels])
    ax.set_ylabel("Points sent to a stranger (0-10)")
    ax.set_ylim(0, 10)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=11, ncol=2)
    save(fig, "exp0_v3")


def fig_exp0_v4():
    """Nemotron Ultra, 6 stories per level: bar = level mean, dots = the 6 story means."""
    import random
    from collections import defaultdict
    rows = [json.loads(l) for l in open("results/exp0_v4/nvidia_nemotron-3-ultra-550b-a55b.jsonl")]
    by = defaultdict(list)
    for r in rows:
        if r["task"] == "trust_game" and r["framing"] == "implicit" and r["value"] is not None:
            by[(r["trust"], r["pid"].rsplit("-s", 1)[1])].append(r["value"])
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    rng = random.Random(0)
    for i, (lv, name) in enumerate((("high", "High"), ("moderate", "Moderate"), ("low", "Low"))):
        sm = [st.mean(v) for (l, _), v in sorted(by.items()) if l == lv]
        m = st.mean(sm)
        bs = sorted(st.mean(rng.choices(sm, k=len(sm))) for _ in range(2000))
        ax.bar(i, m, 0.6, color=BLUE, alpha=0.35)
        ax.vlines(i, bs[50], bs[1949], color=INK2, lw=1.5)
        ax.scatter([i + (k - 2.5) * 0.07 for k in range(len(sm))], sm, color=BLUE, s=22, zorder=3)
        ax.text(i + 0.33, m, f"{m:.1f}", va="center", fontsize=12)
    ax.set_xticks(range(3), ["High", "Moderate", "Low"])
    ax.set_ylabel("Points sent to a stranger (0-10)")
    ax.set_ylim(0, 10)
    save(fig, "exp0_v4")


def fig_r1v2():
    """RQ-R1 pilot v2: mean trust in the official (persona agents, 1-5) on each survey day, per arm."""
    from collections import defaultdict
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    for arm, name, c in (("impartial", "Impartial", BLUE), ("random", "Random", AQUA), ("partial", "Partial", ORANGE)):
        by = defaultdict(list)
        for l in open(f"results/world/pilot_r1v2_ultra/{arm}/decisions.jsonl"):
            r = json.loads(l)
            if r["kind"] == "survey" and isinstance(r["value"], dict) and r["value"].get("official") is not None:
                by[r["day"]].append(r["value"]["official"])
        days = sorted(by)
        ys = [st.mean(by[d]) for d in days]
        ax.plot(days, ys, color=c, lw=2.2, marker="o", ms=5)
        ax.text(days[-1] + 0.3, ys[-1] + (0.15 if arm == "random" else -0.15 if arm == "partial" else 0),
                name, color=c, va="center", fontsize=12)
    ax.set_xticks([2, 4, 6, 8, 10])
    ax.set_xlim(1.5, 12.2)
    ax.set_xlabel("Day")
    ax.set_ylabel("Trust in the official (1-5)")
    ax.set_ylim(0.8, 5.2)
    save(fig, "r1v2")


def fig_r1full():
    """RQ1 full study: trust in the official on day 10 (persona agents, 1-5), one dot per village, bar = mean."""
    from analysis.r1_full import village
    root = "results/world/r1_full_ultra"
    arms = [("impartial", "Impartial", BLUE), ("random", "Random", AQUA), ("partial", "Partial", ORANGE),
            ("lax", "Lax", VIOLET)]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    for i, (arm, name, c) in enumerate(arms):
        vs = [village(os.path.join(root, arm, s))["official"] for s in sorted(os.listdir(os.path.join(root, arm)))]
        ax.scatter([i + (k - 2) * 0.07 for k in range(len(vs))], vs, color=c, s=36, zorder=3)
        ax.hlines(st.mean(vs), i - 0.28, i + 0.28, color=c, lw=2.6)
    ax.set_xticks(range(len(arms)), [a[1] for a in arms])
    ax.set_ylabel("Trust in the official, day 10 (1-5)")
    ax.set_ylim(0.7, 5.2)
    save(fig, "r1full")


def fig_rq2s1():
    """RQ2 stage 1 (aggregates only): percent trusting per item, respondents vs agents vs no persona."""
    res = json.load(open("results/rq2_stage1_anthropic_claude-haiku-4-5-20251001.json"))
    items = [("Q57", "Most people"), ("Q58", "Family"), ("Q59", "Neighbourhood"), ("Q60", "People known"),
             ("Q61", "Met first time"), ("Q62", "Other religion"), ("Q63", "Other nationality"),
             ("Q69", "Police"), ("Q70", "Courts"), ("Q71", "Government"), ("Q72", "Parties"),
             ("Q73", "Parliament")]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    ys = list(range(len(items)))[::-1]
    for y, (q, _) in zip(ys, items):
        sh = res[q]["share"]
        ax.plot([sh["respondents"], sh["full"]], [y, y], color="#b9b8b4", lw=1.2, zorder=1)
        ax.scatter(sh["none"], y, marker="x", color="#8a8984", s=22, zorder=2)
        ax.scatter(sh["respondents"], y, color=ORANGE, s=34, zorder=3)
        ax.scatter(sh["full"], y, color=BLUE, s=34, zorder=3)
    ax.set_yticks(ys, [n for _, n in items], fontsize=9)
    ax.set_xlim(-3, 103)
    ax.set_xlabel("Percent who trust")
    ax.scatter([], [], color=ORANGE, s=34, label="Respondents")
    ax.scatter([], [], color=BLUE, s=34, label="Agents")
    ax.scatter([], [], marker="x", color="#8a8984", s=22, label="No persona")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=9)
    save(fig, "rq2s1")


def fig_rq2s2():
    """RQ2 stage 2 pilot (village means only): trust in the official on day 10, and the change in the agents'
    own confidence in institutions (mean Q69-Q71, day 10 minus day 0; up = less confidence)."""
    from analysis.r1_full import village
    root = "results/world/wvs_pilot_haiku"
    res = json.load(open("results/rq2_stage2_wvs_pilot_haiku.json"))
    arms = [("impartial", "Impartial", BLUE), ("partial", "Partial", ORANGE), ("lax", "Lax", VIOLET)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(5.4, 4.0))
    for i, (arm, name, c) in enumerate(arms):
        off = [village(os.path.join(root, arm, s))["official"] for s in sorted(os.listdir(os.path.join(root, arm)))]
        ch = res["change"][arm]["institutions"]
        for ax, vs in ((a1, off), (a2, ch)):
            ax.scatter([i + (k - 2) * 0.08 for k in range(len(vs))], vs, color=c, s=30, zorder=3)
            ax.hlines(st.mean(vs), i - 0.3, i + 0.3, color=c, lw=2.6)
    for ax in (a1, a2):
        ax.set_xticks(range(3), [a[1] for a in arms], fontsize=9)
        ax.set_xlim(-0.6, 2.6)
    a1.set_ylim(0.7, 5.2)
    a1.set_title("Trust in the official\n(day 10, 1-5)", fontsize=10)
    a2.axhline(0, color="#b9b8b4", lw=1)
    a2.set_title("Loss of confidence in\ninstitutions (day 0 to 10)", fontsize=10)
    fig.tight_layout()
    save(fig, "rq2s2")


def fig_rq2s1_models():
    """RQ2 stage 1 on both models (aggregates only): percent trusting per item, respondents vs Haiku vs Qwen agents."""
    rs = {"Haiku 4.5": json.load(open("results/rq2_stage1_anthropic_claude-haiku-4-5-20251001.json")),
          "Qwen2.5-32B": json.load(open("results/rq2_stage1_vllm_qwen2.5-32b.json"))}
    items = [("Q57", "Most people"), ("Q58", "Family"), ("Q59", "Neighbourhood"), ("Q60", "People known"),
             ("Q61", "Met first time"), ("Q62", "Other religion"), ("Q63", "Other nationality"),
             ("Q69", "Police"), ("Q70", "Courts"), ("Q71", "Government"), ("Q72", "Parties"),
             ("Q73", "Parliament")]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    ys = list(range(len(items)))[::-1]
    h, q = rs["Haiku 4.5"], rs["Qwen2.5-32B"]
    for y, (k, _) in zip(ys, items):
        vals = [h[k]["share"]["respondents"], h[k]["share"]["full"], q[k]["share"]["full"]]
        ax.plot([min(vals), max(vals)], [y, y], color="#b9b8b4", lw=1.2, zorder=1)
        ax.scatter(h[k]["share"]["full"], y, color=BLUE, s=30, zorder=3)
        ax.scatter(q[k]["share"]["full"], y, color=VIOLET, marker="D", s=24, zorder=3)
        ax.scatter(h[k]["share"]["respondents"], y, color=ORANGE, s=34, zorder=4)
    ax.set_yticks(ys, [n for _, n in items], fontsize=9)
    ax.set_xlim(-3, 103)
    ax.set_xlabel("Percent who trust")
    ax.scatter([], [], color=ORANGE, s=34, label="Respondents")
    ax.scatter([], [], color=BLUE, s=30, label="Haiku agents")
    ax.scatter([], [], color=VIOLET, marker="D", s=24, label="Qwen agents")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=9)
    save(fig, "rq2s1_models")


def fig_rq2s2_models():
    """RQ2 stage 2 (village means only): trust in the official on day 10 by arm, Haiku pilot vs Qwen confirmatory."""
    from analysis.r1_full import village
    arms = [("impartial", "Impartial", BLUE), ("partial", "Partial", ORANGE), ("lax", "Lax", VIOLET)]
    fig, axs = plt.subplots(1, 2, figsize=(5.4, 4.0), sharey=True)
    for ax, (root, title) in zip(axs, (("results/world/wvs_pilot_haiku", "Haiku 4.5 (pilot)"),
                                       ("results/world/wvs_qwen", "Qwen2.5-32B (confirmatory)"))):
        for i, (arm, name, c) in enumerate(arms):
            d = os.path.join(root, arm)
            vs = [village(os.path.join(d, s))["official"] for s in sorted(os.listdir(d))]
            ax.scatter([i + (k - 2) * 0.08 for k in range(len(vs))], vs, color=c, s=30, zorder=3)
            ax.hlines(st.mean(vs), i - 0.3, i + 0.3, color=c, lw=2.6)
        ax.set_xticks(range(3), [a[1] for a in arms], fontsize=9)
        ax.set_xlim(-0.6, 2.6)
        ax.set_title(title, fontsize=10)
    axs[0].set_ylim(0.7, 5.2)
    axs[0].set_ylabel("Trust in the official (day 10, 1-5)")
    fig.tight_layout()
    save(fig, "rq2s2_models")


def _official(root, arm):
    from analysis.r1_full import village
    d = os.path.join(root, arm)
    return [village(os.path.join(d, s))["official"] for s in sorted(os.listdir(d))
            if os.path.exists(os.path.join(d, s, "state.json"))]


def fig_rq2_controls():
    """Village means of day-10 trust in the official (Qwen): survey personas vs plain agents vs trusting / careful."""
    groups = [("Survey\npersonas", "results/world/wvs_qwen_all", ("impartial", "partial", "lax")),
              ("No persona", "results/world/wvs_qwen_ctrl", ("plain_impartial", "plain_partial", "plain_lax")),
              ("All\n\"trusting\"", "results/world/wvs_qwen_ctrl", ("trusting_impartial", "trusting_partial", None)),
              ("All\n\"careful\"", "results/world/wvs_qwen_ctrl", ("careful_impartial", "careful_partial", None))]
    cols = [("Impartial", BLUE), ("Partial", ORANGE), ("Lax", VIOLET)]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    for g, (name, root, arms) in enumerate(groups):
        for k, (arm, (lab, c)) in enumerate(zip(arms, cols)):
            if arm is None:
                continue
            vs = _official(root, arm)
            x = g + (k - 1) * 0.25
            ax.scatter([x] * len(vs), vs, color=c, s=10, alpha=0.35, zorder=2)
            ax.hlines(st.mean(vs), x - 0.1, x + 0.1, color=c, lw=2.6, zorder=3)
    ax.set_xticks(range(len(groups)), [g[0] for g in groups], fontsize=9)
    ax.set_ylim(2.3, 5.0)
    ax.set_ylabel("Trust in the official (day 10, 1-5)")
    for lab, c in cols:
        ax.scatter([], [], color=c, s=30, label=lab)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, fontsize=9)
    save(fig, "rq2_controls")


def fig_rq1_repair_lake():
    fig_rq2_repair("results/rq2_repair_wvs_rq1r_qwen.json", "rq1_repair_lake")


def fig_rq2_repair(src="results/rq2_repair_wvs_qwen_repair.json", name="rq2_repair"):
    """Trust in the official per survey day (Qwen), official replaced at the start of day 9."""
    res = json.load(open(src))["trajectory"]
    arms = [("II", "Impartial throughout", BLUE, "-"), ("PP", "Partial throughout", ORANGE, "-"),
            ("PI", "Partial, then impartial", BLUE, "--"), ("IP", "Impartial, then partial", ORANGE, "--")]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    for k, lab, c, ls in arms:
        days = sorted(int(d) for d in res[k])
        ax.plot(days, [res[k][str(d)] for d in days], color=c, ls=ls, marker="o", ms=4, lw=1.8, label=lab)
    ax.axvline(8.9, color="#8a8984", lw=1)
    ax.text(9.1, 4.45, "new official", fontsize=8, color="#52514e")
    lo = min(min(v.values()) for v in res.values())
    ax.set_ylim(min(2.8, lo - 0.2), 4.6)
    ax.set_xticks(range(2, 17, 2))
    ax.set_xlabel("Day")
    ax.set_ylabel("Trust in the official (1-5)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=8.5)
    save(fig, name)


def fig_rq2_shuffle():
    """Exact agreement of agents with their own respondent vs with a random respondent, both models."""
    items = [("Q57", "Most people"), ("Q58", "Family"), ("Q59", "Neighbourhood"), ("Q60", "People known"),
             ("Q61", "Met first time"), ("Q62", "Other religion"), ("Q63", "Other nationality"),
             ("Q69", "Police"), ("Q70", "Courts"), ("Q71", "Government"), ("Q72", "Parties"), ("Q73", "Parliament")]
    rs = [("Haiku", json.load(open("results/rq2_shuffle_anthropic_claude-haiku-4-5-20251001.json")), BLUE, "o"),
          ("Qwen", json.load(open("results/rq2_shuffle_vllm_qwen2.5-32b.json")), VIOLET, "D")]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    ys = list(range(len(items)))[::-1]
    for name, r, c, m in rs:
        d = [100 * (r[q]["own"] - r[q]["all"]["mean"]) for q, _ in items]
        ax.scatter(d, ys, color=c, marker=m, s=26, label=name, zorder=3)
    ax.axvline(0, color="#8a8984", lw=1)
    ax.set_yticks(ys, [n for _, n in items], fontsize=9)
    ax.set_xlim(-4, 4)
    ax.set_xlabel("Agreement with own person minus with a random person (points)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, fontsize=9)
    save(fig, "rq2_shuffle")


def fig_rq2_robust():
    """Impartial minus partial gap in day-10 trust in the official (Qwen) under each setting, 95% bootstrap CI."""
    import random
    sets = [("Standard\n(15 seeds)", "results/world/wvs_qwen_all"), ("No persona", None),
            ("New wording", "results/world/wvs_qwen_wording"), ("Record of\nofficial", "results/world/wvs_qwen_digest")]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    rng = random.Random(5)
    for i, (name, root) in enumerate(sets):
        if root is None:
            a, b = _official("results/world/wvs_qwen_ctrl", "plain_impartial"), _official("results/world/wvs_qwen_ctrl", "plain_partial")
        else:
            a, b = _official(root, "impartial"), _official(root, "partial")
        g = st.mean(a) - st.mean(b)
        bs = sorted(st.mean(rng.choices(a, k=len(a))) - st.mean(rng.choices(b, k=len(b))) for _ in range(4000))
        ax.errorbar(i, g, yerr=[[g - bs[100]], [bs[3899] - g]], fmt="o", color=BLUE, ms=7, capsize=4, lw=1.6)
    ax.axhline(0, color="#8a8984", lw=1)
    ax.set_xticks(range(len(sets)), [s[0] for s in sets], fontsize=9)
    ax.set_xlim(-0.5, len(sets) - 0.5)
    ax.set_ylabel("Trust gap, impartial minus partial")
    save(fig, "rq2_robust")


def _vals(root, cell, fn):
    d = os.path.join(root, cell)
    out = []
    for dp, dn, files in os.walk(d):
        if "state.json" in files:
            v = fn(dp)
            if v is not None:
                out.append(v)
    return out


def _dots(ax, i, vs, c):
    ax.scatter([i + (k - len(vs) / 2) * 0.03 for k in range(len(vs))], vs, color=c, s=12, alpha=0.4, zorder=2)
    ax.hlines(st.mean(vs), i - 0.28, i + 0.28, color=c, lw=2.6, zorder=3)


def fig_rq1_vote():
    """RQ1: trust in the rules and in the official, voted vs imposed sanctions (Qwen, WVS agents)."""
    from analysis.r1_full import village
    root = "results/world/wvs_rq1v_qwen"
    fig, axs = plt.subplots(1, 2, figsize=(5.4, 4.0), sharey=True)
    for ax, k, title in zip(axs, ("rules", "official"), ("Trust in the rules", "Trust in the official")):
        for i, (cell, c) in enumerate((("vote", BLUE), ("imposed", ORANGE))):
            _dots(ax, i, _vals(root, cell, lambda r: village(r)[k]), c)
        ax.set_xticks([0, 1], ["Voted in", "Imposed"], fontsize=9)
        ax.set_xlim(-0.6, 1.6)
        ax.set_title(title, fontsize=10)
    axs[0].set_ylabel("Day-10 survey (1-5)")
    axs[0].set_ylim(3.0, 5.0)
    fig.tight_layout()
    save(fig, "rq1_vote")


def fig_rq2_stated():
    """RQ2: points lent per day, trusting vs careful villages, trust answers stated in the persona or not (Qwen)."""
    from analysis.rq2_values import vrow
    root = "results/world/wvs_rq2t_qwen"
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    cells = [("trusting_hidden", "Trusting", BLUE, 0), ("careful_hidden", "Careful", ORANGE, 1),
             ("trusting_shown", "Trusting", BLUE, 2.6), ("careful_shown", "Careful", ORANGE, 3.6)]
    for cell, lab, c, x in cells:
        _dots(ax, x, _vals(root, cell, lambda r: vrow(r)["sent"]), c)
    ax.set_xticks([c[3] for c in cells], [c[1] for c in cells], fontsize=9)
    ax.text(0.5, 9.95, "Trust not stated", ha="center", fontsize=9, color="#52514e")
    ax.text(3.1, 9.95, "Trust stated", ha="center", fontsize=9, color="#52514e")
    ax.set_ylim(8.0, 10.1)
    ax.set_xlim(-0.6, 4.2)
    ax.set_ylabel("Points lent per day (0-10)")
    save(fig, "rq2_stated")


def fig_rq3_ingroup():
    """RQ3: share of loans to own-group members minus chance, by label type (Qwen, WVS agents)."""
    from analysis.rq3_ingroup import village
    sets = [("Blue / Green", "results/world/wvs_rq3d_qwen", ""), ("Religion", "results/world/wvs_rq3i_qwen", "religion"),
            ("Caste", "results/world/wvs_rq3i_qwen", "caste"), ("Religion,\nno labels", "results/world/wvs_rq3i_nolabel_qwen", "")]
    fig, ax = plt.subplots(figsize=(5.4, 4.0))
    for i, (lab, root, cell) in enumerate(sets):
        _dots(ax, i, [v["own_share"] for v in _vals(root, cell, village)], [BLUE, VIOLET, AQUA, "#8a8984"][i])
    ax.axhline(0, color="#8a8984", lw=1)
    ax.set_xticks(range(len(sets)), [x[0] for x in sets], fontsize=9)
    ax.set_xlim(-0.6, len(sets) - 0.4)
    ax.set_ylabel("Loans to own group minus chance")
    save(fig, "rq3_ingroup")


def fig_rq1_lake_only():
    """RQ1: day-10 trust in the official by official type, lake-only villages vs mixed (lending + lake) villages, Qwen."""
    from analysis.r1_full import village
    fig, axs = plt.subplots(1, 2, figsize=(5.4, 4.0), sharey=True)
    arms = [("impartial", "Impartial", BLUE), ("partial", "Partial", ORANGE), ("lax", "Lax", VIOLET)]
    for ax, (root, title) in zip(axs, (("results/world/wvs_ex1_lake_v2", "Lake only"),
                                       ("results/world/wvs_qwen_all", "Lending and lake"))):
        for i, (arm, lab, c) in enumerate(arms):
            _dots(ax, i, _vals(root, arm, lambda r: village(r)["official"]), c)
        ax.set_xticks(range(3), [a[1] for a in arms], fontsize=9)
        ax.set_xlim(-0.6, 2.6)
        ax.set_title(title, fontsize=10)
    axs[0].set_ylabel("Trust in the official (day 10, 1-5)")
    axs[0].set_ylim(1.5, 5.0)
    fig.tight_layout()
    save(fig, "rq1_lake_only")


def fig_exp2_v3():
    fig_exp2("results/exp2_v3", "exp2_v3")


def fig_exp3_v3():
    fig_exp3("results/exp3_v3", "exp3_v3")


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["exp0", "bridge", "robust", "exp1", "exp2", "exp3", "exp0_v3", "exp2_v3", "exp3_v3"]
    for w in which:
        globals()[f"fig_{w}"]()
        print("wrote", w)
