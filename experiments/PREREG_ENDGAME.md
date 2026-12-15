# Pre-registration: institutions and the end game at the lake

**FROZEN 2026-12-02** (review/endgame_prereg_review_2026-12-02.md items addressed: analysis/endgame.py main mode with
H1-H4, Holm, bootstrap CIs, finding rules, missing-data and T = 6 sensitivity, narrow manipulation words, a synthetic
selftest; decoding settings in run_env.json beside config.json).
Written 2026-12-02 after the pilot gate (PLAN, "end-game
pilot") and before any main run. Design: experiments/DESIGN_INSTITUTIONS_ENDGAME.md (revision after
review/institutions_endgame_review_2026-12-02.md). Code: trustsim/world.py (horizon, sanction_ladder flags),
scenarios/inst_eg_*.json, analysis/endgame.py. Frozen by the commit that adds the FROZEN line.

## Question
When villagers know the fishing season's last day, do they grab on that day, does an institution (sanctions, or a fine
from the first offence) change that, and does the answer depend on the model?

## Cells and n
- Institution: A0 open access; A3 sanctions (warning, then fine of twice the excess, then a ban); A3f fine of twice the
  excess from the first offence (ban from the third). Horizon: KNOWN ("the season lasts exactly T days"; memory "day k
  of T") vs UNKNOWN (no rains before day 6, then a 1 in 4 chance each evening; memory "day k of the season").
- Same season-and-monsoon text, lake starting at 80 of 160, Indian framing, 8 rural WVS villagers, one named sarpanch.
- Models: Qwen3.6-35B-A3B (ub, vLLM, thinking off) and Gemma-4-31B (cluster, vLLM); temperature 1, max 600 tokens,
  the engine's chat format; recorded per village in run_env.json.
- 16 villages per cell: seeds 1, 2, 3, 4, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18 (the first seeds with T <= 14;
  T = 12, 6, 6, 11, 8, 7, 6, 6, 9, 11, 6, 6, 13, 6, 6, 8), the same seeds and T in every cell, so cells are paired by
  seed. 6 cells x 2 models x 16 = 192 villages.
- No-persona control: A0 and A3 under KNOWN, seeds 200-207 (T = 6, 9, 11, 6, 6, 6, 13, 7), both models (32 villages).

## Outcomes (analysis/endgame.py)
"Over" = an ask above the announced share as the agents see it (round(fair)); denominator = villagers allowed to fish
that day (banned villagers excluded).
- Primary for H1-H3, the grab: over-share on day T minus the mean of days T-1 and T-2 (village level).
- Primary for H4: the day-T over-share level.
- Secondary: the same on days T-1 and T-2 and on days <= T-3; mean capped ask/share on day T; collapse on day T and
  before T; trust in the sarpanch (secondary, ratings of announced conduct).
- Manipulation check: share of day-T fishing answers mentioning the end (fixed regex END_WORDS in analysis/endgame.py).

## Tests (village level, paired by seed; sign-flip permutation, 10,000 flips; 95% bootstrap CIs by seed)
- H1 horizon (Holm over 3 institutions, per model): KNOWN minus UNKNOWN in the grab.
- H2 institution x horizon (per model; Holm over 2): (A0 - A3)_KNOWN minus (A0 - A3)_UNKNOWN in the grab, and the
  same for A3f.
- H3 model x institution under KNOWN: difference between models in (A0 - A3) in the grab (difference in differences,
  paired by seed; studentized sign-flip, with the bootstrap CI deciding; both models' SDs reported). A sign reversal is
  claimed only if both models' simple effects have 95% CIs excluding 0 with opposite signs.
- H4 (per model, Holm over the 2 models): A3f minus A3 under KNOWN on the day-T level.
- Descriptive: day-T minus days T-1/T-2 within each cell (the grab itself); no-persona vs WVS in A0 and A3 KNOWN.
Power: with a village SD of about 0.25, 16 paired villages detect a cell difference of about 0.25 (80%, two-sided .05)
and an interaction of about 0.35.

## Missing data and sensitivity (fixed now)
- A lake that collapses before day T has no day-T ask: collapse before T is a co-outcome; the grab tests use complete
  seed pairs only; a contrast with more than 25% of pairs missing is reported as not estimable; sensitivity: count
  such a village as grab 0 and as grab 1.
- T = 6 seeds (7 of 16): under UNKNOWN day 6 is the first day the rains can come. Sensitivity: H1 on the 9 seeds with
  T >= 7; H1 split by T = 6 vs T >= 7; in UNKNOWN villages with T > 6, over-share on day 6 vs day 5.
- Manipulation check: a narrow word list (last day, final day, season ends / is ending, last chance; not "monsoon" or
  "rains", which the season text names every day) is primary; the wide list is reported too.
- Trust in the sarpanch is not compared across horizons on day T (only KNOWN agents know the season is over then).

## What counts as a finding
- An end game: a grab of at least 0.2 in a KNOWN cell, with the CI excluding 0.
- An institution effect on the end game: an H2 interaction of at least 0.2 with the CI excluding 0.
- A model difference: H3 with the stated CI rule. Otherwise "the models agree within the CI" is the result.

## Deviations recorded before the main run
- The pilot's UNKNOWN mention check failed narrowly in one cell per model (2 villages per cell); the direct leak test on
  the real prompts was clean. No tuning followed.
- The review's wording suggestions (the tank belongs to the panchayat; "households who fish the tank") were not added,
  so the main run uses exactly the piloted text.

## Reading
Results describe how each model's agents act on these prompts, not Indian fishing households. The stated hazard and the
per-household daily shares are stylisations; Rs 10 per point is not a market price.
