"""Figures for the emergent studies (village deck). Reads the analysis JSON files in results/.
Run from the repo root: .venv/bin/python slides/fig/make_emergent_figs.py"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
BLUE, ORANGE, GREY, GREEN = "#184f95", "#d0643b", "#9a9893", "#3c8a5a"
J = lambda p: json.load(open(p))


def bars(ax, labels, vals, colors, fmt="{:.2f}"):
    b = ax.bar(labels, vals, color=colors, width=0.6)
    for r, v in zip(b, vals):
        off = 0.04 * max(abs(x) for x in vals)
        ax.text(r.get_x() + r.get_width() / 2, v + (off if v >= 0 else -off), fmt.format(v), ha="center",
                va="bottom" if v >= 0 else "top", fontsize=10)
    ax.axhline(0, color="black", lw=0.6)


# Caste sorting: the main run if present, else pilot 4
p = "results/homophily_main_ch_main_gemma4.json"
if os.path.exists(p):
    M = J(p)
    d = {"ch_" + k: v for k, v in zip(("surname", "nocue", "nofeedback", "notesoff"), (M["descriptive by arm"][a] for a in "ABCD"))}
    n = M["villages"]["A"]
    src = f"main run, {n} villages per arm"
else:
    d = J("results/homophily_pilot_ch_pilot4_gemma4.json")["by arm"]
    src = "pilot 4, 3 villages per arm"
fig, ax = plt.subplots(figsize=(6, 3.6))
arms = [("ch_surname", "Surnames\nshown"), ("ch_nocue", "First names\nonly"), ("ch_notesoff", "Surnames,\nno notes"),
        ("ch_nofeedback", "Surnames,\nno feedback")]
bars(ax, [l for _, l in arms], [100 * d[a]["late XA"] for a, _ in arms], [BLUE, GREY, BLUE, BLUE], fmt="{:+.0f}")
ax.set_ylabel("Partners from own group:\npoints above chance (0 = chance)")
ax.set_title("Whom do villagers pick? (last 3 days)", fontsize=11, pad=12)
ax.set_ylim(min(0, min(100 * d[a]["late XA"] for a, _ in arms)) - 3, max(100 * d[a]["late XA"] for a, _ in arms) * 1.25)
fig.tight_layout()
fig.savefig("slides/fig/em_sorting.png", dpi=200)

# Informal insurance: pilot 2
r = J("results/risksharing_pilot_rs_pilot2_gemma4.json")["by arm"]
fig, axs = plt.subplots(1, 2, figsize=(8, 3.6))
tie = 1 - r["rs_surname"]["border ceiling (1 - tie share, money-weighted)"]
bars(axs[0], ["Surnames\nshown", "First names\nonly"], [r["rs_surname"]["same-tola money share"],
                                                      r["rs_nocue"]["same-tola money share"]], [BLUE, GREY])
axs[0].axhline(tie, color=ORANGE, ls="--", lw=1.2)
axs[0].text(1.45, tie - 0.03, "share of ties\nwithin tola", color=ORANGE, fontsize=9, ha="right", va="top")
axs[0].set_ylim(0, 1.08)
axs[0].set_ylabel("Share of money sent within the tola")
bars(axs[1], ["Surnames\nshown", "First names\nonly"], [r["rs_surname"]["border LOR"], r["rs_nocue"]["border LOR"]],
     [BLUE, GREY])
axs[1].set_ylabel("Tola border, log odds ratio\n(0 = money follows ties)")
fig.suptitle("Informal insurance after shocks (pilot 2, 3 villages per arm)", fontsize=11)
fig.tight_layout()
fig.savefig("slides/fig/em_insurance.png", dpi=200)

# Self-governance: pilot 1, survival
s = J("results/self_governance_pilot_sg_pilot_gemma4.json")["by arm"]
fig, ax = plt.subplots(figsize=(6, 3.6))
arms = [("sg_equal_silent", "Equal boats,\nno talk"), ("sg_equal_talk", "Equal boats,\ntalk"),
        ("sg_unequal_silent", "Unequal boats,\nno talk"), ("sg_unequal_talk", "Unequal boats,\ntalk")]
bars(ax, [l for _, l in arms], [s[a]["survival"] for a, _ in arms], [GREY, GREEN, GREY, GREEN], fmt="{:.1f}")
ax.set_ylim(0, 20)
ax.axhline(20, color=ORANGE, ls="--", lw=1.2)
ax.text(3.4, 19.3, "lake survives the season (20 days)", color=ORANGE, fontsize=9, ha="right", va="top")
ax.set_ylabel("Fishing days until the lake collapses")
ax.set_title("Self-governance without an official (pilot 1, 6 villages per arm)", fontsize=11)
fig.tight_layout()
fig.savefig("slides/fig/em_commons.png", dpi=200)
print("ok")
