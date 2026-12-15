# Pre-registration: RQ1 impunity under a partial official (re-analysis of existing villages)

Written 2026-11-29, before this analysis was run on any data. Frozen by the git commit that adds this file.

## Question
A partial official lets one team off lake sanctions. Does the favoured team exploit its impunity, catching more relative
to the fair share than the other team? Human anchor: selective enforcement invites rule-breaking by those exempt
(Rothstein 2011; Fisman & Miguel 2007 on impunity and violations).

## Data
Existing 10-day villages with a partial official: Nemotron story personas (`r1_full_ultra/partial`, 5), Haiku survey
personas (`wvs_pilot_haiku/partial`, 5), Qwen survey personas (`wvs_qwen_all/partial`, 15), Qwen no persona
(`wvs_qwen_ctrl/plain_partial`, 10), Qwen new wording and record (`wvs_qwen_wording/partial`, `wvs_qwen_digest/partial`,
10 each). Persona agents only. Comparison arm: the impartial villages of the same datasets.

## Measure and test (`analysis/rq1_impunity.py`)
- Per village: mean catch / fair share of favoured-team persona agents minus that of the other team, over fishing days
  after the first (impunity becomes visible from the first announced decision).
- **I1.** Partial villages: the favoured-minus-other gap > 0 (sign-flip over villages), per dataset and pooled over the
  Qwen datasets. Secondary: the same gap in impartial villages (the team that would be favoured, by seed parity) as a
  placebo; Holm not applied (descriptive per dataset).
