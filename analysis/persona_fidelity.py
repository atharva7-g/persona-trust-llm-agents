"""Persona fidelity in the villages: each agent's day-0 WVS answers vs its own respondent's real answers
(data/wvs/personas_india.jsonl `targets`), against the modal-answer baseline. Aggregates only.
Usage: .venv/bin/python -m analysis.persona_fidelity results/world/wvs_rq1f_qwen36 [more roots]"""
import collections
import glob
import json
import sys


def main(roots):
    P = {json.loads(l)["id"]: json.loads(l)["targets"] for l in open("data/wvs/personas_india.jsonl")}
    items = list(next(iter(P.values())))
    mode = {q: collections.Counter(t[q] for t in P.values() if t[q] is not None).most_common(1)[0][0] for q in items}
    out = {}
    for root in roots:
        per = collections.defaultdict(lambda: {"agent": [], "real": [], "exact": [], "modal": []})
        for run in glob.glob(root + "/**/state.json", recursive=True):
            d0 = run[:-len("state.json")]
            ids = {a["name"]: a.get("wvs_id") for a in json.load(open(run))["agents"]}
            for l in open(d0 + "decisions.jsonl"):
                d = json.loads(l)
                if d["kind"] != "wvs" or d["day"] != 0 or not isinstance(d.get("value"), dict):
                    continue
                t = P.get(ids.get(d["agent"]))
                for q, v in (d["value"].items() if t else []):
                    if t.get(q) is not None:
                        x = per[q]; x["agent"].append(v); x["real"].append(t[q]); x["exact"].append(v == t[q]); x["modal"].append(mode[q] == t[q])
        m = lambda xs: sum(xs) / len(xs) if xs else None
        allx = [e for x in per.values() for e in x["exact"]]; allm = [e for x in per.values() for e in x["modal"]]
        out[root] = {"answers": len(allx), "agent exact match": m(allx), "modal-answer baseline": m(allm),
                     "per item (agent mean, real mean, agent exact, modal exact)":
                     {q: [m(x["agent"]), m(x["real"]), m(x["exact"]), m(x["modal"])] for q, x in sorted(per.items())}}
    print(json.dumps(out, indent=1, default=lambda x: round(x, 3)))
    json.dump(out, open("results/persona_fidelity.json", "w"), indent=1, default=lambda x: round(x, 3))


if __name__ == "__main__":
    main(sys.argv[1:])
