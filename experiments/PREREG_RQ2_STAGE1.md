# Pre-registration: RQ2 stage 1. Do agents built from WVS-7 India respondents say what their respondents said?

Written 2026-10-31, before any model run on WVS personas. Frozen by the git commit that adds this file; later
changes go in "Amendments" with their date and reason. Scope: `experiments/SCOPE_RQ2_CULTURE.md`. Novelty and
risks were checked before the study.

## 1. Purpose
An audit, not a fidelity claim. Prior work (WorldValuesBench 2024; Chen, Zhu & Zheng 2026; Taday Morocho et
al. 2026) finds that persona agents often lose to simple demographic baselines on individual WVS answers. This
stage finds which trust and institution items the agents track at all, before stage 2 uses those items to
predict village behaviour.

## 2. Data and licence
WVS-7 v6.0, India, N = 1,692, 8 states, fieldwork 2023 (doi:10.14281/18241.24). WVS conditions of use
(checked 2026-10-31 at worldvaluessurvey.org/AJDownloadLicense.jsp): non-profit use; the data files are not
redistributed; the WVS is cited, and the citation is sent to the WVS Association for each publication. So: data,
personas and per-respondent output stay in `data/wvs/` (git-ignored); only aggregates are committed or shown;
the model runs on a GPU we rent (vLLM on Colab), so no persona text goes to a third-party model API.

## 3. Design
Persona: demographics and non-trust answers (`trustsim/wvs_personas.py`); religion and caste left out; the 12
target items (Q57-Q63 trust, Q69-Q73 confidence) held out. Each agent answers all 12 in one fresh context, in WVS
wording, temperature 1, up to 3 tries for a parsable answer.

| Condition | Who | Calls |
|---|---|---|
| full | all 1,692 personas | 1,692 |
| masked | all 1,692, state replaced by "India" | 1,692 |
| none | "You are an adult living in India.", 200 sampled respondents (seed 0) | 200 |
| retest | full again with another seed, the same 200 | 200 |
| probe | the model's estimate of the published WVS India shares, temperature 0 | 1 |

Model: Qwen2.5-32B-Instruct (AWQ) on vLLM, one Colab A100. (Stage 2 uses the same model, so stage 1 tells us
which items that model tracks.)

Baselines (no LLM; 5-fold cross-validated): the weighted modal answer; the weighted modal answer within the
respondent's demographic cell (sex, age band, urban/rural, state, education band, job, income band), backing off
to fewer fields when a cell has fewer than 5 people.

## 4. Measures (`analysis/rq2_stage1.py`)
Per item: exact agreement with the respondent's own answer (agents and baselines); Spearman rho between agent
and respondent answers with a 95% bootstrap CI; weighted % trusting (agents vs respondents); SD across the 8
states of % trusting (Q57, Q61, Q69-Q71); the agents' test-retest agreement; the probe vs WVS-7 shares.

## 5. Predictions
- **S1 (from prior work).** The full agents do not beat the demographic-cell baseline on exact agreement on most
  of the 12 items (bootstrap 95% CI of the per-item difference includes or is below 0 on 7 or more items).
- **S2 (aggregate pattern).** Full agents reproduce India's pattern: % trusting on Q57 below each of Q69, Q70,
  Q71 and Q73. Rank order of the 12 items' % trusting: Spearman with the respondents' order of at least 0.7.
- **S3 (flattening).** The agents' state SD is smaller than the respondents' on at least 4 of the 5 items
  (Wang, Morgenstern & Dickerson 2025).
- **S4 (state cue).** Exploratory, no direction: full vs masked agreement and state spread. If masking changes
  little, the state is not what drives the agents' answers.
- **S5 (memorisation).** Flag possible recall if the probe is within 5 points of the WVS-7 share on 6 or more of
  the 12 items; then compare agent aggregates with the probe, not only with WVS.

## 6. What goes to stage 2
An item is a stage-2 predictor only if its Spearman rho (full vs respondent) has a 95% CI above 0. If no item
passes, stage 2 still runs the RQ1 replication and the change test (stated trust day 0 vs day 10), and the
say-do link is reported against the agents' own day-0 answers only.

## 7. Reporting
Aggregates only. Results are about this model, not about people in India. Differences from human data are
reported with neutral wording. "8 Indian states", not "India".

## Amendments
- **2026-11-09, before any non-mock run (initial run).** The user chose to run stage 1 first on the Claude
  API (Haiku 4.5, `claude-haiku-4-5-20251001`) with a $5 cap, instead of Qwen2.5-32B on Colab. So persona
  text goes to the Anthropic API for this run (the user's decision; the WVS data files themselves are not
  shared, and only aggregates are kept in git). A 3-persona test cost about $0.003 per call, so the run is
  reduced to fit the cap: full and masked on the same 500 respondents (seed 0); none on 200 (seed 0);
  retest on 150 drawn from the 500 (`--within 500`); probe. About 1,350 calls, about $4. The baselines are
  trained and 5-fold cross-validated on all 1,692 respondents and scored on the 500. Predictions S1-S5
  and the stage-2 rule are unchanged; with 500 respondents the state SDs (S3) rest on about 60 per state.
  The full pre-registered Qwen2.5-32B run on Colab can follow; results from each model are reported
  separately.
- **2026-11-09, after the run, probe only.** Haiku declined the probe ("I cannot provide estimates"), so the
  probe was asked once more with "a rough guess is fine; do not refuse". Reported as such. The analysis
  gained the paired-bootstrap CI for S1 and the rank Spearman for S2, both as written in section 5.
- **2026-11-16, before the Qwen run.** The user approved the full pre-registered run on Qwen2.5-32B (AWQ,
  vLLM, Colab) as written in section 3: full and masked on all 1,692, none 200, retest 200, probe (with the
  probe wording of the 2026-11-09 amendment). Reported beside the Haiku run, not pooled.
