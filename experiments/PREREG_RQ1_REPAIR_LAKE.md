# Pre-registration: RQ1 trust repair in the lake-only village

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
In the mixed village (Qwen) trust recovered fully under a new impartial official and showed no fall-faster-than-rise
asymmetry, but the arm gap was only 0.53 points, so the asymmetry test had little room (`PREREG_RQ2_CONTROLS.md` part B).
In the lake-only village the gap is 1.45 points. Human anchor: the trust asymmetry principle (Slovic 1993); among AI
agents recovery was slower than formation (Chen 2026).

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 16 days, fishing every day, no lending)
- Lake-only village with WVS agents as E1 (`scenarios/ex1_lake_*.json`). II: impartial throughout; PP: partial
  throughout; PI: partial on days 1-8, replaced at the start of day 9 by an impartial official; IP: the reverse; the same
  neutral notice to all in PI and IP. `scenarios/rq1r_lake_{II,PP,PI,IP}.json`; 8 seeds per arm (32 villages).

## Tests (`analysis/rq2_repair.py` on `results/world/wvs_rq1r_qwen`), village level, Holm over R1-R3
- **R1.** Day 16: PI > PP. **R2.** Day 16: PI < II (incomplete repair). **R3.** Fall from day 8 to day 16 in IP larger
  than the rise in PI (asymmetry).

### Amendment 1 (2026-11-30, after the 8-seed result; written before any extension run): extension seeds 9-16
The 8-seed result: R1 supported (Holm < 0.001), R2 not (p 0.16), R3 +0.42 (p 0.044, Holm 0.088). The confirmatory result
stays the 8-seed one. Seeds 9-16 (32 more villages, same scenarios) run into `results/world/wvs_rq1re_qwen_ext`; the
16-seed analysis (`analysis/rq2_repair.py` on the merged folders) is reported as an extension, mainly for R3. The
extension size was fixed before seeing any of its data, from the remaining Colab budget.
