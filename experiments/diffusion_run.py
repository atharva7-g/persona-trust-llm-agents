"""Gossip-seeding study runner (experiments/DESIGN_GOSSIP_SEEDING.md): for one village seed, run the burn-in once (days
1..nominate_day, no news), then copy that checkpoint into one folder per arm and continue each arm with its seed rule,
so arms share personas, network and history (paired).
Usage: .venv/bin/python -m experiments.diffusion_run --scenario scenarios/gs_main.json --seed 1 --out results/world/gs_x \
       --arms random,gossip,elder,central --backend vllm --model gemma-4-31b"""
import argparse
import json
import os
import shutil

from trustsim.world import Config, World


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--arms", default="random,gossip,elder,central")
    ap.add_argument("--backend", default="mock")
    ap.add_argument("--model", default=None)
    ap.add_argument("--max-tokens", type=int, default=None)
    ap.add_argument("--parallel-arms", action="store_true", help="run the arms of this seed at the same time")
    a = ap.parse_args()
    cfg = json.load(open(a.scenario))
    cfg.pop("description", None)
    cfg.update({"seed": a.seed, "backend": a.backend, **({"model": a.model} if a.model else {}),
                **({"max_tokens": a.max_tokens} if a.max_tokens else {})})
    nd = cfg["diffusion"]["nominate_day"]
    base = os.path.join(a.out, "_burnin", f"s{a.seed}")
    w = World(Config(**{**cfg, "diffusion": {**cfg["diffusion"], "seed_rule": "none"}}), base)
    while w.day < nd:
        w.step()
    def one(arm):
        d = os.path.join(a.out, arm, f"s{a.seed}")
        if not os.path.exists(d):
            shutil.copytree(base, d)
            c = json.load(open(os.path.join(d, "config.json")))
            c["diffusion"]["seed_rule"] = arm
            json.dump(c, open(os.path.join(d, "config.json"), "w"), indent=1)
        World(Config(**{**cfg, "diffusion": {**cfg["diffusion"], "seed_rule": arm}}), d).run()
        print(arm, "done")
    arms = a.arms.split(",")
    if a.parallel_arms:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(len(arms)) as ex:
            list(ex.map(one, arms))
    else:
        for arm in arms:
            one(arm)


if __name__ == "__main__":
    main()
