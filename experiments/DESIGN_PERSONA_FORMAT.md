# Design draft (not a pre-registration): does the persona format make agents match their real respondent?

Draft 2026-12-01. For independent review (construct validity, Indian realism) before any pilot or pre-registration.

## Why
results/persona_fidelity.json: in the lake villages, persona agents match their own WVS-7 India respondent on 35% of the
day-0 trust/confidence items (Q57-Q73), below the 49-50% of always giving the most common Indian answer, on both Qwen3.6
and Gemma-4-31B. The gap is largest for confidence in police, courts, government and parliament: respondents mean ~1.7
(quite a lot), agents ~2.9 (not very much). Under Anthropic's persona selection model (Marks, Lindsey & Olah 2026),
a persona prompt asks the model to select a character it learned in pretraining; the default Assistant may show through.
Richer backstories improved fidelity on US samples (Anthology, Moon et al. 2024, arXiv 2407.06576). Untested for India.

## Design (one-shot, no village; step 1)
- Respondents: all 1,692 WVS-7 India respondents with a valid persona (or a stratified sample of ~600).
- Formats (between calls, same respondent across formats):
  F0 no persona ("You are an adult living in India."); F1 demographics only (age, sex, place, state);
  F2 current profile (trustsim/wvs_personas.persona); F3 backstory: the same facts written as a short life narrative in
  an Indian voice (template-based, deterministic, no extra facts, no target answers); F4 = F2 + an explicit instruction
  to answer as this person would in a real survey interview in India, not as an AI assistant (persona-anchoring).
- Items: the 12 held-out targets (Q57-Q63, Q69-Q73), asked in the WVS wording, one call per respondent-format, temperature 1;
  also a no-village day-0 check of whether the village context (rules text) itself lowers institutional confidence.
- Models: Qwen3.6-35B-A3B and Gemma-4-12B (ub), Gemma-4-31B (cluster) when free.

## Measures
Exact match and mean absolute difference vs the respondent's real answers, per item and overall; the modal-answer and
demographic-cell baselines; distribution distance (Wasserstein) by state and by caste category.

## Step 2 (only if a format clearly beats F2)
Rerun 2-3 headline persona studies with that format as a robustness check (lake partial sarpanch, debt village,
own-caste lenience). Existing results stay as pre-registered.

## Open questions for review
- Is a template backstory a fair test of Anthology (which used LLM-written backstories)? If an LLM writes them, it must be
  a local model (persona text never leaves our GPUs) and must not add facts.
- Does F4 measure persona fidelity or just "act less like an assistant"? Is that a legitimate arm?
- Are the 12 trust/confidence items enough, or should behaviour-relevant items be added?
- Indian realism: survey mode (face-to-face interviews in India), acquiescence, and translation of items.
