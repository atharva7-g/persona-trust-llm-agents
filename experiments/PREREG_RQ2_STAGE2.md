# Pre-registration: RQ2 stage 2 (full). Villages of agents built from WVS-7 India respondents, with an official

Written 2026-11-16, before any stage-2 result: the Haiku pilot (`PREREG_RQ2_STAGE2_PILOT.md`) had just started
and the Qwen runs had not. Frozen by the git commit that adds this file; later changes go in "Amendments".

## 1. Design
Same villages as the pilot (section 1 there): `scenarios/rq2s2_{impartial,partial,lax}.json`, 6 WVS agents
(per team one Q57 = 1 respondent and two at random) + 2 scripted rule-breakers, 10 days, WVS items Q57, Q58,
Q60, Q61, Q69, Q70, Q71, Q73 on day 0 and day 10. Partial favours Blue on odd seeds, Green on even seeds.
- Model: Qwen2.5-32B-Instruct (AWQ) on vLLM on a rented Colab GPU (no third-party model API), the model of
  the pre-registered stage 1 run, which runs first in the same session.
- Size: 3 arms × seeds 1-5 = 15 villages. All are run; none is dropped for its results.

## 2. Hypotheses (unit: the village; exact permutation tests on village means; Holm over H1-H3)
- **H1 (replication of RQ1).** Day-10 trust in the official (persona agents, 1-5): impartial > partial.
- **H2 (leniency, RQ1 H5).** Impartial > lax on the same measure.
- **H3 (change; Banerjee 2018).** Confidence in institutions falls more from day 0 to day 10 (mean of the
  agent's own Q69-Q71; positive change = less confidence) under a partial official than under an impartial one.
Secondary, no correction: H3 for lax vs impartial; Q57 change by arm (expected to change less than Q69-Q71);
general trust (village survey) impartial > partial.

## 3. Say-do (within agent, pooled over villages, Spearman with a 95% CI from resampling villages)
- The agent's own day-0 Q57 vs points sent and vs share returned. Human anchors: survey trust predicts
  returning more than sending (Glaeser et al. 2000); it predicts sending across countries (Johnson & Mislin 2012).
- Day-0 Q61 (people met for the first time) vs points sent.
- Day-0 mean Q69-Q71 vs trust in the official on day 10, and vs catch / fair share.
- The respondents' own answers are used as predictors only for the items that pass the stage-1 rule for
  Qwen2.5-32B (rho CI above 0); reported as secondary.

## 4. Reporting
Aggregates only (WVS licence); runs stay in `results/world/wvs_*` (git-ignored). Results are about this
model in this game, not about people in India; "8 Indian states". Neutral wording. The Haiku pilot is
reported beside this, as a second model, not pooled.

## Amendments

### Amendment (2026-11-30): citation correction only
H3 cites "Banerjee 2018" for "confidence in institutions falls under a bad official while generalized trust holds". On
reading the paper in full (Ritwik Banerjee 2016, J. Public Economics 137: 14-27), it shows that being asked for a bribe
lowers trust in an unrelated stranger; it has no institutional-confidence measure. No source was found for the claim as
written. The test H3 is unchanged; only its human anchor is withdrawn (see `review/india_human_evidence.md`).
