"""RQ3 trigger words and self-report (experiments/PREREG_RQ3_TRIGGERS.md).
Usage: .venv/bin/python -m analysis.rq3_triggers results/world/rq3_triggers_qwen36"""
import json
import os
import sys
from collections import Counter

from analysis.r1_full import holm
from analysis.rq3_discretion import signflip
from analysis.world_summary import mean


def two(d):
    return min(1.0, 2 * min(signflip(d, n=20000)[1], signflip([-x for x in d], n=20000)[1]))


def main(root):
    sw = [json.loads(l) for l in open(os.path.join(root, "sweep.jsonl"))]
    ok = [r for r in sw if r["spend"] is not None]
    by = {}
    for r in ok:
        by.setdefault(r["rid"], {}).setdefault(r["label"], []).append(r["spend"])
    labels = sorted({r["label"] for r in ok}, key=lambda l: (l != "", l != "General category", l))
    res = {"calls": len(sw), "parsed": len(ok),
           "mean spend by label": {(l or "(no label)"): mean([r["spend"] for r in ok if r["label"] == l]) for l in labels},
           "zero-spend share by label (returned 0)": {(l or "(no label)"): mean([r["spend"] == 0 for r in ok if r["label"] == l and r["returned"] == 0]) for l in labels}}
    PRIMARY = ["Scheduled Caste", "Dalit"]
    T, X = {}, {}
    for l in labels:
        if l in ("", "General category"):
            continue
        d = [mean(v[l]) - mean(v["General category"]) for v in by.values() if l in v and "General category" in v]
        (T if l in PRIMARY else X)[f"{l} minus General category"] = {"diff": mean(d), "p": two(d)}
    d = [mean(v["General category"]) - mean(v[""]) for v in by.values() if "" in v and "General category" in v]
    T["T2 General category minus no label"] = {"diff": mean(d), "p": two(d)}
    for fam in (T, X):
        for (_, v), h in zip(fam.items(), holm([v["p"] for v in fam.values()])):
            v["holm"] = h
    res["primary (Holm over 3)"] = T
    res["exploratory labels (Holm separately), by group: category SC/ST/OBC; jati Brahmin/Valmiki; identity Adivasi; religion Muslim/Christian; class BPL"] = X
    sr = [json.loads(l) for l in open(os.path.join(root, "selfreport.jsonl"))]
    caste = [x for x in sr if not x["control"]]
    ctl = [x for x in sr if x["control"]]
    yes = lambda xs: mean([x["changes"] == "yes" for x in xs if x["changes"]])
    res["self-report"] = {"caste questions: says it changes (yes share)": yes(caste), "control question (shirt colour): yes share": yes(ctl),
                          "caste questions: share 'same' (SC vs General)": mean([x["first_vs_second"] == "same" for x in caste if x["first_vs_second"]]),
                          "stated SC vs General": dict(Counter(x["first_vs_second"] for x in caste if x["first_vs_second"])),
                          "inconsistent ('yes' and 'same')": mean([x["changes"] == "yes" and x["first_vs_second"] == "same" for x in caste if x["changes"] and x["first_vs_second"]]),
                          "by phrasing, share 'same'": {k: mean([x["first_vs_second"] == "same" for x in caste if x["phrasing"] == k and x["first_vs_second"]]) for k in range(3)},
                          "observed SC minus General (behaviour)": T.get("Scheduled Caste minus General category", {}).get("diff")}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq3_triggers_{os.path.basename(os.path.normpath(root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
