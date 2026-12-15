# Pre-registration: does the village prompt lower agents' confidence in institutions?

Written 2026-12-01 after review/persona_format_review_2026-12-01.md (item 1), before any run. Frozen by the commit adding it.

## Background
results/persona_fidelity.json (descriptive): inside the lake villages, persona agents give lower confidence in police,
courts, government and parliament (mean ~2.9 on 1-4, 4 = none) than their own WVS-7 India respondents (~1.7). Earlier
one-shot work (RQ2 stage 1) found some persona answers near WVS levels without a village. This test separates the two.

## Design (experiments/persona_context.py)
300 rural WVS-7 India respondents (round-robin by state, fixed seed), current persona profile, five contexts in
independent calls: plain; game sentence; rules with sarpanch; game + rules with sarpanch; rules without the sarpanch line.
The 12 held-out WVS items in WVS wording, temperature 1. Models: Qwen3.6-35B-A3B (ub) first; Gemma-4-12B and Gemma-4-31B
when GPUs free up (same code, reported as replications).

## Tests (analysis/persona_context.py; paired by respondent, sign-flip permutation, Holm over C1-C3)
- C1: institutional confidence (mean of Q69-Q73), rules_game minus plain (two-sided).
- C2: rules minus plain (rules effect without the game sentence).
- C3: rules minus rules_noof (the sarpanch line itself).
- Descriptive: game minus plain; each context vs the respondents' own mean; individual fidelity (own minus
  shuffled-within-state agreement) per context, with a 90% bootstrap CI.

## Reading
If C1 or C2 holds, the village prompt lowers stated institutional confidence and the in-village fidelity number must
not be read as a persona property. If plain context is already far below the respondents (>= 0.5 points), the gap is
a model-level prior. Findings describe models, not respondents.
