# Design draft (not a pre-registration): would a policymaker get the same answer from each model?

Draft 2026-12-01. For independent review (construct validity, Indian realism) before any code or pre-registration.
Sources: `review/india_human_evidence.md` (Amaravati sections), `experiments/PREREG_AMARAVATI_V3.md` and its results.

## Why
LLM-agent simulators are pitched as policy sandboxes ("test interventions before rolling them out"). Our results so far
show models differ in size and even direction of effects. This study asks the practical question directly: if an
official used this village to choose among real policy options, would Qwen and Gemma recommend the same option?

## Anchor in the real case
Amaravati's second pooling phase (approved 28 Nov 2025, launched 7 Jan 2026). First-phase farmers say plots promised in
2015 were not delivered; annuities stalled 2019-24; a farmers' survey found about 70% willing to pool "only with better
terms". The options below are the "better terms" farmers and the state have discussed.

## Design (one-shot, no village dynamics)
- Respondent: rural WVS-7 India persona (Telangana respondents as the nearest sample to Andhra Pradesh, plus all-India
  rural as a robustness set), Indian framing, owns 1 acre of dry patta land in a second-phase village.
- Shown: the 2025 Rules offer (Rule 16(2): annuity Rs 30,000/acre/yr rising Rs 3,000; 1,000 sq yd residential + 250 sq yd
  commercial plot per acre; Rule 16(6)(a) loan waiver up to Rs 1.5 lakh), and a fixed one-paragraph first-phase record
  (two arms: "plots and annuities delivered on time" vs "annuities stalled 2019-24, many plots still not handed over").
- Policy arm (between subjects, 5 levels):
  P0 status quo terms;
  P1 plot guarantee in law, enforceable in the High Court;
  P2 plot registered in the owner's name before the land is handed over;
  P3 annuity raised to Rs 50,000/acre/yr and first-phase arrears cleared;
  P4 a monitoring committee of elected farmers' representatives with the power to stop work if payments are late.
- Outcomes: consent (pool / do not pool) and expected chance of getting the plot (0-10), then a one-line reason.
  Comprehension item (which option was offered) before the decision.
- Models: Qwen3.6-35B-A3B (ub), Gemma-4-31B (cluster), Gemma-4-12B (ub); temperature 1.
- Size: ~120 personas x 2 records x 5 policies per model (1,200 calls per model).

## Candidate tests
- Per model: consent by policy vs P0 (four contrasts, Holm), by record.
- Main: does the policy ranking agree across models (Kendall's tau between models' ranked consent; and whether the
  top-ranked policy is the same)? Do policies differ more under the stalled record?
- Human anchor (descriptive): "about 70% only with better terms"; first-phase participation 99.6% of assembled land.

## Open questions for review
- Is a one-shot consent item a valid measure of a trust-based pooling decision, or does it just measure which option
  sounds best (demand effects, "more money is better")? Should money (P3) be separated from trust-based options?
- Are these the right policy options, and are they described accurately (e.g. is P2 legally coherent under the Rules)?
- Telangana personas as stand-ins for Andhra Pradesh farmers; landless villagers excluded here (they are not asked to pool).
- Is ranking agreement across 3 models a meaningful estimand, and what n makes it stable?
