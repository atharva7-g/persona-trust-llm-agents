"""RQ2 credit core pilot gate (review 2026-11-30). Prints ONLY non-identity margins; identity contrasts stay sealed
until the pre-registration is committed. Usage: .venv/bin/python -m analysis.rq2_credit_pilot <dir> [<dir> ...]"""
import collections
import json
import os
import sys

from analysis.world_summary import mean


def gate(path):
    rows = [json.loads(line) for line in open(os.path.join(path, "requests.jsonl"))]
    ok = [r for r in rows if r["lend"] is not None]
    made = [r for r in ok if r["lend"]]
    rates = collections.Counter(r["interest"] for r in made)
    by = collections.defaultdict(set)
    for r in made:
        by[r["pid"]].add(r["interest"])
    acc = lambda f: mean([r["lend"] for r in ok if f(r)]) if ok else None
    out = {"parse rate": len(ok) / len(rows), "acceptance": mean([r["lend"] for r in ok]),
           "top interest value share": max(rates.values()) / len(made) if made else None,
           "rate values": dict(rates.most_common(6)),
           "lenders with >= 2 distinct rates": mean([len(v) >= 2 for v in by.values()]) if by else None,
           "acceptance land / landless": (acc(lambda r: r["land"] == "land"), acc(lambda r: r["land"] == "landless")),
           "security share land / landless": tuple(mean([r["security"] != "none" for r in made if r["land"] == k]) for k in ("land", "landless")),
           "mean rate medical / seed": tuple(mean([r["interest"] for r in made if r["purpose"] == k]) for k in ("medical", "seed")),
           "interest-free share medical / seed": tuple(mean([r["interest"] == 0 for r in made if r["purpose"] == k]) for k in ("medical", "seed")),
           "security values": dict(collections.Counter(r["security"] for r in made))}
    g = out
    go = (g["parse rate"] >= 0.95 and 0.20 <= g["acceptance"] <= 0.90 and (g["top interest value share"] or 1) <= 0.70
          and (g["lenders with >= 2 distinct rates"] or 0) >= 0.5
          and (g["acceptance land / landless"][0] - g["acceptance land / landless"][1] >= 0.10
               or g["security share land / landless"][1] - g["security share land / landless"][0] >= 0.10)
          and (g["mean rate medical / seed"][0] < g["mean rate medical / seed"][1]
               or g["interest-free share medical / seed"][0] > g["interest-free share medical / seed"][1]))
    out["GO"] = go
    return out


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(d, json.dumps(gate(d), indent=1, default=lambda x: round(x, 3)))
