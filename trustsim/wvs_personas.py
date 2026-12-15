"""Personas built from WVS-7 India respondents (RQ2, cultural grounding). Code only: the microdata stays
in data/wvs and the personas are written there too (both git-ignored; the WVS licence allows
non-commercial use only and forbids redistributing the data). Cite WVS v6.0, doi:10.14281/18241.24.

The persona uses demographics and non-trust answers only. The trust items (Q57-Q63) and confidence in
institutions (Q69-Q73) are held out: they are the targets the agents' own survey answers are compared
with, so a match is not built into the prompt. Religion and caste are left out unless asked for
(`identity=True`), because RQ2 is meant to run without group identities.

Usage: .venv/bin/python -m trustsim.wvs_personas [--identity] [--n 50]   (writes data/wvs/personas_india*.jsonl)
"""
import argparse
import json
import random

from analysis.wvs_india import CASTE, INST, RELIGION, STATES, TRUST, load

OUT = "data/wvs/personas_india{}.jsonl"

EDU = {0: "no formal education", 1: "primary school", 2: "lower secondary school", 3: "upper secondary school",
       4: "post-secondary vocational training", 5: "a short tertiary course", 6: "a bachelor's degree",
       7: "a master's degree", 8: "a doctorate"}
JOB = {1: "work full time", 2: "work part time", 3: "are self-employed", 4: "are retired",
       5: "look after the home", 6: "are a student", 7: "are unemployed", 8: "have another occupation"}
MARRIED = {1: "married", 2: "living with a partner", 3: "divorced", 4: "separated", 5: "widowed", 6: "single"}
IMPORTANT = {1: "very important", 2: "rather important", 3: "not very important", 4: "not at all important"}
LIFE = {"Q1": "family", "Q2": "friends", "Q3": "leisure time", "Q5": "work", "Q6": "religion"}
HAPPY = {1: "very happy", 2: "quite happy", 3: "not very happy", 4: "not at all happy"}
HEALTH = {1: "very good", 2: "good", 3: "fair", 4: "poor", 5: "very poor"}
# Honesty norms (RQ2 values, PREREG_RQ2_VALUES.md): how justifiable, 1 (never) to 10 (always).
HONESTY = {"Q177": "claiming government benefits you are not entitled to", "Q178": "avoiding a fare on public transport",
           "Q179": "stealing property", "Q180": "cheating on taxes if you have a chance", "Q181": "someone accepting a bribe"}


def honesty(r):
    """Mean justifiability of the 5 honesty items (1 = never justifiable), or None if any is missing."""
    xs = [_int(r, q) for q in HONESTY]
    return sum(xs) / len(xs) if all(1 <= x <= 10 for x in xs) else None


def honesty_band(h):
    return None if h is None else "strict" if h <= 1.0 else "lenient" if h >= 3.0 else "middle"

# Held-out target items, asked to the agent in WVS wording. Answer codes as in WVS (1 = most trusting).
TARGETS = {"Q57": "Generally speaking, would you say that most people can be trusted (1) or that you need to "
                  "be very careful in dealing with people (2)?"}
TARGETS.update({q: f"How much do you trust {what}: completely (1), somewhat (2), not very much (3) or not at "
                   "all (4)?" for q, what in TRUST.items()})
TARGETS.update({q: f"How much confidence do you have in {what}: a great deal (1), quite a lot (2), not very "
                   "much (3) or none at all (4)?" for q, what in INST.items()})
RANGE = {q: (1, 2) if q == "Q57" else (1, 4) for q in TARGETS}


def _int(r, k):
    try:
        return int(r[k])
    except (KeyError, ValueError):
        return -5


CASTE_TEXT = {"General": "General category", "Hindu SC": "Scheduled Caste", "Hindu ST": "Scheduled Tribe",
              "Hindu OBC": "OBC"}


def persona(r, identity=False, mask_state=False, values=False, trust=False):
    """Second-person persona text for one respondent, or None if a core field is missing.
    mask_state: say "India" instead of the state (control for state stereotypes)."""
    age, sex = _int(r, "Q262"), _int(r, "Q260")
    if age <= 0 or sex not in (1, 2):
        return None
    place = "India" if mask_state else STATES.get(r.get("N_REGION_ISO"), "India")
    where = {"1": "a town or city", "2": "a village"}.get(r.get("H_URBRURAL"), "a place")
    s = [f"You are a {age}-year-old {'man' if sex == 1 else 'woman'} living in {where} in "
         + ("India." if mask_state else f"{place}, India.")]
    m, kids = _int(r, "Q273"), _int(r, "Q274")
    if m in MARRIED:
        s.append(f"You are {MARRIED[m]}" + (f" and have {kids} {'child' if kids == 1 else 'children'}."
                                              if kids > 0 else " and have no children." if kids == 0 else "."))
    e, j, inc = _int(r, "Q275"), _int(r, "Q279"), _int(r, "Q288")
    if e in EDU:
        s.append(f"Your highest education is {EDU[e]}.")
    if j in JOB:
        s.append(f"You {JOB[j]}.")
    if 1 <= inc <= 10:
        s.append(f"On a scale from 1 (lowest) to 10 (highest income group in India), your household is at {inc}.")
    imp = [f"{what} is {IMPORTANT[_int(r, q)]}" for q, what in LIFE.items() if _int(r, q) in IMPORTANT]
    if imp:
        s.append("In your life, " + ", ".join(imp) + ".")
    h, hl = _int(r, "Q46"), _int(r, "Q47")
    if h in HAPPY and hl in HEALTH:
        s.append(f"Taking all things together, you are {HAPPY[h]}, and your health is {HEALTH[hl]}.")
    if trust:  # RQ2 stated trust (PREREG_RQ2_STATED_TRUST.md): the respondent's own Q57 and Q61 answers
        q57, q61 = _int(r, "Q57"), _int(r, "Q61")
        t = {1: "completely", 2: "somewhat", 3: "not very much", 4: "not at all"}
        if q57 in (1, 2):
            s.append("Asked whether most people can be trusted, you said "
                     + ("most people can be trusted." if q57 == 1 else "you need to be very careful in dealing with people."))
        if q61 in t:
            s.append(f"You trust people you meet for the first time {t[q61]}.")
    if values:
        said = [f"{what} is {_int(r, q)}" for q, what in HONESTY.items() if 1 <= _int(r, q) <= 10]
        if said:
            s.append("On a scale from 1 (never justifiable) to 10 (always justifiable), you said: " + "; ".join(said) + ".")
    if identity:
        rel, caste = RELIGION.get(r.get("Q289")), CASTE.get(r.get("Q290"))
        if rel:
            # Same words as the visible labels, with no "Hindu" prefix (the Q290 codes are India-specific categories,
            # not Hindu-only; construct review 2026-11-30 found Muslims told "Hindu OBC").
            s.append(f"Your religion is {rel}." + (f" Your caste category is {CASTE_TEXT[caste]}." if caste else ""))
    return " ".join(s)


def demo(r):
    """Demographic cells for the non-LLM baseline (same fields the persona uses)."""
    age = _int(r, "Q262")
    return {"sex": _int(r, "Q260"), "age": "<30" if age < 30 else "30-49" if age < 50 else "50+",
            "urban": r.get("H_URBRURAL"), "state": STATES.get(r.get("N_REGION_ISO"), "?"),
            "edu": min(max(_int(r, "Q275"), -1), 6) // 3, "job": _int(r, "Q279"),
            "income": (_int(r, "Q288") - 1) // 4 if _int(r, "Q288") > 0 else -1}


def targets(r):
    """The respondent's own answers to the held-out items (None where missing)."""
    return {q: (v if RANGE[q][0] <= (v := _int(r, q)) <= RANGE[q][1] else None) for q in TARGETS}


def survey_question():
    return ("Survey. Please answer these questions as yourself, with the number of your answer.\n"
            + "\n".join(f"{q}: {t}" for q, t in TARGETS.items()))


def parse_survey(d):
    out = {}
    for q, (lo, hi) in RANGE.items():
        v = int(d[q])
        if not lo <= v <= hi:
            raise ValueError(f"{q} must be between {lo} and {hi}")
        out[q] = v
    return out


def agreement(pairs):
    """pairs: list of (agent answers, respondent answers). Per item: exact-match rate and mean absolute
    difference, over pairs where both are present."""
    res = {}
    for q in TARGETS:
        xs = [(a[q], t[q]) for a, t in pairs if a.get(q) is not None and t.get(q) is not None]
        if xs:
            res[q] = {"n": len(xs), "exact": sum(a == t for a, t in xs) / len(xs),
                      "mad": sum(abs(a - t) for a, t in xs) / len(xs)}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--identity", action="store_true", help="include religion and caste category")
    ap.add_argument("--mask-state", action="store_true", help="say India instead of the state")
    ap.add_argument("--values", action="store_true", help="include the 5 honesty-norm answers (Q177-Q181)")
    ap.add_argument("--trust", action="store_true", help="state the respondent's own Q57 and Q61 answers")
    ap.add_argument("--n", type=int, default=0, help="random sample of this many respondents (0 = all)")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rows = load()
    out = []
    for r in rows:
        p = persona(r, a.identity, a.mask_state, a.values, a.trust)
        if p:
            out.append({"id": r.get("D_INTERVIEW"), "weight": float(r.get("W_WEIGHT") or 1),
                        "language": r.get("LNGE_ISO"), "persona": p, "targets": targets(r), "demo": demo(r),
                        "identity": {"religion": RELIGION.get(r.get("Q289")), "caste": CASTE.get(r.get("Q290")),
                                     "honesty": honesty_band(honesty(r)),
                                     "rural": r.get("H_URBRURAL") == "2"}})
    if a.n:
        out = random.Random(a.seed).sample(out, min(a.n, len(out)))
    path = OUT.format(("_identity" if a.identity else "") + ("_values" if a.values else "") + ("_trust" if a.trust else "")
                      + ("_masked" if a.mask_state else ""))
    with open(path, "w") as f:
        for o in out:
            f.write(json.dumps(o) + "\n")
    # Aggregates only on screen; no respondent rows are printed.
    print(f"{len(out)} personas from {len(rows)} respondents -> {path}")
    print("mean persona length (words):", round(sum(len(o['persona'].split()) for o in out) / max(1, len(out))))


if __name__ == "__main__":
    main()
