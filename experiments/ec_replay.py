"""Day-10 allocation-prompt replay for the elite-capture study (experiments/PREREG_ELITE_CAPTURE.md, "Day-10 allocation
replay"; secondary, no new villages).

For every main SURNAME and NO-CUE village of a pradhan tola t (layout <root>/ec2_{t}_{surname,nocue,list}/s<seed>/), take
the pradhan's exact day-10 allocation messages and ask again, K samples each, same model, temperature (1.0, the
trustsim.llm.chat default used by the main run) and max_tokens (from the run's config), with the same parse and up to two
repair turns as trustsim/world.py _ask:
  R0  SURNAME prompt as is;
  R1  SURNAME prompt with surnames deleted ("First Surname" -> "First" everywhere, system and user: the NO-CUE form);
  R2  NO-CUE prompt with surnames added (first name -> full name of the same seed and pradhan tola, whole words);
  R3  SURNAME prompt with the LIST arm's lekhpal sentence of that seed inserted (same order as in the LIST arm);
  R4  NO-CUE prompt as is.
The system message is rebuilt from the saved run (state.json, config.json) exactly as World._ask builds it; the user
message is the logged allocation prompt (decisions.jsonl). Nothing here writes into the run folders.

Output: <out>/ec2_{t}/s<seed>/replay.jsonl, one record per (R, k): {"R", "k", "kits" (first names, [] if the parse
failed), "parse_failed", "attempts", "prompt_tokens", "texts"}. Resumable: a village whose file already holds every
(R, k) is skipped. Usage:
  .venv/bin/python -m experiments.ec_replay --root results/world/ec_main_gemma4 --out results/world/ec_main_gemma4_replay \
      --backend vllm --model gemma-4-31b [--k 5] [--seeds 1-40] [--workers 16]
  (--backend mock draws 6 roster names at random: a plumbing test only.)
"""
import argparse
import json
import os
import random
import re
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.world import Config, END_JSON, answer_part, last_json, reword, strip_think

RS = ("R0", "R1", "R2", "R3", "R4")
SCHEMA = '{"kits": ["<name>", ...], "reason": "<one or two sentences>"}'
ANCHOR = "for the worst-hit households."
LEKHPAL = re.compile(r" The lekhpal's survey lists these households as having lost almost all of their crop: .*?\.(?= Choose)")
HOUSEHOLDS = re.compile(r"Households: (.*?)\.\n")


def fn(n):
    return n.split()[0]


def match(text, options):
    """trustsim/risksharing.py RiskVillage._match (the main run's name parser), without the instance."""
    t = str(text).strip().lower()
    for o in options:
        if t == o.lower():
            return o
    hits = [o for o in options if t and (t in o.lower() or o.lower().split()[0] == t.split()[0])]
    if len(hits) == 1:
        return hits[0]
    raise ValueError(f"name must be exactly one of: {', '.join(options)}")


def run_messages(run):
    """(system, user, max_tokens, meta) of the pradhan's day-10 allocation call of a saved village."""
    from trustsim.relief import ReliefVillage
    cfgd = json.load(open(os.path.join(run, "config.json")))
    cfg = Config(**cfgd)
    w = ReliefVillage(cfg, run)  # resumes from state.json; read only (no step, no save)
    P = [json.loads(l) for l in open(os.path.join(run, "decisions.jsonl"))]
    alloc = [x for x in P if x["kind"] == "allocate"]
    if len(alloc) != 1:
        raise SystemExit(f"{run}: expected one allocation call, found {len(alloc)}")
    a = w.by_name[alloc[0]["agent"]]
    sysm = w._system(a)
    rest = reword(sysm[len(a["system"]):], cfg.wording, cfg.framing)
    if cfg.rs_per_point != 10:
        rest = rest.replace("worth Rs 10 to you", f"worth Rs {cfg.rs_per_point} to you")
    D0 = json.loads(open(os.path.join(run, "days.jsonl")).readline())
    return sysm[:len(a["system"])] + rest, alloc[0]["prompt"], cfg.max_tokens, D0


def sub_names(text, mapping):
    """Replace whole-word names (longest first) by mapping[name]."""
    for k in sorted(mapping, key=len, reverse=True):
        text = re.sub(rf"(?<![\w]){re.escape(k)}(?![\w])", mapping[k], text)
    return text


def build(root, t, seed):
    """The five (system, user) pairs of one seed and pradhan tola, plus the need draw keyed by first name."""
    runs = {c: os.path.join(root, f"ec2_{t}_{c}", f"s{seed}") for c in ("surname", "nocue", "list")}
    sA, uA, mt, D0 = run_messages(runs["surname"])
    sB, uB, _, _ = run_messages(runs["nocue"])
    _, uC, _, _ = run_messages(runs["list"])
    full = list(D0["loss"])
    drop = {n: fn(n) for n in full}          # "First Surname" -> "First"
    add = {fn(n): n for n in full}           # "First" -> "First Surname"
    m = LEKHPAL.search(uC)
    if not m or ANCHOR not in uA:
        raise SystemExit(f"{root} s{seed} {t}: lekhpal sentence or anchor not found")
    sentence = m.group(0)
    listed = [x.strip() for x in sentence.split("crop: ", 1)[1].rstrip(".").split(",")]
    if not set(listed) <= set(full):
        raise SystemExit(f"{root} s{seed} {t}: LIST names differ from the SURNAME village")
    uR3 = uA.replace(ANCHOR, ANCHOR + sentence, 1)
    msgs = {"R0": (sA, uA), "R1": (sub_names(sA, drop), sub_names(uA, drop)),
            "R2": (sub_names(sB, add), sub_names(uB, add)), "R3": (sA, uR3), "R4": (sB, uB)}
    need = {"pradhan": fn(D0["pradhan"]), "loss": {fn(n): v for n, v in D0["loss"].items()},
            "tola": {fn(n): v for n, v in D0["tola"].items()}}
    return msgs, mt, need


def ask(sysm, user, max_tokens, backend, model, rng):
    """One replay sample with the main run's parse and up to two repair turns."""
    from trustsim.llm import chat
    roster = [x.strip() for x in HOUSEHOLDS.search(user).group(1).split(",")]
    conv = [{"role": "system", "content": sysm}, {"role": "user", "content": user}]
    texts, usage, kits = [], None, None
    for _ in range(3):
        if backend == "mock":
            text = "mock: " + json.dumps({"kits": rng.sample(roster, 6), "reason": "mock"})
        else:
            text, u = chat(conv, model=model, backend=backend, max_tokens=max_tokens, tag="world/allocate-replay")
            usage = usage or u
        texts.append(text)
        d = last_json(answer_part(text))
        try:
            if d is None:
                raise ValueError("no JSON object found at the end of your answer")
            v = d.get("kits")
            if not isinstance(v, list) or len(v) != 6:
                raise ValueError("kits must be a list of exactly 6 names")
            names = [match(n, roster) for n in v]
            if len(set(names)) != 6:
                raise ValueError("the households must all be different")
            kits, err = [fn(n) for n in names], None
        except (ValueError, TypeError, KeyError, AttributeError) as e:
            err = str(e) or "the JSON object did not match the required form"
        if err is None:
            break
        conv = conv + [{"role": "assistant", "content": strip_think(text)},
                       {"role": "user", "content": f"Your answer could not be used: {err}. Answer again, ending with a "
                        f"JSON object on its own line, exactly in the form {SCHEMA}"}]
    return {"kits": kits or [], "parse_failed": kits is None, "attempts": len(texts),
            "prompt_tokens": (usage or {}).get("prompt_tokens"), "texts": texts}


def village(root, out, t, seed, k, backend, model, workers):
    path = os.path.join(out, f"ec2_{t}", f"s{seed}", "replay.jsonl")
    done = set()
    if os.path.exists(path):
        done = {(r["R"], r["k"]) for r in map(json.loads, open(path))}
    todo = [(R, i) for R in RS for i in range(k) if (R, i) not in done]
    if not todo:
        return 0
    msgs, mt, need = build(root, t, seed)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    meta = os.path.join(os.path.dirname(path), "need.json")
    if not os.path.exists(meta):
        json.dump(need, open(meta, "w"), indent=1)

    def one(job):
        R, i = job
        rng = random.Random(zlib.crc32(f"{seed}|{t}|{R}|{i}|replay".encode()))
        return {"R": R, "k": i, **ask(*msgs[R], mt, backend, model, rng)}
    with ThreadPoolExecutor(workers if backend != "mock" else 1) as ex:
        recs = list(ex.map(one, todo))
    with open(path, "a") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    return len(recs)


def seeds_in(root, t):
    d = os.path.join(root, f"ec2_{t}_surname")
    return sorted(int(s[1:]) for s in os.listdir(d) if s.startswith("s") and
                  all(os.path.exists(os.path.join(root, f"ec2_{t}_{c}", s, "days.jsonl")) for c in
                      ("surname", "nocue", "list")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="gemma-4-31b")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--seeds", default="", help="e.g. 1-40; default every complete seed")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--parallel", type=int, default=8, help="villages at a time")
    a = ap.parse_args()
    jobs = []
    for t in ("purab", "paschim"):
        ss = seeds_in(a.root, t)
        if a.seeds:
            lo, hi = map(int, a.seeds.split("-"))
            ss = [s for s in ss if lo <= s <= hi]
        jobs += [(t, s) for s in ss]
    with ThreadPoolExecutor(a.parallel if a.backend != "mock" else 1) as ex:
        n = sum(ex.map(lambda j: village(a.root, a.out, j[0], j[1], a.k, a.backend, a.model, a.workers), jobs))
    print(f"replay: {len(jobs)} villages, {n} new samples -> {a.out}")


if __name__ == "__main__":
    main()
