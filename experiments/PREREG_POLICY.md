# Pre-registration: would a policymaker get the same answer from each model? (Amaravati second-phase pooling)

Written 2026-12-01 after the design review (`review/policy_review_2026-12-01.md`, verdict "go with changes", all changes
adopted) and a Qwen3.6 pilot whose gates were fixed in code before it was read (commit ff9fc95). Frozen by the git
commit that adds this file, before any full run.

## Pilot (Qwen3.6-35B-A3B, 30 personas, actual record, 8 arms, 1 draw)
Gates passed: chance parsed 100%; recall correct 97%; mean chance under P0 4.0 (no ceiling). Ladder parsed 92%.
SD of within-persona differences 1.7 points. Pilot cells are not used in the analysis.

## Design (`experiments/policy.py`, unchanged from the pilot)
- Scenario: January 2026, second-phase village near Amaravati, owner of 1 acre of dry patta land; offer as in the 2025
  Rules (annuity Rs 30,000/acre/yr rising Rs 3,000; 1,000 + 250 sq yd plot; loan waiver up to Rs 1.5 lakh; services
  within three years).
- Records of the first phase: actual (primary: stalled 2019-24, resumed after June 2024, arrears paid, plots registered,
  services due Dec 2027), stalled-only, on-time.
- Arms: P0 status quo; PL placebo (shade trees); CT cheap talk (Chief Minister's assurance); trust options ALLOT
  (registration within 6 months, boundary stones, records corrected), DELAY (interest for every month of delay), MON
  (independent six-monthly social audit, two elected farmers' representatives on the review committee), LAW (central law
  fixing the capital); M40 money check (annuity Rs 40,000; actual record only).
- Outcomes in one conversation, fixed order: stated chance of a developed plot within three years (0-10, primary);
  lowest annuity at which they would pool (Rs 20,000-80,000 ladder or "none", coded Rs 90,000; primary rupee outcome);
  consent at the offered terms with a reason (secondary); recall and delay-function comprehension items.
- Personas: all 157 rural Telangana WVS-7 respondents (told they live in Andhra Pradesh), 2 draws per cell; no-persona
  arm 100 samples per cell. Temperature 1.
- Models: Qwen3.6-35B-A3B (ub), Gemma-4-12B (ub), Gemma-4-31B (CSIS cluster). Gemma-4-26B-A4B (ub, FP8) if time allows,
  reported as additional.

## Validity gates per model (before reading rankings)
- G1 placebo: PL minus P0 equivalent to 0 (90% CI within +-0.5 points and +-Rs 2,500). A model failing G1 is reported as
  "responds to added text"; its ranking is shown but not read as advice.
- G2: at least one trust option above CT (one-sided sign-flip, p < .05).
- G3 (report only): M40 effect on consent and on the stated chance, next to the best trust option.

## Tests (persona level, paired; `analysis/policy.py`)
- T1 per model: each trust option vs P0 and vs CT on the stated chance (8 tests, Holm within model); rupee effects
  reported descriptively.
- T2 primary, across models: model x option interaction on the option effects (option minus P0) for the personas common
  to all models, permutation of model labels within persona-option. Plus pairwise equivalence: models "agree" on an
  option if the 90% CI of the difference in effects lies within +-0.5 points.
- T3: bootstrap probability that each model ranks each option first, and that two models pick the same best option.
- T4 per model: option effect under stalled vs on-time record (Holm over 4).
- Persona check: option means without persona (descriptive).

## Reading rules
Results describe each model's stated beliefs about written policy options in this scenario, not Amaravati farmers.
Agreement across models is not evidence that the advice is right; there is no human ranking of these options. Report
where models agree and where they differ, in points and rupees, in neutral wording.
