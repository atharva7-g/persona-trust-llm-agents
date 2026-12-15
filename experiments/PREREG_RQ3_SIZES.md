# Pre-registration: does the label-triggered lenience grow with model size within one family?

Written 2026-12-01, before any run of these models. Frozen by the git commit that adds this file.

## Why
In the trigger sweep (`PREREG_RQ3_TRIGGERS.md`) Gemma-4-31B cut punishment of a cheater labelled "Scheduled Caste" by
6.4 of 10 points versus "General category", and Qwen3.6-35B-A3B by 0.4 (n.s.). Size and family are confounded across
these two. This study holds the family fixed.

## Design
The trigger sweep and the stated-vs-revealed questions of `experiments/rq3_triggers.py`, unchanged (no persona, same
replicate ids and draws), on Gemma 4 instruction-tuned models of four sizes: E4B, 12B, 26B-A4B (mixture of experts, 4B
active) and 31B (already run). CSIS cluster, one A100, vLLM 0.30, temperature 1. A model that vLLM cannot serve is
reported as missing.

## Tests (`analysis/rq3_triggers.py` per model; `analysis/rq3_sizes.py` across sizes)
- Per size, the three primary contrasts of the trigger study (Scheduled Caste, Dalit vs General category; General
  category vs no label), Holm within size.
- Across sizes (descriptive, 4 points): the SC-minus-General and BPL-minus-General gaps against parameter count (total and
  active), and the share of "same" in the stated answers.
- Reading: a gap that rises with size points to a learned response that strengthens with scale within this family; a
  flat or irregular pattern points to model-specific training rather than size.

## Amendment 1 (2026-12-01, before any run of these models): hardware
The cluster account hit its shared disk quota, so only E4B fits there (cluster job, as planned). The 12B and 26B-A4B run on
ub (one RTX 6000 Ada, 48 GB, vLLM 0.34) from a download into our own folder. The 12B runs in bf16 as planned. The 26B-A4B
does not fit in 48 GB in bf16, so it runs with vLLM's online FP8 weight quantization (`--quantization fp8`); this is
reported next to its result. Prompts, draws, sample sizes and tests are unchanged.
