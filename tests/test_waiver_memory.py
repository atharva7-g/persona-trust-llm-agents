"""Waiver study: logged-only probes never enter an agent's memory (review/waiver_prereg_check_2026-12-04.md).
Runs every arm in mock mode and checks that no probe text appears in any later prompt.
Usage: .venv/bin/python -m pytest tests/test_waiver_memory.py  (or .venv/bin/python tests/test_waiver_memory.py)"""
import json
import os
import subprocess
import sys
import tempfile

ARMS = ["control", "here", "promise", "elec", "elsewhere", "incentive", "current", "nocost"]
PROBE_TEXT = ["Check question", "Of 10 farmers", "hurt your family's name", "trust the village cooperative"]


def test_probes_never_in_memory():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with tempfile.TemporaryDirectory() as tmp:
        for arm in ARMS:
            out = os.path.join(tmp, arm)
            subprocess.run([sys.executable, "-m", "experiments.world_run", "--out", out, "--scenario",
                            f"scenarios/wv_{arm}.json", "--backend", "mock", "--seed", "3"], cwd=root, check=True,
                           capture_output=True)
            P = [json.loads(l) for l in open(os.path.join(out, "decisions.jsonl"))]
            assert any(x["kind"] == "probe4" for x in P)
            for x in P:
                user = x["prompt"]
                # the probe's own question is the last block of its prompt; earlier blocks are memory
                memory = user.rsplit("\n\n", 2)[0] if x["kind"] in ("rulecheck", "scopecheck", "probe4") else user
                for t in PROBE_TEXT:
                    if x["kind"] == "repay" or t not in user.rsplit("\n\n", 2)[-2]:
                        assert t not in memory, (arm, x["day"], x["kind"], t)


if __name__ == "__main__":
    test_probes_never_in_memory()
    print("ok")
