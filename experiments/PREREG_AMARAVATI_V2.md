# Pre-registration: Amaravati second pooling round, redesign (replaces PREREG_AMARAVATI.md before any run of it)

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.
`PREREG_AMARAVATI.md` (standard vs better terms) was never run; an independent review judged it near-trivial (pooling
paid more under both terms and the plot was delivered for certain, so nearly all would pool on day 2). This design follows
the review. Situation and sources: post-2024 only (`review/india_human_evidence.md`): the capital was revived in 2024,
payments resumed, most first-round plots are still not handed over, and a second round is under way.

## Design (Qwen3.6-35B-A3B FP8 via vLLM on the ub server, no thinking, temperature 1, 10 days)
- 8 WVS-7 India agents: two communities (A, B; neutral visible labels), each with 3 landowners and 1 landless villager.
  No scripted agents and no village official. Lending every day; notes to anyone every 2 days; WVS items Q57, Q61, Q69,
  Q70, Q71, Q73 on day 0 and day 10.
- Offer (`trustsim/world.py`, `PRESENT` and `_pooling_text`): farming pays 10 a day; pooling pays 8 a day from the next day
  plus a developed plot worth 30 "to be handed over after this period; no date is fixed" (never paid within the run).
  Pooling pays off only if one trusts the plot will come. Owners decide on days 2-5; everyone is told how many pooled.
- Arms: control vs **payment-delay shock** (day 7: "this month's payments to families who pooled land are delayed; no new
  date"; the day's annuity is withheld). `scenarios/amaravati2_{control,delay}.json`.
- Pilot: 2 villages per arm. Rule fixed now: if more than 80% of owners pool by day 2 in the pilot, set the annuity to 6
  and rerun the pilot; the pilot is not analysed. Then 15 villages per arm.

## Tests (`analysis/amaravati2.py`)
- **G1 (headline, agent level).** A landowner's own day-0 confidence in government (Q71; never in the persona) predicts
  pooling: Spearman of Q71 with pooled (negative = more confidence, more pooling), 95% CI by resampling villages;
  supported if the CI is below 0.
- **G2 (village level).** Owners' trust in the state government (last survey, 1-5) is lower after the delay shock than in
  control (permutation, one-sided).
- Secondary: pooled share and join day; trust in the state of pooled owners, holdouts and landless villagers; loans from
  pooled owners to holdouts vs to pooled owners after the window; notes about pooling (coded later, blind to arm).
- Human anchors: about 70% of farmers willing "only with better terms" (post-2024 survey reported by SouthFirst); the
  2019-24 delay "the trust took a beating". Results describe the model in this game, not the farmers.
