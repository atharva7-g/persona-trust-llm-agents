# Pre-registration: RQ2 stage 2 pilot. Villages of agents built from WVS-7 India respondents, with an official

Written 2026-11-16, before any model run of these villages. Frozen by the git commit that adds this file; later
changes go in "Amendments". Scope: `experiments/SCOPE_RQ2_CULTURE.md`. Stage 1: `PREREG_RQ2_STAGE1.md` and
its results in PLAN.md. This is a pilot: it checks the machinery and gives effect sizes for the full stage 2.
Its tests are reported as exploratory.

## 1. Design
- Engine: `trustsim/world.py`; scenarios `scenarios/rq2s2_{impartial,partial,lax}.json`. As RQ1 (8 agents,
  10 days, trade with stranger refunds, lake with sanctions, two visible teams, every official decision
  announced), except the 6 persona agents are WVS personas (`trustsim/wvs_personas.py`; religion and caste left
  out). Per team: one respondent who said "most people can be trusted" (Q57 = 1) and two drawn at random.
  The same seed gives the same respondents in every arm.
- Arms: impartial, partial (favours Blue on odd seeds, Green on even seeds, as RQ1), lax official.
- WVS items inside the village, in WVS wording, before day 1 (day 0) and on day 10: Q57, Q58, Q60, Q61,
  Q69, Q70, Q71, Q73. The usual village survey (trust in people, rules, official) on days 2, 4, ..., 10.
- Model: Claude Haiku 4.5 (`claude-haiku-4-5-20251001`), temperature 1. Persona text goes to the Anthropic API
  (the user's decision, as in stage 1); WVS data files are not shared. Runs stay in `results/world/wvs_*`
  (git-ignored); only aggregates are committed.
- Size and budget: $15 of new spend (cap $19.95 total Anthropic spend). Seeds run in order, seed 1 in all
  three arms, then seed 2, and so on; the run stops when the next full seed (all three arms) would not fit in
  the budget, judged from the measured cost of the seeds already run. The stopping rule uses cost only,
  never results. Only seeds complete in all three arms are analysed.

## 2. Go rules (machinery)
- Under 2% of decisions fall back to a default after 3 tries.
- Every WVS agent gives parsable WVS answers on day 0 and day 10.
- Manipulation check: day-10 trust in the official, impartial minus partial, at least 0.5 (RQ1: 2.3).

## 3. Exploratory questions (`analysis/rq2_stage2.py`)
- **Replication.** Impartial > partial and impartial > lax on trust in the official (village level).
- **Say-do.** The agent's own day-0 answers vs its trading: Q57 vs points sent and share returned; Q61 vs
  points sent; mean of Q69-Q71 vs trust in the official and catch / fair share. Spearman, CI by resampling
  villages. Human anchors: Glaeser et al. 2000 (survey trust predicts returning more than sending);
  Johnson & Mislin 2012.
- **Change.** Day 0 to day 10 in the agents' own answers: does confidence in institutions (mean Q69-Q71) fall
  more under a partial or lax official than under an impartial one, while Q57 changes less? (Banerjee 2018.)
- **Grounding.** Only Q58, Q70 and Q73 passed the stage-1 rule, so the respondents' own answers are not used
  as predictors of behaviour except for these, and those links are reported as secondary.

## 4. Reporting
Aggregates only. Results are about this model in this game, not about people in India. Neutral wording for
differences from human findings.

## Amendments
