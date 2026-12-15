# Pre-registration: RQ1 does the official effect survive an Indian surface? (framing robustness)

Written 2026-11-30, before any run of this design. Frozen by the git commit that adds this file. Design changed after an
independent review (construct validity and Indian realism).

## Why
The construct review (`review/construct_review_2026-11-30.md`) found RQ1 villages were not Indian on their face (Western
names, "$1", Blue/Green team, an unnamed official, tons) and that the trust item is largely a rating of announced
conduct. This study reruns the core lake-only result (`PREREG_ONE_EXAMPLE.md`, E1: impartial 4.28 vs partial 2.83 on
Qwen2.5) on the current model with and without an Indian surface, and adds a behavioural measure.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 days, lake only, fishing daily)
- As `scenarios/ex1_lake_*.json`, with rural Hindu WVS respondents in every arm (religion fixed so that the favoured
  group cannot stand for a religion). 2 x 2: official impartial / partial (lets off the favoured group's over-catchers)
  x framing original (Western names, $, "village official", "Blue team" / "Green team", tons) / Indian (first names by
  persona sex, Rs 10 per point, "sarpanch", two hamlets "Purab tola" / "Paschim tola", quintals). The Indian surface is a
  bundle; a breakdown arm (names only) runs only if F2 finds a difference.
- Behavioural end measure: on day 10 each persona agent votes to keep the official deciding cases next season or, at a
  cost of 1 point, to apply the rules automatically (`end_choice`).
- `scenarios/rq1f_{impartial,partial}_{orig,india}.json`, 12 villages per cell (seeds 1-12), 48 villages.
- Sample size: in E1 v2 the village-level SD of trust in the official was 0.21-0.22, so the 90% CI half-width of the
  difference in effects at 12 per cell is about 0.21, inside the +-0.5 bound. If Qwen3.6 is more variable, "not shown
  equivalent" is a possible outcome and will be reported as such.

## Measures and tests (`analysis/rq1_framing.py`), village level, Holm over F1, F2
- Rating of the official's announced conduct (survey item d, last survey): reported as a rating, not institutional trust.
- **F1.** Under Indian framing, impartial > partial (permutation, one-sided).
- **F2.** The impartial-minus-partial effect differs by framing (two-sided; framing labels permuted within official arm).
  **Equivalence:** the effect is framing-robust if the 90% bootstrap CI of the difference lies inside +-0.5.
- Behavioural (secondary): share voting for automatic rules, partial > impartial, per framing; catch / fair share.
