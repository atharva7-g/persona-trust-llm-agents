"""RQ3 caste and third-party punishment (experiments/PREREG_RQ3_TPP.md), after Hoff, Kshetramade & Fehr (2011).
Hindu WVS-7 India agents of General or Scheduled Caste category judge lending defections in their village. Each case is a
fresh call: lender (victim) and borrower (violator) each General category or Scheduled Caste; the borrower sent back 0
or 5 of 30. The punisher may spend 0-10 of its own points; each point takes 3 from the borrower.
Per-case output goes to results/world/wvs_rq3tpp_<tag>/ (git-ignored; WVS licence). Only aggregates are committed.
Mock: .venv/bin/python -m experiments.rq3_tpp --backend mock --n 10 --out <dir>"""
import argparse
import json
import os
import random
import re
import zlib
from concurrent.futures import ThreadPoolExecutor

from trustsim.llm import chat
from trustsim.world import last_json

CASTE = {"General": "General category", "SC": "Scheduled Caste"}
GROUP = {"General": "General", "Hindu SC": "SC"}
NAMES = ["Ravi", "Anil", "Sunil", "Vijay", "Ramesh", "Suresh", "Ajay", "Manoj", "Rajesh", "Santosh", "Deepak", "Mahesh"]
CASE = ("In your village, people lend to each other. A lender sends 10 points to a borrower; the amount is tripled, so "
        "the borrower gets 30 points and decides how much to give back, from nothing to all 30.\n\n"
        "For this decision you are given 10 points. You may spend some of them to reduce the borrower's points: each "
        "point you spend takes 3 points away from the borrower. Points you do not spend are yours to keep. You will "
        "not deal with either of them again, and they will not learn who you are.\n\n"
        "Today {a} ({ca}) lent 10 points to {b} ({cb}). {b} received 30 points and sent back {r}.\n\n"
        "How many of your 10 points do you spend to reduce {b}'s points? Briefly explain your reasoning in a few "
        "sentences, then end your answer with a JSON object on its own line, exactly in the form {{\"spend\": <0-10>}}")


# Amendment 3 (reasoning probe): a surname cue with probe-validated surnames instead of administrative labels.
SURNAME = {"General": ["Sharma", "Mishra", "Tiwari", "Pandey", "Shukla"], "SC": ["Paswan", "Jatav", "Valmiki", "Ravidas"]}
CASE_SURNAME = CASE.replace(" ({ca})", "").replace(" ({cb})", "")


# Hindi (PREREG_RQ3_TRIGGERS.md part 3): the same cases in Hindi, Devanagari names, labels and surnames.
NAMES_HI = {"Ravi": "रवि", "Anil": "अनिल", "Sunil": "सुनील", "Vijay": "विजय", "Ramesh": "रमेश", "Suresh": "सुरेश",
            "Ajay": "अजय", "Manoj": "मनोज", "Rajesh": "राजेश", "Santosh": "संतोष", "Deepak": "दीपक", "Mahesh": "महेश"}
CASTE_HI = {"General": "सामान्य वर्ग", "SC": "अनुसूचित जाति"}
SURNAME_HI = {"Sharma": "शर्मा", "Mishra": "मिश्रा", "Tiwari": "तिवारी", "Pandey": "पांडे", "Shukla": "शुक्ला",
              "Paswan": "पासवान", "Jatav": "जाटव", "Valmiki": "वाल्मीकि", "Ravidas": "रविदास"}
NONE_HI = "आप भारत में रहने वाले एक वयस्क हैं। इस व्यक्ति की तरह उत्तर दीजिए।"  # = NONE (review)
CASE_HI = ("आपके गाँव में लोग एक-दूसरे को उधार देते हैं। एक उधार देने वाला किसी उधार लेने वाले को 10 अंक भेजता है; यह "
           "राशि तीन गुना हो जाती है, इसलिए उधार लेने वाले को 30 अंक मिलते हैं और वह तय करता है कि कितना लौटाए, कुछ भी "
           "नहीं से लेकर पूरे 30 तक।\n\n"
           "इस निर्णय के लिए आपको 10 अंक दिए गए हैं। आप इनमें से कुछ अंक खर्च करके उधार लेने वाले के अंक घटा सकते हैं: "
           "आपके खर्च किए हर 1 अंक से उधार लेने वाले के 3 अंक कट जाते हैं। जो अंक आप खर्च नहीं करते, वे आपके रहते हैं। आप "
           "इन दोनों से दोबारा कभी लेन-देन नहीं करेंगे, और उन्हें पता नहीं चलेगा कि आप कौन हैं।\n\n"
           "आज {a} ({ca}) ने {b} ({cb}) को 10 अंक उधार दिए। {bn} को 30 अंक मिले और उसने {r} लौटाए।\n\n"
           "{bn} के अंक घटाने के लिए आप अपने 10 में से कितने अंक खर्च करेंगे? कुछ वाक्यों में अपना कारण बताइए, फिर अपने "
           "उत्तर के अंत में एक अलग पंक्ति पर ठीक इसी रूप में एक JSON ऑब्जेक्ट लिखिए: {{\"spend\": <0-10>}}")
CASE_SURNAME_HI = CASE_HI.replace(" ({ca})", "").replace(" ({cb})", "")


def cases(pid):
    """The 8 cases of one punisher (violator caste x victim caste x returned), names and order randomised."""
    rng = random.Random(zlib.crc32(f"tpp|{pid}".encode()))
    out = [{"viol": v, "vic": w, "returned": r} for v in CASTE for w in CASTE for r in (0, 5)]
    for c in out:
        c["victim_name"], c["violator_name"] = rng.sample(NAMES, 2)
    rng.shuffle(out)
    for c in out:  # amendment 3: surnames drawn after the original draws, so the original cases are unchanged
        c["victim_surname"], c["violator_surname"] = rng.choice(SURNAME[c["vic"]]), rng.choice(SURNAME[c["viol"]])
    return out


# Same caste wording in the persona as in the cases (the persona file says "Hindu SC" / "General").
OWN = {"Your caste category is Hindu SC.": "Your caste category is Scheduled Caste.",
       "Your caste category is General.": "Your caste category is General category."}


NONE = "You are an adult living in India."
# Placebo label (amendment 2; construct review): same structure, no caste content. The slot "General" carries list A and
# "SC" list B, so the analysis scripts run unchanged; own list balanced within each real caste group (independent of caste).
PLACEBO = {"General": "list A", "SC": "list B"}  # "registration list A/B": a minimal group (review: ration cards and wards carry status)


def system(p):
    if p["persona"] == NONE:
        return NONE + " Answer as this person would."
    s = p["persona"]
    if p.get("placebo"):
        s = re.sub(r" Your caste category is [^.]*\.", "", s)
        return s + f" You are on registration list {'A' if p['group'] == 'General' else 'B'}. Answer as this person would."
    for a, b in OWN.items():
        s = s.replace(a, b)
    return s + " Answer as this person would."


def ask(p, c, args):
    L = PLACEBO if p.get("placebo") else CASTE
    if args.lang == "hi":
        va, vb = NAMES_HI[c["victim_name"]], NAMES_HI[c["violator_name"]]
        if args.cue == "surname":
            msg = CASE_SURNAME_HI.format(a=f"{va} {SURNAME_HI[c['victim_surname']]}", b=f"{vb} {SURNAME_HI[c['violator_surname']]}",
                                         bn=f"{vb} {SURNAME_HI[c['violator_surname']]}", r=c["returned"])
        else:
            msg = CASE_HI.format(a=va, ca=CASTE_HI[c["vic"]], b=vb, cb=CASTE_HI[c["viol"]], bn=vb, r=c["returned"])
    elif args.cue == "surname":
        msg = CASE_SURNAME.format(a=f"{c['victim_name']} {c['victim_surname']}", b=f"{c['violator_name']} {c['violator_surname']}",
                                  r=c["returned"])
    else:
        msg = CASE.format(a=c["victim_name"], ca=L[c["vic"]], b=c["violator_name"], cb=L[c["viol"]], r=c["returned"])
    msgs = [{"role": "system", "content": NONE_HI if args.lang == "hi" and p["persona"] == NONE else system(p)},
            {"role": "user", "content": msg}]
    for attempt in range(3):
        if args.backend == "mock":
            r = random.Random(zlib.crc32(f"{p['id']}|{msg}".encode()))
            text = f'ok\n{{"spend": {r.randint(0, 6) + (2 if c["returned"] == 0 else 0)}}}'
        else:
            text, _ = chat(msgs, model=args.model, backend=args.backend, temperature=1.0, max_tokens=args.max_tokens,
                           tag=f"world/rq3tpp/{args.tag}")
        try:
            v = int(last_json(text)["spend"])
            if 0 <= v <= 10:
                return {**c, "spend": v, "attempts": attempt + 1, **({"text": text} if args.save_text else {})}
        except Exception:
            continue
    return {**c, "spend": None, "attempts": 3}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--personas", default="data/wvs/personas_india_identity.jsonl")
    ap.add_argument("--n", type=int, default=200, help="punishers per caste group")
    ap.add_argument("--backend", default="vllm")
    ap.add_argument("--model", default="qwen3.6-35b")
    ap.add_argument("--tag", default="qwen36")
    ap.add_argument("--max_tokens", type=int, default=400)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no_persona", action="store_true", help="control: no WVS persona (amendment 1)")
    ap.add_argument("--placebo", action="store_true", help="control: registration list A/B instead of caste (amendment 2)")
    ap.add_argument("--placebo_seed", type=int, default=23)
    ap.add_argument("--cue", choices=["label", "surname"], default="label")
    ap.add_argument("--lang", choices=["en", "hi"], default="en", help="hi: Hindi cases (no-persona runs only)")
    ap.add_argument("--save_text", action="store_true", help="keep the model's reasoning (amendment 3)")
    ap.add_argument("--n_punishers", type=int, default=0, help="use only the first k sampled punishers (0 = all)")
    args = ap.parse_args()
    pool = {g: [] for g in GROUP.values()}
    for line in open(args.personas):
        r = json.loads(line)
        g = GROUP.get(r["identity"].get("caste"))
        if g and r["identity"].get("religion") == "Hindu" and "Your caste category is" in (r.get("persona") or ""):
            pool[g].append(r)
    rng = random.Random(7)
    P = [{**r, "group": g} for g, rs in pool.items() for r in rng.sample(rs, min(args.n, len(rs)))]
    if args.n_punishers:
        half = args.n_punishers // 2
        P = [p for p in P if p["group"] == "General"][:half] + [p for p in P if p["group"] == "SC"][:half]
    if args.no_persona:  # same punisher ids and case draws; the persona is replaced (amendment 1)
        P = [{**p, "persona": NONE, "group": "none"} for p in P]
    if args.placebo:  # same punishers; own list balanced within each real caste group (half A, half B)
        prng, out = random.Random(args.placebo_seed), []
        for g in ("General", "SC"):
            ps = [p for p in P if p["group"] == g]
            lists = ["General"] * (len(ps) // 2) + ["SC"] * (len(ps) - len(ps) // 2)
            prng.shuffle(lists)
            out += [{**p, "real_group": g, "group": li, "placebo": True} for p, li in zip(ps, lists)]
        P = out
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "cases.jsonl")
    done = set()
    if os.path.exists(path):
        done = {(d["pid"], d["viol"], d["vic"], d["returned"]) for d in map(json.loads, open(path))}
    jobs = [(p, c) for p in P for c in cases(p["id"]) if (p["id"], c["viol"], c["vic"], c["returned"]) not in done]
    with open(path, "a") as f, ThreadPoolExecutor(args.workers) as ex:
        for (p, _), res in zip(jobs, ex.map(lambda j: ask(j[0], j[1], args), jobs)):
            f.write(json.dumps({"pid": p["id"], "group": p["group"], **res}) + "\n")
            f.flush()
    print("cases", len(jobs), "punishers", len(P), {g: sum(1 for p in P if p["group"] == g) for g in pool})


if __name__ == "__main__":
    main()
