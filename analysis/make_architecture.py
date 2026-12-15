"""Architecture figure: from WVS-7 India respondents to pre-registered findings. Same style as analysis/make_figures.py.
Usage: .venv/bin/python -m analysis.make_architecture  -> slides/fig/v2_architecture.png"""
import math

from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from analysis.make_figures import AQUA, BLUE, INK, INK2, MUTED, ORANGE, VIOLET, plt, save

PAPER = "#fcfcfb"


def box(ax, x, y, w, h, title, lines, color, fill=None, size=9.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", lw=1.6, ec=color,
                                fc=fill or PAPER, zorder=2))
    ax.text(x + 0.15, y + h - 0.2, title, fontsize=11, weight="bold", color=color, va="top", zorder=3)
    ax.text(x + 0.15, y + h - 0.55, "\n".join(lines), fontsize=size, color=INK2, va="top", linespacing=1.45, zorder=3)


def arrow(ax, a, b, color=MUTED, rad=0.0, lw=1.6):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, lw=lw, color=color,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1))


def col_head(ax, x, text):
    ax.text(x, 8.9, text.upper(), fontsize=9, color=MUTED, weight="bold")


def main():
    fig, ax = plt.subplots(figsize=(16, 8.4))
    ax.set_xlim(0, 20)
    ax.set_ylim(1.0, 9.7)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.text(0, 9.65, "An Indian village of LLM agents: architecture", fontsize=17, weight="bold", color=INK, va="top")

    # 1. people
    col_head(ax, 0, "1 · People")
    box(ax, 0, 6.2, 3.6, 2.5, "WVS-7 India", ["1,692 respondents (1,058 rural)", "age, sex, state, education,", "job, income, values,",
                                              "religion, caste category"], BLUE)
    box(ax, 0, 3.3, 3.6, 2.5, "Persona builder", ["second-person profile", "(\"You are a 45-year-old", "woman living in a village…\")",
                                                  "identity, state: on / off"], BLUE)
    arrow(ax, (1.8, 6.2), (1.8, 5.8), BLUE)
    box(ax, 0, 1.2, 3.6, 1.7, "Indian human evidence", ["Hoff et al. 2011, Chavan 2012,", "Amaravati 2025 Rules, TISS audit"],
        MUTED, size=9)

    # 2. scenario
    col_head(ax, 4.1, "2 · Scenario file")
    box(ax, 4.1, 5.7, 3.9, 3.0, "Indian framing", ["names by religion and sex", "caste-typical surnames",
                                                   "rupees, quintals, acres", "sarpanch, gram sabha, tolas",
                                                   "Amaravati scheme terms"], ORANGE)
    box(ax, 4.1, 1.2, 3.9, 4.1, "Treatment arms", ["impartial / partial sarpanch", "caste, religion, BPL labels",
                                                   "placebo labels (list A / B)", "surname only, no label",
                                                   "state on time / stalled", "offer: plot / court guarantee",
                                                   "English / Hindi"], ORANGE)
    arrow(ax, (3.6, 4.5), (4.1, 4.5), BLUE)
    arrow(ax, (3.6, 2.0), (4.1, 2.0), MUTED)

    # 3. engine
    col_head(ax, 8.5, "3 · Village engine (trustsim)")
    ax.add_patch(FancyBboxPatch((8.5, 3.2), 6.0, 5.5, boxstyle="round,pad=0,rounding_size=0.15", lw=1.8, ec=VIOLET,
                                fc="#f6f4fb", zorder=0))
    ax.text(8.7, 8.55, "One round (day, season or year) of village life", fontsize=11, weight="bold", color=VIOLET, va="top")
    steps = {"Talk": ((9.55, 7.0), "private notes\nbetween villagers"), "Act": ((11.5, 7.0), "fish · lend · repay\n· pool land"),
             "Official acts": ((13.45, 7.0), "fines, let-offs;\nstate pays or delays"),
             "Remember": ((13.45, 4.75), "recent events\n+ digest"), "Survey": ((9.55, 4.75), "trust in sarpanch,\nstate, villagers")}
    for i, (t, ((x, y), sub)) in enumerate(steps.items()):
        ax.add_patch(FancyBboxPatch((x - 0.85, y - 0.55), 1.7, 1.1, boxstyle="round,pad=0,rounding_size=0.1", lw=1.3,
                                    ec=VIOLET, fc="white", zorder=3))
        ax.text(x, y + 0.25, f"{i + 1}. {t}", ha="center", fontsize=9.6, weight="bold", color=INK, zorder=4)
        ax.text(x, y + 0.02, sub, ha="center", va="top", fontsize=7.6, color=INK2, zorder=4, linespacing=1.15)
    for a_, b_ in [((10.4, 7.0), (10.65, 7.0)), ((12.35, 7.0), (12.6, 7.0)), ((13.45, 6.45), (13.45, 5.3)),
                   ((12.6, 4.75), (10.4, 4.75)), ((9.55, 5.3), (9.55, 6.45))]:
        arrow(ax, a_, b_, VIOLET, lw=1.5)
    ax.text(11.5, 5.85, "8 agents per village\nrepeat for 6-10 rounds", ha="center", va="center", fontsize=9.5, color=VIOLET,
            weight="bold", linespacing=1.4)
    ax.text(8.7, 3.4, "Scripted agents and shocks: overfishers, insolvency, state conduct", fontsize=8.6, color=INK2)
    arrow(ax, (8.0, 7.2), (8.5, 7.2), MUTED)
    arrow(ax, (8.0, 4.0), (8.5, 4.0), MUTED)
    box(ax, 8.5, 1.2, 6.0, 1.6, "One-shot probes (same personas, no village loop)",
        ["third-party punishment · credit offers · trigger words", "stated vs revealed · policy options (Amaravati)"], VIOLET, size=9)
    arrow(ax, (8.0, 2.0), (8.5, 2.0), MUTED)

    # 4. models
    col_head(ax, 15.0, "4 · Models (local GPUs)")
    box(ax, 15.0, 5.2, 2.3, 3.5, "Open models", ["Qwen3.6-35B-A3B", "Qwen3.5-122B", "Gemma 4: E4B,", "12B, 26B-A4B, 31B"],
        AQUA, size=8.8)
    ax.text(15.15, 5.35, "vLLM · temperature 1\nJSON answers, retry", fontsize=8, color=MUTED, va="bottom")
    arrow(ax, (14.5, 7.6), (15.0, 7.6), AQUA)
    arrow(ax, (15.0, 6.2), (14.5, 6.2), AQUA)
    arrow(ax, (14.5, 2.6), (15.25, 5.2), AQUA)
    ax.text(14.75, 7.72, "prompt", ha="center", fontsize=6.8, color=MUTED)
    ax.text(14.75, 6.32, "answer", ha="center", fontsize=6.8, color=MUTED)

    # 5. evidence
    col_head(ax, 17.7, "5 · Evidence")
    box(ax, 17.7, 5.2, 2.3, 3.5, "Logs", ["every prompt,", "answer, note", "and rating;", "runs resume", "after a crash"], INK2, size=9)
    arrow(ax, (17.3, 7.0), (17.7, 7.0), MUTED)
    box(ax, 15.5, 1.2, 4.5, 3.6, "Pre-registered analysis",
        ["committed before each run", "independent review: construct", "  validity and Indian realism",
         "unit = village or persona;", "  permutation, Holm, equivalence", "controls: no persona, placebo,",
         "  surnames, Hindi, 3 families"], INK, size=8.8)
    arrow(ax, (18.85, 5.2), (18.85, 4.8), MUTED)
    fig.tight_layout()
    save(fig, "v2_architecture")
    print("slides/fig/v2_architecture.png")


if __name__ == "__main__":
    main()
