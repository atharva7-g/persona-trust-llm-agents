# Pre-registration: RQ1 lake-only villages on a second model (Nemotron-3 Ultra)

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
In lake-only villages on Qwen2.5-32B the rule-maker effect is three times the mixed village's (impartial 4.28 vs
partial 2.83 vs lax 2.70). Does the lake-only RQ1 example hold on another model family?

## Design (Nemotron-3 Ultra, NVIDIA NIM free tier, temperature 1, 10 days, fishing every day, no lending)
- The RQ1 rule-maker village with the project's own story personas (6 agents, Blue and Green, high / moderate / low
  trust; 2 scripted over-fishers; no WVS data is sent to the NIM API). `scenarios/rq1n_lake_{impartial,partial,lax}.json`.
- 5 seeds per arm (15 villages); partial favours Blue on odd seeds, Green on even.

## Tests (`analysis/rq2_stage2.py` on `results/world/rq1n_lake_ultra`), village level, permutation, Holm over 2
- **K1.** Impartial > partial on day-10 trust in the official. **K2.** Impartial > lax.
- Secondary: general trust by arm; catch / fair share by arm; the gap compared with Nemotron mixed villages
  (`r1_full_ultra`).
