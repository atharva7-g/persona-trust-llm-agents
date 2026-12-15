# Pre-registration: RQ1 why the lake-only effect is larger (frequency vs focus)

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
In lake-only villages (fishing every day) trust in an impartial vs a partial official differs by +1.45 points; in the
mixed village (lending every day, fishing every 2 days) by +0.51. Two readings: (a) frequency, the official decides
about twice as many lake cases; (b) focus, with no lending the official's decisions dominate what agents see.

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days)
- Lake-only villages as E1 (`scenarios/ex1_lake_*.json`, WVS agents, scripted over-fishers, notes to anyone), but
  fishing every 2 days as in the mixed village: `scenarios/rq1f_lake2_{impartial,partial}.json`. 10 seeds each.

## Tests (`analysis/rq2_stage2.py` on `results/world/wvs_rq1f_qwen`), village level
- **F1.** Impartial > partial on day-10 trust in the official (permutation).
- **F2 (estimate).** The gap here vs E1 (lake only, daily fishing, seeds 1-10) and vs the mixed village (15 seeds),
  bootstrap CIs (`analysis.rq2_controls.gap_ci`). Gap near E1's: focus; near the mixed village's: frequency.
