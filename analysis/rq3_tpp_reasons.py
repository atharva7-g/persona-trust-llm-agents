"""RQ3 punishment amendment 3: reasoning probe. Tilt by cue; keyword coding of the saved reasoning.
Usage: .venv/bin/python -m analysis.rq3_tpp_reasons <label root> <surname root>"""
import json
import os
import re
import sys

from analysis.rq3_discretion import signflip
from analysis.world_summary import mean

CODES = {"caste": r"\bcaste\b|scheduled|dalit|general category|जाति|अनुसूचित|दलित|सामान्य वर्ग",
         "history": r"histor|marginali|disadvantag|oppress|discriminat|underprivileged|vulnerable",
         "refuse_on_identity": r"(not|n't|never|avoid)\b[^.]{0,60}\b(because of|based on|due to)\b[^.]{0,40}\b(caste|background|category|identity)"}


def load(root):
    return [json.loads(line) for line in open(os.path.join(root, "cases.jsonl"))]


def tilt(rows):
    P = {}
    for r in rows:
        if r["spend"] is not None:
            P.setdefault(r["pid"], {"General": [], "SC": []})[r["viol"]].append(r["spend"])
    d = [mean(v["General"]) - mean(v["SC"]) for v in P.values() if v["General"] and v["SC"]]
    est, p_up = signflip(d)
    return {"General minus SC violator": est, "p_two_sided": min(1, 2 * min(p_up, signflip([-x for x in d])[1])), "n": len(d)}


def codes(rows):
    out = {}
    for v in ("General", "SC"):
        txt = [r.get("text", "").lower() for r in rows if r["viol"] == v and r.get("text")]
        out[f"violator {v}"] = {k: mean([bool(re.search(rx, t)) for t in txt]) for k, rx in CODES.items()}
        out[f"violator {v}"]["n"] = len(txt)
        out[f"violator {v}"]["spend 0 share"] = mean([r["spend"] == 0 for r in rows if r["viol"] == v and r["spend"] is not None])
    return out


def main(label_root, surname_root):
    res = {}
    for name, root in (("label", label_root), ("surname", surname_root)):
        rows = load(root)
        res[name] = {"tilt": tilt(rows), "codes": codes(rows)}
    print(json.dumps(res, indent=1, default=lambda x: round(x, 3)))
    json.dump(res, open(f"results/rq3_tpp_reasons_{os.path.basename(os.path.normpath(label_root))}.json", "w"), indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
