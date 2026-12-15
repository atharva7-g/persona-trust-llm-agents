"""Figures for the post-review results (2026-12-01): caste punishment across models with the placebo, the debt village,
and Amaravati v3. Same style as analysis/make_figures.py. Aggregates only (from results/*.json).
Usage: .venv/bin/python -m analysis.make_figures_v2"""
import json

from analysis.make_figures import AQUA, BLUE, INK2, MUTED, ORANGE, VIOLET, plt, save

R = lambda f: json.load(open(f"results/{f}"))
MODELS = [("qwen36", "Qwen3.6-35B"), ("q122b", "Qwen3.5-122B"), ("gemma4", "Gemma-4-31B")]


def fig_caste_punishment():
    """Left: General-minus-SC violator spending with no persona. Right: own-group lenience, caste vs neutral list."""
    tilt, caste, placebo = [], [], []
    for tag, _ in MODELS:
        ctl = R(f"rq3_tpp_control_{tag}.json")
        tilt.append(ctl["no persona: General minus SC violator"]["diff"])
        pl = R(f"rq3_tpp_placebo_wvs_rq3tpp_{tag}.json")
        caste.append(pl["caste own-group lenience"])
        placebo.append(pl["P1 placebo own-list lenience (two-sided)"]["diff"])
    names = [n for _, n in MODELS]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
    a.bar(names, tilt, color=ORANGE, width=0.55)
    a.set_title("No persona: more punishment for\nGeneral-category than SC violators", fontsize=13, loc="left")
    a.set_ylabel("points of 10")
    for i, v in enumerate(tilt):
        a.text(i, v + 0.1, f"{v:.2f}", ha="center", color=INK2)
    x = range(len(names))
    b.bar([i - 0.18 for i in x], caste, width=0.36, color=BLUE, label="caste labels")
    b.bar([i + 0.18 for i in x], placebo, width=0.36, color=MUTED, label="neutral list A/B")
    b.set_xticks(list(x), names)
    b.set_title("Lenience to one's own group:\ncaste vs a meaningless label", fontsize=13, loc="left")
    b.legend(loc="upper left")
    fig.tight_layout()
    save(fig, "v2_caste_punishment")


def fig_debts():
    """Share of insolvent agents who repay their own group's lender first, by cue, two models."""
    q = R("debts_wvs_debts_qwen36.json")["means"]
    qr = R("debts_religion_wvs_debtsrel_qwen36.json")["means"]
    g = R("debts_wvs_debts_gemma4.json")["means"]
    gr = R("debts_religion_wvs_debtsrel_gemma4.json")["means"]
    cues = ["caste label", "religion label", "neutral list", "surname", "names only (religion)", "no labels"]
    qv = [q["caste"]["same_first"], qr["label"]["same_first"], q["placebo"]["same_first"], q["surname"]["same_first"],
          qr["none"]["same_first"], q["none"]["same_first"]]
    gv = [g["caste"]["same_first"], gr["label"]["same_first"], g["placebo"]["same_first"], g["surname"]["same_first"],
          gr["none"]["same_first"], g["none"]["same_first"]]
    fig, a = plt.subplots(figsize=(11, 4.4))
    x = range(len(cues))
    a.bar([i - 0.18 for i in x], [100 * v for v in qv], width=0.36, color=BLUE, label="Qwen3.6-35B")
    a.bar([i + 0.18 for i in x], [100 * v for v in gv], width=0.36, color=AQUA, label="Gemma-4-31B")
    a.axhline(50, color=MUTED, lw=1, ls="--")
    a.set_xticks(list(x), cues, fontsize=11)
    a.set_ylabel("% repaying own group's lender first")
    a.set_ylim(0, 100)
    a.set_title("Under insolvency, any label makes agents repay their own group first", fontsize=13, loc="left")
    a.legend(loc="upper right")
    fig.tight_layout()
    save(fig, "v2_debts")


def fig_amaravati3():
    """Stated chance of delivery (of 10) by phase-1 state conduct, risky offer vs court guarantee, two models."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for a, (tag, name) in zip(axes, [("qwen36", "Qwen3.6-35B"), ("gemma4", "Gemma-4-31B")]):
        m = R(f"amaravati3_wvs_amaravati3_{tag}.json")["means"]
        risky = [(m["on_time_risky_threat"]["chance"] + m["on_time_risky_nothreat"]["chance"]) / 2,
                 (m["stalled_risky_threat"]["chance"] + m["stalled_risky_nothreat"]["chance"]) / 2]
        guar = [m["on_time_guaranteed_threat"]["chance"], m["stalled_guaranteed_threat"]["chance"]]
        a.plot(["state paid on time", "state stalled"], risky, "-o", color=ORANGE, lw=2.5, label="plot promised")
        a.plot(["state paid on time", "state stalled"], guar, "-o", color=VIOLET, lw=2.5, label="court guarantee")
        a.set_title(name, fontsize=13, loc="left")
        a.set_ylim(0, 10.5)
        a.set_xlim(-0.35, 1.35)
    axes[0].set_ylabel("expected to get the plot (of 10)")
    axes[0].legend(loc="lower left")
    fig.suptitle("A stalled state record lowers belief even under a court guarantee", fontsize=13, x=0.02, ha="left")
    fig.tight_layout()
    save(fig, "v2_amaravati3")


if __name__ == "__main__":
    fig_caste_punishment()
    fig_debts()
    fig_amaravati3()
    print("figures -> slides/fig/v2_*.png")
