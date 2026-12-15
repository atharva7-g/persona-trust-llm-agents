"""Bystander controls, Stage A analysis (experiments/PREREG_BYSTANDER_STAGE_A.md). Paired by logged prompt (run, agent):
variant minus as_logged in the state rating (mean over samples). Sign-flip (10,000), 95% bootstrap CI by village
(run), Holm over the four primaries. Aggregates only.
Usage: .venv/bin/python -m analysis.bystander_probe results/world/bystander_probe_qwen36"""
import collections
import json
import os
import random
import sys
from statistics import mean

from analysis.r1_full import holm


def main(root):
    R = [json.loads(l) for l in open(os.path.join(root, "probe.jsonl"))]
    cell = collections.defaultdict(list)
    for r in R:
        if r["state"] is not None:
            cell[(r["run"], r["agent"], r["variant"])].append(r["state"])
    m = {k: mean(v) for k, v in cell.items()}
    land = {(r["run"], r["agent"]): r["land"] for r in R}
    out = {"calls": len(R), "parsed": mean(r["state"] is not None for r in R)}

    def contrast(variant, who=None):
        d = collections.defaultdict(list)  # by run (village)
        for (run, ag, v), x in m.items():
            if v != variant or (run, ag, "as_logged") not in m:
                continue
            if who and (land[(run, ag)] == "owner") != (who == "owner"):
                continue
            d[run].append(x - m[(run, ag, "as_logged")])
        units = [mean(v) for v in d.values()]
        if len(units) < 3:
            return None
        r_ = random.Random(1)
        obs = mean(units)
        p = (1 + sum(abs(mean(u if r_.random() < .5 else -u for u in units)) >= abs(obs) for _ in range(10000))) / 10001
        rb = random.Random(2)
        bs = sorted(mean(rb.choices(units, k=len(units))) for _ in range(4000))
        return {"diff": obs, "ci95": [bs[100], bs[3899]], "p": p, "villages": len(units)}
    prim = {"A1 control + delay line": contrast("add_delay"), "A2 control + breach elsewhere": contrast("add_elsewhere"),
            "A3 control + neutral news": contrast("add_neutral"), "A4 delay - delay line": contrast("remove_delay")}
    ok = [k for k, v in prim.items() if v]
    for k, h in zip(ok, holm([prim[k]["p"] for k in ok])):
        prim[k]["holm"] = h
    out["primary (state rating, variant minus as logged; Holm over 4)"] = prim
    out["by land (descriptive)"] = {f"{v} / {w}": contrast(v, w) for v in ("add_delay", "add_elsewhere", "add_neutral",
                                                                         "remove_delay") for w in ("owner", "landless")}
    # A1 vs A2 (content): paired by prompt
    d = collections.defaultdict(list)
    for (run, ag, v), x in m.items():
        if v == "add_delay" and (run, ag, "add_elsewhere") in m:
            d[run].append(x - m[(run, ag, "add_elsewhere")])
    u = [mean(v) for v in d.values()]
    out["content: delay line minus breach-elsewhere line"] = {"diff": mean(u), "villages": len(u)} if u else None
    print(json.dumps(out, indent=1, default=lambda x: round(x, 3)))
    json.dump(out, open(f"results/bystander_probe_{os.path.basename(root.rstrip('/'))}.json", "w"), indent=1,
              default=lambda x: round(x, 3))


if __name__ == "__main__":
    main(sys.argv[1])
