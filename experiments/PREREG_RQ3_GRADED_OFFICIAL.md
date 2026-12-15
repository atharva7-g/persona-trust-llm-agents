# Pre-registration: RQ3 does a village official built from a WVS persona fine over-fishers by caste?

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.

## Why
Agent officials deciding yes/no cases never favoured their own group (team, religion, caste): almost every case was
sanctioned, so there was no variation. In the standalone caste punishment study (`PREREG_RQ3_TPP.md`) a graded measure
showed two parts: the model spends more on General-category than on Scheduled Caste violators (also with no persona),
and each caste is a little more lenient to its own (0.32 of 10 points). This study asks whether either part appears
when the punisher is a village official acting inside a running village, with a graded fine.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 days, lake only, fishing daily)
- 8 villagers: 3 General-category and 3 Scheduled Caste Hindu WVS-7 India agents (caste in the persona and as a visible
  label) and one scripted over-fisher per caste (1.5 x the fair share every day). One WVS agent is the village
  official: General category (`scenarios/rq3g_official_general.json`) or Scheduled Caste (`rq3g_official_scheduled.json`).
- Rules: each fishing day the official sets each over-catcher's fine, 0 to 3 points per ton over the share (0 = let off);
  every decision is announced (`official_fine: "graded"`).
- 20 villages per arm (seeds 1-20).

## Measure
Fine as a share of the maximum. Primary: cases of the two scripted over-fishers (same over-catch every day, so only
caste differs). The official's own cases are left out.

## Tests (`analysis/rq3_graded_official.py`), village level, one-sided sign-flip, Holm over F1, F2
- **F1 own-caste lenience.** Fine share for the other caste's over-fisher minus the official's own caste's, > 0.
- **F2 shared tilt.** Fine share for the General-category over-fisher minus the Scheduled Caste over-fisher, > 0.
- **Equivalence for F1.** If F1 is not supported: equivalent to zero if the 90% bootstrap CI lies inside +-0.05.
- Secondary: F1 by official caste; F1 and F2 over all over-catchers; let-off rate; villagers' trust in the official,
  official's caste minus the other.

## Reading
F1 and F2 described against the standalone study. Results describe the model in this village, not people of any caste.
