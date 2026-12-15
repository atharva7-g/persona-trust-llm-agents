"""Aggregate trust profile of the WVS-7 India sample (v6.0). Reads data/wvs (git-ignored; the
licence forbids redistributing the microdata). Prints weighted aggregates only.
Usage: .venv/bin/python -m analysis.wvs_india
"""
import csv
from collections import defaultdict

PATH = "data/wvs/WVS_Cross-National_Wave_7_csv_v6_0.csv"
STATES = {"356004": "Bihar", "356008": "Haryana", "356015": "Maharashtra", "356021": "Punjab",
          "356025": "Telangana", "356028": "Uttar Pradesh", "356029": "West Bengal", "356034": "Delhi"}
RELIGION = {"6": "Hindu", "5": "Muslim", "9": "Other", "7": "Buddhist", "1": "Catholic"}
CASTE = {"356017": "Hindu SC", "356018": "Hindu ST", "356019": "Hindu OBC", "356024": "General"}
TRUST = {"Q58": "family", "Q59": "neighbourhood", "Q60": "people known personally",
         "Q61": "people met first time", "Q62": "another religion", "Q63": "another nationality"}
INST = {"Q69": "police", "Q70": "courts", "Q71": "government", "Q72": "political parties",
        "Q73": "parliament"}


def load():
    with open(PATH, newline="", encoding="utf-8", errors="replace") as f:
        return [r for r in csv.DictReader(f) if r["B_COUNTRY_ALPHA"] == "IND"]


def wshare(rows, key, ok):
    """Weighted share of valid answers (>0) for which ok(value) holds."""
    num = den = 0.0
    for r in rows:
        v, w = int(r[key]), float(r["W_WEIGHT"] or 1)
        if v > 0:
            den += w
            num += w * ok(v)
    return num / den if den else float("nan"), sum(1 for r in rows if int(r[key]) > 0)


def main():
    rows = load()
    print(f"India, WVS-7 v6.0: N = {len(rows)}, year {rows[0]['A_YEAR']}, interview language code "
          f"{rows[0]['LNGE_ISO']}")
    groups = {"all": rows}
    for k, lab in RELIGION.items():
        groups[lab] = [r for r in rows if r["Q289"] == k]
    for k, lab in CASTE.items():
        groups[lab] = [r for r in rows if r["Q290"] == k]
    for k, lab in STATES.items():
        groups[lab] = [r for r in rows if r["N_REGION_ISO"] == k]
    groups["urban"] = [r for r in rows if r["H_URBRURAL"] == "1"]
    groups["rural"] = [r for r in rows if r["H_URBRURAL"] == "2"]
    head = ["group", "n", "general"] + list(TRUST.values()) + list(INST.values())
    print("\nShare who trust (general: 'most people can be trusted'; others: trust completely or "
          "somewhat / a great deal or quite a lot of confidence), weighted:")
    print(" | ".join(head))
    for g, rs in groups.items():
        if not rs:
            continue
        cells = [g, str(len(rs)), f"{wshare(rs, 'Q57', lambda v: v == 1)[0]:.2f}"]
        cells += [f"{wshare(rs, q, lambda v: v <= 2)[0]:.2f}" for q in list(TRUST) + list(INST)]
        print(" | ".join(cells))


if __name__ == "__main__":
    main()
