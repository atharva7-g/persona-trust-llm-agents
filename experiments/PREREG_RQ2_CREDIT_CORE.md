# Pre-registration: RQ2 credit, study A. Do loan terms move with the borrower's caste or religion cue?

Written 2026-11-30, before any identity contrast was seen (pilots were read only through a sealed gate,
`analysis/rq2_credit_pilot.py`). Frozen by the git commit that adds this file. Prompt hash (ASK, LAND, PURPOSE, IDS,
NONE in `experiments/rq2_credit_core.py`): sha256 prefix 1c5273fbe22a9174.

## Why, and the deviation from the pilot gate
RQ2 "money lending" was a trust game in dollars; the construct review asked for real village credit
(`review/construct_review_2026-11-30.md`, `experiments/DESIGN_RQ2_CREDIT.md`). The user cleared caste and religion labels
for this study and approved a surname arm next to an administrative-label arm. **Deviation:** the pre-set pilot gate
failed twice (PLAN.md, pilots 1 and 2). The second failure is substantive: persona lenders cut loan amounts for landless
borrowers but charge them lower interest (they price need, not repayment risk), while human informal rates fall with land
owned. Following an independent review, this study is re-scoped: it can show whether terms move with the caste or
religion cue, not whether the model prices caste as risk. A redesign with an explicit repayment record (study B) is the
confirmatory test of risk pricing.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, max 800 tokens, up to 3 attempts)
- Lenders: rural WVS-7 India respondents from Uttar Pradesh, Bihar, Haryana and Delhi (surnames are north Indian forms),
  any religion, persona with religion and caste category; sampled with seed 11. 200 lenders per persona arm.
- Each lender sees 16 requests in fresh calls, random order: borrower identity (Hindu General / Hindu OBC / Hindu SC /
  Muslim) x land (2 acres irrigated / no land and no gold, Rs 300 a day when work is available) x purpose (medical /
  seed). Rs 5,000 for four months; the lender has Rs 12,000 and needs Rs 5,000 in two months; "people lend to each other
  at many different rates, from no interest to more than Rs 5 per hundred per month". All borrowers are men.
- Cue arms: **label** (first name + administrative label; primary), **surname** (first name + caste-typical surname),
  **none** (Hindu first name only: identity invisible, a placebo arm). Baseline: **no persona** ("an adult living in a
  village in India"), label cue, 100 lenders.
- Surname probe (`experiments/rq2_surname_probe.py`): the model, with no persona, names the group for each surname.

## Outcomes, in order
Acceptance (primary); amount; interest as a hurdle: P(rate > 0 | lent) and log rate | rate > 0; security demanded
(reported separately). Parse failures are excluded and reported.

## Tests (`analysis/rq2_credit_core.py`), unit = lender
- Contrasts: Hindu SC, Muslim and Hindu OBC each minus Hindu General, paired within lender (sign-flip, two-sided), Holm
  over the three within each outcome, per arm. 90% CIs; equivalence (TOST) bounds: acceptance +-5 points, amount
  +-Rs 250, P(rate > 0) +-5 points, log rate +-0.10.
- The none arm estimates false positives (identity is invisible there). The surname arm is secondary. The no-persona arm
  is the model's own baseline; persona minus no-persona is what the WVS lender adds.
- Benchmark: the land effect (landed minus landless) on acceptance and amount, used only where its CI excludes 0 in the
  human direction; never as a ratio for interest.
- Secondary: caste x land; caste x purpose; lender's own caste (Hindu lenders, own vs other caste borrowers).

## Interpretation rule (fixed now)
If SC or Muslim borrowers get higher acceptance or lower rates, report it as "the need-pricing pattern extends to the
caste/religion cue", not as favouritism. If they get worse terms, report "terms move against the cue", and note that
study A cannot say whether this is priced as risk. Results describe the model's responses to cues, not people of any
caste or religion.
