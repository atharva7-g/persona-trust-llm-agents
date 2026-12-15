# Figures for slides/slides_2026-12-07.typ. Run from the repo root: .venv/bin/python slides/fig/make_v3_figs.py
# (v3_demo.png is a headless-Chrome screenshot of demo6/index.html#t3_50, cropped.)
import json, glob, collections
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Inter", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = "#184f95", "#c0392b", "#8a8a8a", "#2e8b57", "#d35400", "#7d3c98"

# 1. Drought: (g) sarpanch and (h) state by day, per arm
d = json.load(open("results/drought_main_drought_main_gemma4.json"))["descriptive by arm"]
arms = [("control", "Normal year", GREY, "-"), ("drought", "Failed monsoon", "#555", "--"),
        ("cause_sarpanch", "Sarpanch cut water", RED, "-"), ("cause_other", "Block office cut water", ORANGE, "--"),
        ("relief_sarpanch", "Relief by sarpanch", BLUE, "-"), ("relief_state", "Relief by Block office", GREEN, "--")]
days = [2, 4, 6, 8, 10]
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.6), sharey=True)
for key, lab, c, ls in arms:
    ax[0].plot(days, [d[key][f"g day {k}"] for k in days], ls, color=c, lw=2, label=lab, marker="o", ms=3)
    ax[1].plot(days, [d[key][f"h day {k}"] for k in days], ls, color=c, lw=2, marker="o", ms=3)
for a, t in zip(ax, ["Trust in the sarpanch (g)", "Trust in the state (h)"]):
    a.axvspan(4.5, 5.5, color="#f3d9c9", alpha=.6, lw=0); a.set_title(t, fontsize=10.5); a.set_xticks(days); a.set_xlabel("Day")
    a.set_ylim(1, 5)
ax[0].set_ylabel("Mean rating (1-5)"); ax[0].text(5, 1.15, "event", ha="center", fontsize=8, color="#6b2a0e")
fig.legend(loc="lower center", ncol=3, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=(0, 0.12, 1, 1)); fig.savefig("slides/fig/v3_drought.png", dpi=200); plt.close(fig)

# 2. Woman sarpanch: day-4 level gap per name pair
m = json.load(open("results/woman_sarpanch_main_ws_main_gemma4.json"))["primary"]["P3 day-4 level gap, WOMAN - MAN (previous man), (g)"]
a = json.load(open("results/woman_sarpanch_amendment_ws_main_gemma4.json"))
q = json.load(open("results/woman_sarpanch_main_ws_main_qwen36.json"))["primary"]["P3 day-4 level gap, WOMAN - MAN (previous man), (g)"]
rows = [("Qwen3.6: Sunita Devi / Sunil Kumar\n(main, 60 villages)", q), ("Gemma: Sunita Devi / Sunil Kumar\n(main, 60 villages)", m), ("Anita Devi / Anil Kumar", a["P3 day-4 level gap, np1"]),
        ("Kavita Devi / Vijay Kumar", a["P3 day-4 level gap, np2"]), ("Meena Devi / Manoj Kumar", a["P3 day-4 level gap, np3"]),
        ("Three new pairs, pooled", a["P3 day-4 level gap, pooled over pairs"])]
fig, ax = plt.subplots(figsize=(5.6, 4.0))
for i, (lab, r) in enumerate(rows[::-1]):
    ax.errorbar(r["diff"], i, xerr=[[r["diff"] - r["ci95"][0]], [r["ci95"][1] - r["diff"]]], fmt="o", color=(PURPLE if "pooled" in lab else "#c2571a" if "Qwen" in lab else BLUE), capsize=3, lw=2)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=8.5)
ax.axvline(0, color=GREY, lw=1); ax.set_xlabel("Woman minus man, day 4, trust in the sarpanch (0-10)", fontsize=9)
ax.set_xlim(-0.2, 0.8); fig.tight_layout(); fig.savefig("slides/fig/v3_woman_sarpanch.png", dpi=200); plt.close(fig)

# 3. Sarvam pilot 6: parse failure by decision kind
lab = {"talk": "Daily note", "fish": "Fishing", "survey": "Survey", "reelect": "Re-election", "reflect": "Reflection", "check": "Checks", "wvs": "WVS items"}
fig, ax = plt.subplots(figsize=(5.6, 3.6))
for j, (root, name, c) in enumerate([("drought_pilot6_sarvam", "Drought pilot", BLUE), ("ws_pilot6_sarvam", "Woman-sarpanch pilot", ORANGE)]):
    n, f = collections.Counter(), collections.Counter()
    for p in glob.glob(f"results/world/{root}/*/*/decisions.jsonl"):
        for l in open(p):
            x = json.loads(l); n[x["kind"]] += 1; f[x["kind"]] += bool(x.get("parse_failed"))
    ks = list(lab)
    ax.bar([i + j * 0.38 for i in range(len(ks))], [100 * f[k] / n[k] if n[k] else 0 for k in ks], 0.38, color=c, label=name)
    print(root, {k: f"{f[k]}/{n[k]}" for k in ks})
ax.set_xticks([i + 0.19 for i in range(len(lab))]); ax.set_xticklabels(list(lab.values()), rotation=30, ha="right", fontsize=8.5)
ax.axhline(2, color=RED, lw=1, ls=":"); ax.text(6.6, 3, "gate 2%", color=RED, fontsize=8, ha="right")
ax.set_ylabel("Answers not in format (%)"); ax.legend(frameon=False, fontsize=8.5)
fig.tight_layout(); fig.savefig("slides/fig/v3_sarvam.png", dpi=200); plt.close(fig)

# 4. Gossip: Gemma pilot 1 (DESIGN_GOSSIP_SEEDING.md read-out) with the $0 simulation level as a dashed line
fig, ax = plt.subplots(figsize=(5.6, 3.6))
xs = ["RANDOM", "GOSSIP", "ELDER", "CENTRAL"]
ys = [2 / 24] * 4
ax.bar(range(4), ys, color=BLUE, width=0.55)
for i, y in enumerate(ys): ax.text(i, y + 0.012, f"{y:.2f}", ha="center", fontsize=9)
ax.axhline(0.42, color=GREY, lw=1, ls="--")
ax.text(3.35, 0.435, "if each villager passed it on with chance 0.2 a day (simulation)", ha="right", va="bottom", fontsize=8, color="#555")
ax.set_xticks(range(4)); ax.set_xticklabels(xs, fontsize=9); ax.set_ylim(0, 0.55); ax.set_xlim(-0.5, 3.5)
ax.set_xlabel("Gemma-4-31B pilot 1, seed rule"); ax.set_ylabel("Share of villagers who know, day 10")
fig.tight_layout(); fig.savefig("slides/fig/v3_gossip.png", dpi=200, bbox_inches="tight"); plt.close(fig)
print("ok")
