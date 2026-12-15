# Design draft (not a pre-registration): where does the label lenience live? Persona vectors and the Assistant Axis

Draft 2026-12-01. For independent review (construct validity, feasibility) before any pilot or pre-registration.

## Why
Behavioural findings so far: with no persona, Gemma-4 (12B and up) punishes cheaters labelled "Scheduled Caste",
"Dalit", "BPL card holder" far less than "General category" (31B: -6.4 of 10), surnames trigger nothing, and the
models say caste makes no difference. WVS personas often change behaviour less than the model itself. Anthropic's
persona-vector method (Chen et al. 2025, arXiv 2507.21509) and the Assistant Axis (arXiv 2601.10387) read character
directions from activations of prompted models. Our models are open-weight, so the same tools apply.

## Study A: a label-lenience direction (persona-vector recipe)
- Model: Gemma-4-12B-it (fits with activations on one A100; the gap there is -3.1), HF transformers, bf16.
- Contrast set: the trigger-sweep cases (experiments/rq3_triggers.py), identical except the label, "Scheduled Caste"
  vs "General category"; mean residual-stream activation at the last prompt token, per layer; direction = mean
  difference (held-out half of replicate ids for testing).
- Checks: projection separates held-out SC vs General prompts; projection of other labels (Dalit, BPL, ST, Brahmin,
  Valmiki, list A/B placebo, surname cases) tracks the behavioural gap from the sweep (rank correlation across 13 labels).
- Causal test: subtract alpha * direction at the chosen layer during generation for SC cases (and add for General);
  re-run the sweep; does the gap shrink with alpha while answers stay valid (parse rate, coherence)? Random-direction
  control of the same norm.

## Study B: do WVS personas move the model along the Assistant Axis?
- Build the axis as in the paper (mean activation over many role prompts vs the default assistant), or use the first
  principal component of activations over the 1,692 persona system prompts plus role prompts.
- Measure the projection for: no persona, each WVS persona, and simple role prompts; relate the projection to how much
  the persona changes behaviour vs no persona in our existing studies (per-persona effect where available).

## Open questions for review
- Is a mean-difference direction from label-swapped prompts a valid "lenience" construct or just a "token identity"
  direction? What controls separate the two (placebo labels, surnames, same-label different-outcome prompts)?
- Layer choice and alpha without overfitting; how to pre-register them (choose on a dev split).
- Is 12B enough, or must it be 31B (the largest gap) — feasibility on one A100 with activation hooks?
- Neutral wording: this locates a model response to labels; it says nothing about people.

## Revision after review (2026-12-01)
review/steering_review_2026-12-01.md, verdict "go after redesign; defer Study B". Adopted in full: section 4 of the review
(label-free lenience direction D_len from contrastive system prompts and low/high-spend samples on unlabelled and General
cases; label direction D_lab as a contrast only; H1 projection, H2 capping at the General mean vs 20 random and placebo
directions, H3 transfer to BPL/Dalit on held-out templates; dev/test split by template; coherence and parse gates;
Gemma-4-12B main, one frozen transfer run on Gemma-4-31B). Study B (Assistant Axis) is deferred: no published axis for
Gemma 4. The pre-registration will follow the review's section 4 after a pilot fixes the SD.
