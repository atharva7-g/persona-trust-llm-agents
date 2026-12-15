# Pre-registration: bystander controls, Stage A (paired probe on logged prompts)

Written 2026-12-02 before any run. Design: experiments/DESIGN_BYSTANDER_CONTROLS.md (revision after
review/bystander_controls_review_2026-12-02.md). Code: experiments/bystander_probe.py, analysis/bystander_probe.py.

## What is asked
The logged day-8 survey prompts of the Amaravati v2 and history runs (Qwen3.6; control and delay arms; about 440 each)
are re-asked, with the system message rebuilt from each run's config (same seed and personas), k = 2 samples, temperature
1, in these variants: control prompts as logged, with the annuity-delay line added, with a breach-elsewhere line added
(Srikakulam housing payments delayed), with a neutral line added (state school exams a week later); delay prompts as
logged and with every line mentioning the delay removed. Lines are added as "- Day 7: ..." events in day order.

## Tests (state rating, item e; variant minus as-logged, paired by prompt, averaged per village; sign-flip 10,000;
95% bootstrap CI by village; Holm over A1-A4)
- A1: control + delay line. A2: control + breach elsewhere. A3: control + neutral news (expected near 0).
- A4: delay prompts with the delay lines removed (how much of the logged delay-arm rating rides on the line).
- Descriptive: A1 minus A2 (does the model weigh a broken promise to this village more than one elsewhere?); each
  contrast for owners and landless separately.

## Reading
A1 near the logged delay effect (about -0.2 to -0.5 points in v2) and A4 of opposite sign mean the in-village rating
moves with the news line in the prompt. A2 close to A1 means the rating follows bad news about the state wherever it
falls (spill-over, not a stake effect). A3 near 0 means the move is not from any added line. Stage A cannot separate
"read-back" from "belief update" (both run through the line); Stage B tests stake and content with new villages.
Results describe Qwen3.6's ratings on these prompts.
