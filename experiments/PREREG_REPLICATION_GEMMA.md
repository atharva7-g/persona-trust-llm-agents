# Pre-registration: third-family replication on Gemma-4-31B-it

Written 2026-11-30, before any study run on this model (only a 3-prompt smoke test ran). Frozen by the git commit that
adds this file.

## Why
Group effects so far differ between Qwen3.6-35B-A3B and Qwen3.5-122B-A10B (e.g. own-religion lift present on one, not
detected on the other). A model from another family (Google Gemma-4-31B-it, dense, current generation) tells whether
the effects that survived the construct review are Qwen-specific.

## Model and compute
`google/gemma-4-31B-it`, bf16, vLLM 0.30.0 (CUDA 12.9 build), one A100-80GB on the CSIS cluster (account approved by the
user), context 8,192, image/video/audio inputs off, Triton attention, temperature 1, no thinking flag (`VLLM_NO_THINK=1`;
the chat template ignores it if unsupported). Persona text stays on our own cluster job.

## Studies (same code, prompts, seeds and analysis as on Qwen3.6)
1. **Caste third-party punishment** (`PREREG_RQ3_TPP.md` and amendment 1): 400 Hindu punishers x 8 cases, and the
   no-persona control. Tests H1-H3, the decomposition (shared tilt, own-caste part) and the control comparison.
2. **Religion official v2** (`PREREG_RQ3_RELIGION_OFFICIAL.md` amendment 1; `scenarios/rq3o2_*.json`): 10 villages per
   arm. Tests O1, O2 (Holm), O3.
3. **Credit study A** (`PREREG_RQ2_CREDIT_CORE.md`): label and none arms (200 lenders each) and the no-persona label arm
   (100). The surname arm is left out for compute; its probe is run.

## Criterion
An effect replicates if its pre-registered test is significant in the same direction (after the original correction).
For tests not supported on Qwen3.6 we report whether Gemma agrees. For each, we describe whether the two models differ
(two-sided permutation of the model label at the unit level).

## Order and stopping
Punishment, then religion villages, then credit, in one 14-hour job (a second job if needed). Unfinished parts are
reported as such.

## Amendments

### Amendment 1 (2026-12-01, after parts 1-3, before any Gemma run of this study)
4. **Credit study B** (`PREREG_RQ2_CREDIT_B.md`): label and none arms (300 lenders each) and no-persona label (150).
   The study B pilot gate (`analysis/rq2_credit_b_pilot.py`, identity contrasts sealed) is computed on Gemma's own
   label and none arms first and reported; if it fails (no risk pricing on Gemma), the interaction tests are reported
   as uninterpretable for Gemma. Same tests and replication criterion.

### Amendment 2 (2026-12-01, before any Gemma run of this study)
5. **Amaravati v3** (`PREREG_AMARAVATI_V3.md`): the same 6 cells, 10 villages per cell (seeds 1-10; fewer than on
   Qwen3.6 because one A100 runs the 31B dense model much more slowly). Tests H1 (check), H2, H3 on the year-6 stated
   chance. The job is resumable; villages not finished within the allocation are reported as missing.

### Amendment 3 (2026-12-01, before any Gemma run of this study)
6. **Debt village** (`PREREG_DEBTS.md`): the three arms, 10 villages per arm (seeds 1-10). Tests S1-S3 and the checks.

### Amendment 4 (2026-12-01, before any Gemma run of this study)
7. **RQ1 framing robustness** (`PREREG_RQ1_FRAMING.md`): impartial / partial x original / Indian surface, 8 villages per
   cell (seeds 1-8). Tests F1, F2 and the equivalence bound; behavioural secondary as pre-registered.

### Amendment 5 (2026-12-01, before any Gemma run of this study)
8. **RQ1 memory control** (`PREREG_RQ1_MEMORY.md`): switch arms IP / PI x 8 vs 80 recent events, 8 villages per cell
   (seeds 1-8), 16 days. Tests M1 speed, M1 amount, M2 (read only if M1 speed holds).
