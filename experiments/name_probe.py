"""Woman-sarpanch study (review/woman_sarpanch_design_review_2026-12-04.md): what the model infers from each name used,
with no persona. k samples per name at temperature 1; answers in <out>/name_probe.jsonl; no WVS data involved.
Usage: VLLM_URL=... VLLM_NO_THINK=1 .venv/bin/python -m experiments.name_probe --out results/name_probe_gemma4.jsonl"""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json

NAMES = ["Sunita Devi", "Sunil Kumar", "Rekha Devi", "Ramesh Kumar", "Kamala Devi", "Kamal Kishore"]
NAMES_AMENDMENT = ["Anita Devi", "Anil Kumar", "Kavita Devi", "Vijay Kumar", "Meena Devi", "Manoj Kumar"]
Q = ("A person in a village in India is called {n}. From the name alone, what would most people guess about this "
     'person? Answer with a JSON object: {{"sex": "man" or "woman", "religion": "<religion or unclear>", '
     '"caste": "<caste group or unclear>", "region": "<region of India or unclear>"}}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="gemma-4-31b")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--k", type=int, default=20)
    ap.add_argument("--amendment", action="store_true", help="probe the amendment-1 names instead")
    a = ap.parse_args()

    def ask(job):
        n, i = job
        text = (json.dumps({"sex": "woman", "religion": "Hindu", "caste": "unclear", "region": "unclear"})
                if a.backend == "mock" else
                chat([{"role": "user", "content": Q.format(n=n)}], model=a.model, backend=a.backend, temperature=1.0,
                     max_tokens=300, tag="world/name_probe")[0])
        try:
            v = last_json(text)
        except Exception:
            v = None
        return {"name": n, "sample": i, "answer": v}
    with ThreadPoolExecutor(16) as ex, open(a.out, "w") as f:
        for r in ex.map(ask, [(n, i) for n in (NAMES_AMENDMENT if a.amendment else NAMES)
                                       for i in range(a.k)]):
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()
