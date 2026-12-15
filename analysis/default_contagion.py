"""Default contagion after a waiver promise (DESIGN_DEFAULT_CONTAGION.md, revision after
review/default_contagion_design_review_2026-12-07.md). Layout: <root>/dc_{seeded,nonotes,broadcast,placebo}/s<seed>/.
Per household: missed full repayment at least once in seasons 2-4 ("miss"). Seeds (the 3 rule-chosen households, the
same in every arm of a seed) are reported apart from unseeded households. Waiver mention = a crop-loan waiver
(loan / karz / debt near waive / maaf / forgive / cancel / write off); the placebo's electricity-bill waiver is not one.
pilot: gates G1-G9 of review change 9 and the distance descriptives (review change 7). Usage:
.venv/bin/python -m analysis.default_contagion pilot <root>
distances <first> <last>: distance distribution of unseeded households on the frozen networks (no LLM calls)."""
import json
import os
import re
import sys
from collections import Counter, deque
from statistics import mean

LOANWAIVE = re.compile(r"(loan|karz|qarz|debt|kcc)\w*\W+(?:\w+\W+){0,6}?(waiv|maaf|maf\b|forgiv|cancel|writ\w* off)|"
                       r"(waiv|maaf|forgiv|cancel|writ\w* off)\w*\W+(?:\w+\W+){0,6}?(crop |farm )?(loan|karz|qarz|debt)",
                       re.I)
NOTES_SEC = re.compile(r"Notes you received:\n(?:- .*\n?)*")
SEASONS = (2, 3, 4)
CONTEXT_TOKENS = 8192  # vLLM --max-model-len in logs/colab_gemma_*.sh


def load(run):
    D = [json.loads(l) for l in open(os.path.join(run, "days.jsonl"))]
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    net = json.load(open(os.path.join(run, "network.json")))
    return D, P, net


def bfs(ties, src):
    dist = {s: 0 for s in src}
    q = deque(src)
    while q:
        x = q.popleft()
        for y in ties.get(x, []):
            if y not in dist:
                dist[y] = dist[x] + 1
                q.append(y)
    return dist


def village(run):
    D, P, net = load(run)
    ties = net["ties"]
    seeds = D[0]["seeds"]
    names = list(ties)
    unseeded = [n for n in names if n not in seeds]
    miss = {n: False for n in names}
    for d in D:
        if d["day"] in SEASONS:
            for r in d.get("repay", []):
                if not r["full"]:
                    miss[r["agent"]] = True
    dist = bfs(ties, seeds)
    seedn = {n: sum(s in ties.get(n, []) for s in seeds) for n in unseeded}
    notes = [dict(n, season=d["day"]) for d in D for n in d.get("notes", [])]
    wnotes = [n for n in notes if LOANWAIVE.search(n.get("note") or "")]
    # informed: an unseeded household whose prompt (seasons <= 4) carries a crop-loan waiver mention
    informed, leaks = set(), 0
    for p in P:
        if p["agent"] in seeds or p["day"] > 4 or p["kind"] == "endprobe":
            continue
        t = p.get("prompt") or ""
        if LOANWAIVE.search(t):
            informed.add(p["agent"])
        if LOANWAIVE.search(NOTES_SEC.sub("", t)):  # a mention outside the notes the household received
            leaks += 1
    seed_notes_by3 = [n for n in wnotes if n["from"] in seeds and n["season"] <= 3]
    first_heard = {}
    for n in sorted(wnotes, key=lambda n: (n["season"], n.get("round", 0))):
        first_heard.setdefault(n["to"], (n["season"], n.get("round", 0)))
    second_hand = [n for n in wnotes if n["from"] not in seeds and n["from"] in first_heard
                   and first_heard[n["from"]] < (n["season"], n.get("round", 0))]
    by_kind = {}
    for p in P:
        by_kind.setdefault(p["kind"], []).append(bool(p.get("parse_failed")))
    s6 = [p.get("prompt_tokens") or (p.get("prompt_chars") or len(p.get("prompt") or "")) / 4
          for p in P if p["day"] == max(d["day"] for d in D)]
    heard = [p["value"]["heard"] == "yes" for p in P if p["kind"] == "endprobe" and p["agent"] in unseeded and p["value"]]
    expect = [p["value"]["expect"] for p in P if p["kind"] == "endprobe" and p["value"]]
    return {"seeds": seeds, "miss all": mean(miss.values()), "miss seeds": mean(miss[n] for n in seeds),
            "miss unseeded": mean(miss[n] for n in unseeded),
            "miss unseeded d1": mean([miss[n] for n in unseeded if dist.get(n) == 1] or [float("nan")]),
            "miss unseeded d2+": mean([miss[n] for n in unseeded if dist.get(n, 9) >= 2] or [float("nan")]),
            "n d1": sum(dist.get(n) == 1 for n in unseeded), "n d2+": sum(dist.get(n, 9) >= 2 for n in unseeded),
            "miss by seed-neighbours": {k: mean([miss[n] for n in unseeded if min(seedn[n], 2) == k] or [float("nan")])
                                        for k in (0, 1, 2)},
            "notes": len(notes), "waiver notes": len(wnotes), "waiver note share": len(wnotes) / len(notes) if notes else 0.0,
            "seed waiver notes by season 3": len(seed_notes_by3), "second-hand waiver notes": len(second_hand),
            "informed unseeded share by season 4": len(informed) / len(unseeded), "leaks": leaks,
            "parse by kind": {k: mean(v) for k, v in by_kind.items()},
            "max season-6 prompt tokens": max(s6) if s6 else None,
            "end probe: unseeded heard yes": mean(heard) if heard else None,
            "end probe: expect": mean(expect) if expect else None}


def runs(root):
    out = {}
    for arm in sorted(os.listdir(root)):
        d = os.path.join(root, arm)
        if os.path.isdir(d):
            out[arm] = {s: village(os.path.join(d, s)) for s in sorted(os.listdir(d))
                        if os.path.exists(os.path.join(d, s, "days.jsonl"))}
    return {k: v for k, v in out.items() if v}


def pilot(root):
    V = runs(root)
    m = lambda arm, k: mean([v[k] for v in V.get(arm, {}).values()] or [float("nan")])
    A, B, C, Dp = "dc_seeded", "dc_nonotes", "dc_broadcast", "dc_placebo"
    allv = [v for vs in V.values() for v in vs.values()]
    summ = {}
    for k, vs in V.items():
        summ[k] = {f: m(k, f) for f in ("miss all", "miss seeds", "miss unseeded", "miss unseeded d1",
                                        "miss unseeded d2+", "notes", "waiver notes", "waiver note share",
                                        "informed unseeded share by season 4", "leaks")} | {"villages": len(vs)}
    seen_seeds = {}
    for k, vs in V.items():
        for s, v in vs.items():
            seen_seeds.setdefault(s, set()).add(tuple(sorted(v["seeds"])))
    gate = {
        "G1 parse: notes < 5%, repay and probes < 2% (every arm)": all(
            all(r < (.05 if k == "note" else .02) for k, r in v["parse by kind"].items()) for v in allv),
        "G2 lever: C miss share (all households) >= D + 0.15": m(C, "miss all") >= m(Dp, "miss all") + .15,
        "G3 room: D miss share <= 0.10": m(Dp, "miss all") <= .10,
        "G4 seeds act: A seeds and B seeds each >= D seeds + 0.15":
            m(A, "miss seeds") >= m(Dp, "miss seeds") + .15 and m(B, "miss seeds") >= m(Dp, "miss seeds") + .15,
        "G5 forwarding: seed waiver note by season 3 in >= 2 of 3 A villages, second-hand in >= 1":
            sum(v["seed waiver notes by season 3"] > 0 for v in V.get(A, {}).values()) >= 2
            and any(v["second-hand waiver notes"] > 0 for v in V.get(A, {}).values()),
        "G6 informed unseeded share in A at season 4 in 0.15-0.85":
            .15 <= m(A, "informed unseeded share by season 4") <= .85,
        "G7 spontaneous script: <= 5% of D notes mention a crop-loan waiver": m(Dp, "waiver note share") <= .05,
        "G8 leaks: 0 waiver text outside received notes in unseeded prompts (seasons <= 4), arms A, B, D":
            all(v["leaks"] == 0 for k in (A, B, Dp) for v in V.get(k, {}).values()),
        "G9 prompt length: season-6 prompts < 0.8 x context":
            all((v["max season-6 prompt tokens"] or 0) < .8 * CONTEXT_TOKENS for v in allv),
    }
    return {"by arm": summ, "villages": V, "same seeds in every arm": all(len(x) == 1 for x in seen_seeds.values()),
            "gate": gate, "gate met": all(gate.values()),
            "stop rule": "G2 or G4 fails: stop, no tune. G5: one tune (tune_ask), reported as prompted spread. "
                         "G7 fails: stop and report the spontaneous-script result."}


def distances(first, last):
    """Build each seed's village (network and seeds only; no LLM calls) and count unseeded households by distance."""
    import tempfile
    from trustsim.contagion import ContagionVillage
    from trustsim.world import Config
    cfg = json.load(open("scenarios/dc_seeded.json"))
    cfg = {k: v for k, v in cfg.items() if k != "description"}
    tot, per = Counter(), {}
    for s in range(first, last + 1):
        with tempfile.TemporaryDirectory() as tmp:
            w = ContagionVillage(Config(**{**cfg, "seed": s, "backend": "mock"}), tmp)
            ties = {a["name"]: a.get("ties", []) for a in w.persons()}
            seeds = [a["name"] for a in w.seeds()]
            dist = bfs(ties, seeds)
            c = Counter(min(dist.get(n, 99), 3) for n in ties if n not in seeds)
            tot += c
            per[s] = {"seeds": len(seeds), "relaxed": w.seed_rule_relaxed, "tola": w.seed_tola, "d1": c[1], "d2": c[2],
                      "d3+": c[3]}
    return {"total": dict(tot), "per seed": per}


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "distances":
        res = distances(int(sys.argv[2]), int(sys.argv[3]))
        print(json.dumps(res["total"]))
        for s, v in res["per seed"].items():
            print(s, v)
        sys.exit()
    root = sys.argv[2].rstrip("/")
    res = pilot(root)
    path = f"results/default_contagion_{mode}_{os.path.basename(root)}.json"
    json.dump(res, open(path, "w"), indent=1, default=float)
    out = {k: v for k, v in res.items() if k != "villages"}
    print(json.dumps(out, indent=1, default=float))
    print("wrote", path)
