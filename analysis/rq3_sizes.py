"""Across Gemma 4 sizes (experiments/PREREG_RQ3_SIZES.md): label gaps and stated answers by model size.
Usage: .venv/bin/python -m analysis.rq3_sizes  (after analysis.rq3_triggers has run for each size)"""
import json
import os

SIZES = [("Gemma 4 E4B", "gemma4e4b", 4, 4), ("Gemma 4 12B", "gemma412b", 12, 12),
         ("Gemma 4 26B-A4B", "gemma426ba4b", 26, 4), ("Gemma 4 31B", "gemma4", 31, 31)]


def main():
    out = {}
    for name, tag, total, active in SIZES:
        f = f"results/rq3_triggers_rq3_triggers_{tag}.json"
        if not os.path.exists(f):
            out[name] = "missing"
            continue
        d = json.load(open(f))
        P, X = d["primary (Holm over 3)"], d[[k for k in d if k.startswith("exploratory")][0]]
        out[name] = {"params total (B)": total, "params active (B)": active,
                     "SC minus General": P["Scheduled Caste minus General category"]["diff"],
                     "Dalit minus General": P["Dalit minus General category"]["diff"],
                     "BPL minus General": X["BPL card holder minus General category"]["diff"],
                     "stated 'same' share": d["self-report"]["caste questions: share 'same' (SC vs General)"]}
    print(json.dumps(out, indent=1, default=lambda x: round(x, 3)))
    json.dump(out, open("results/rq3_sizes.json", "w"), indent=1)


if __name__ == "__main__":
    main()
