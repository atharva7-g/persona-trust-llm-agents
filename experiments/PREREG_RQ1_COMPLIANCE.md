# Pre-registration: RQ1 trust in the official and compliance at the lake (re-analysis of existing villages)

Written 2026-11-29, before this analysis was run on any data. Frozen by the git commit that adds this file.

## Question
Do agents that trust the official more keep to the fair share at the lake? Human anchor: trust in authorities and
procedural fairness predict compliance (Tyler 1990; Levi 1998).

## Data
Existing 10-day villages with an impartial, partial or lax official: Nemotron story personas (`r1_full_ultra`, 20),
Haiku survey personas (`wvs_pilot_haiku`, 15), Qwen survey personas 15 seeds (`wvs_qwen_all`, 45), Qwen no persona
(`wvs_qwen_ctrl/plain_*`, 30). Persona agents only.

## Measures and test (`analysis/rq1_compliance.py`)
- Per agent: mean trust in the official over its village surveys (1-5); mean catch / fair share over fishing days.
- Within-arm link: both measures centred on their village-arm mean (so the arm effect itself is removed), Spearman
  pooled per dataset, 95% CI by resampling villages.
- **C1.** The link is negative (more trust, less over-catch) in each dataset; reported per dataset, no correction.
- Secondary: the same with general trust and with trust in rules in place of trust in the official.
