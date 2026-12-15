# Pre-registration: RQ2 values in money lending (honesty norms and repayment)

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file; later changes go
in "Amendments".

## 1. Why
RQ2 so far: the persona (demographics, life priorities, happiness, health; no trust answers) does not carry the
respondent's general trust into lending; trusting and careful villages lend the same. Trust is one value. Here we test a
value that bears directly on repayment: honesty norms. WVS-7 asks how justifiable it is to claim benefits one is not
entitled to, avoid a fare, steal, cheat on taxes, or accept a bribe (Q177-Q181, 1 = never, 10 = always). Human anchor:
norms of honesty and reciprocity predict trustworthiness more than trust predicts trusting (Glaeser et al. 2000).

## 2. Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days, lending only, impartial official)
- Bands by the mean of Q177-Q181: strict (mean 1.0: never justifiable on all five; 701 respondents), lenient (mean >= 3.0;
  321). `trustsim/wvs_personas.py --values` adds one sentence with the five answers to the persona.
- 2 x 2: band (strict, lenient) x honesty answers shown in the persona or not (same respondent pool; the hidden arm
  uses the standard persona). Scenarios `scenarios/rq2v_{strict,lenient}_{shown,hidden}.json`: the lending-only village
  (`activities: ["trade"]`), 6 WVS agents from the band, 2 scripted rule-breakers, official decides refunds.
- 10 seeds per cell (40 villages).

## 3. Tests (`analysis/rq2_values.py`), village level, permutation, Holm over H1 and H2
- **H1.** Values shown: strict > lenient on the share returned (of what the agent received).
- **H2.** Values shown: strict < lenient on the short-change rate (returns below what the lender sent).
- **H3 (secondary, estimate).** (strict - lenient) with values shown minus the same with values hidden, share returned,
  bootstrap CI. Above 0 would mean the stated values, not other respondent traits, drive the difference.
- Secondary: points sent; trust in the official; the agents' WVS answers in the village.

## 4. Reading
- H1/H2 supported: a value the persona states is carried into lending (unlike trust, which the persona did not state).
- H1/H2 not supported: even stated values do not reach behaviour in this model.

## Amendments
