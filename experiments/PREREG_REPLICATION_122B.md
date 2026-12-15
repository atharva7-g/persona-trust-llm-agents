# Pre-registration: replication of two India-village studies on a larger current-generation model

Written 2026-11-30, before any run on this model. Frozen by the git commit that adds this file.

## Why
Every result so far comes from one model at a time. Reviewers of agent-society work ask whether effects hold on a larger
model. The two newest studies ran on Qwen3.6-35B-A3B with the present engine and prompts, so a larger model can rerun
them unchanged.

## Model and compute
Qwen3.5-122B-A10B, GPTQ-Int4 (`Qwen/Qwen3.5-122B-A10B-GPTQ-Int4`; 122B total, 10B active parameters), vLLM on a Colab
G4 (96 GB), no thinking (`VLLM_NO_THINK=1`), temperature 1, image input off, context 8,192 tokens. Persona text stays on
our own rented VM (no third-party API).

## Studies (same scenarios, seeds and analysis scripts as the Qwen3.6 runs)
1. **Amaravati v2** (`PREREG_AMARAVATI_V2.md`): control vs payment delay, 15 villages per arm, seeds 1-15.
   Tests G1 (own Q71 predicts pooling) and G2 (owners' trust in the state, delay < control), `analysis/amaravati2.py`;
   the day 6 -> 8 change score (`analysis/amaravati2_did.py`) is reported as before, exploratory.
2. **RQ3 official partial by religion** (`PREREG_RQ3_RELIGION_OFFICIAL.md`): impartial, favours Hindus, favours Muslims,
   10 villages per arm, seeds 1-10. Tests O1 and O2 (Holm), O3 secondary, `analysis/rq3_religion_official.py`.

## Replication criterion (fixed now)
An effect replicates if its pre-registered test is significant (one-sided p < 0.05 after the original study's
correction) in the same direction on the larger model. For a test that was not supported on Qwen3.6 (Amaravati G1), we
report whether it is also not supported. We also report, for each test, whether the two models' estimates differ
(village-level permutation of the model label), as a description of model dependence.

## Order and stopping
Wave 1: all 30 Amaravati villages; wave 2: all 30 religion-official villages. Results are downloaded after each wave. If
the Colab credits run out before wave 2 ends, the finished seeds are analysed and the shortfall is reported.

## Amendments

### Amendment 1 (2026-11-30, after the two replications above, before any further run on this model)
The religion-official replication showed that the own-group term depends on the model (the 122B model gave no
own-religion lift). Two more group-effect studies are rerun unchanged on Qwen3.5-122B-A10B (same Colab set-up):
3. **RQ3 caste and third-party punishment** (`PREREG_RQ3_TPP.md`): the same 400 punishers and case draws, with
   personas and with the no-persona control (amendment 1 there). Tests H1-H3 (`analysis/rq3_tpp.py`), the exploratory
   decomposition (`analysis/rq3_tpp_decompose.py`) and the control comparison (`analysis/rq3_tpp_control.py`).
4. **RQ2 meeting frequency v2** (`PREREG_RQ2_MEETINGS_V2.md`): seeds 1-20 per arm, tests G1-G3.
Same replication criterion as above; for tests not supported on Qwen3.6 we report whether the larger model agrees.
