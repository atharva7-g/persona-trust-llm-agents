"""Run the persistent village (trustsim/world.py). Resumes from <out>/state.json.
Settings come from a scenario JSON file (scenarios/*.json); any CLI flag overrides it.
Usage: python -m experiments.world_run --out results/world/x --scenario scenarios/default.json --backend mock
"""
import argparse
import inspect
import json
import os
import time
from dataclasses import MISSING, fields

from trustsim.llm import chat, usage_summary
from trustsim.world import Config, World


def flag_type(f):
    if f.default is MISSING:  # list fields (cohorts, visible_traits): pass JSON
        return json.loads
    if isinstance(f.default, bool):
        return lambda v: str(v).lower() in ("1", "true", "yes")
    return type(f.default)


def run_env(out, cfg):
    """Decoding settings for this run (review/endgame_prereg_review_2026-12-02.md): written once to run_env.json beside
    config.json, which stays unchanged. Temperature is trustsim.llm.chat's default (the engine does not pass one)."""
    path = os.path.join(out, "run_env.json")
    if os.path.exists(path):
        return
    env = {"model": cfg.get("model"), "backend": cfg.get("backend"), "max_tokens": cfg.get("max_tokens"),
           "temperature": inspect.signature(chat).parameters["temperature"].default,
           "thinking_off (VLLM_NO_THINK)": os.environ.get("VLLM_NO_THINK") == "1",
           "vllm_url": os.environ.get("VLLM_URL"), "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    if cfg.get("backend") == "vllm":
        try:
            import requests
            base = os.environ.get("VLLM_URL", "http://localhost:8000")
            env["vllm_version"] = requests.get(base + "/version", timeout=5).json().get("version")
            env["served_models"] = [m["id"] for m in requests.get(base + "/v1/models", timeout=5).json()["data"]]
        except Exception as e:  # noqa: BLE001 - recording only
            env["vllm_version"] = f"unavailable ({type(e).__name__})"
    os.makedirs(out, exist_ok=True)
    json.dump(env, open(path, "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scenario", help="JSON file with any Config fields")
    for f in fields(Config):
        ap.add_argument("--" + f.name.replace("_", "-"), type=flag_type(f), default=None)
    a = vars(ap.parse_args())
    out, scen = a.pop("out"), a.pop("scenario")
    cfg = json.load(open(scen)) if scen else {}
    unknown = set(cfg) - {f.name for f in fields(Config)} - {"description"}
    if unknown:
        raise SystemExit(f"unknown scenario keys: {sorted(unknown)}")
    cfg.pop("description", None)
    cfg.update({k: v for k, v in a.items() if v is not None})
    run_env(out, {**{f.name: f.default for f in fields(Config) if f.default is not MISSING}, **cfg})
    if cfg.get("contagion"):
        from trustsim.contagion import ContagionVillage
        ContagionVillage(Config(**cfg), out).run()
    elif cfg.get("relief"):
        from trustsim.relief import ReliefVillage
        ReliefVillage(Config(**cfg), out).run()
    elif cfg.get("risk"):
        from trustsim.risksharing import RiskVillage
        RiskVillage(Config(**cfg), out).run()
    elif cfg.get("homophily"):
        from trustsim.homophily import HomophilyVillage
        HomophilyVillage(Config(**cfg), out).run()
    elif cfg.get("waiver"):
        from trustsim.waiver import WaiverVillage
        WaiverVillage(Config(**cfg), out).run()
    elif cfg.get("debts"):
        from trustsim.debts import DebtVillage
        DebtVillage(Config(**cfg), out).run()
    elif cfg.get("amaravati3"):
        from trustsim.amaravati3 import Amaravati3
        Amaravati3(Config(**cfg), out).run()
    else:
        World(Config(**cfg), out).run()
    print("usage (world/*):", usage_summary("world/"))


if __name__ == "__main__":
    main()
