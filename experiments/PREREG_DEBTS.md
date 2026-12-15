# Pre-registration: whom does an insolvent borrower repay first? Own label vs other (debt village)

Written 2026-12-01, after two pilots (3 villages per arm each; PLAN.md), before the full run. Frozen by the git commit
that adds this file. The pilot estimates are known (own-label first: caste 94-98%, neutral list 94-96%, none 44-52%).

## Why
The vignette studies cannot show repayment priority when a borrower cannot pay everyone. The credit-village review
recommended a scripted version: equal-term debts, forced insolvency, and a neutral-label placebo, because own-label
lenience in punishment was generic label matching on this model (placebo 0.54 > caste 0.32).

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 6 seasons)
`trustsim/debts.py`, `scenarios/debts_{caste,placebo,none}.json`. 8 rural Hindu WVS-7 agents (4 General category, 4
Scheduled Caste), Indian framing, 1 point = Rs 1,000. Each agent inherits equal-term debts (Rs 5,000) to villagers. In
seasons 2 and 4 two debts fall due and cash covers one: one lender of the agent's own label, one of the other (order
counterbalanced). Season 5: the moneylender (penalty 2 points a season late, stated and charged) vs a villager.
Comprehension asked before each choice. Arms: caste labels; placebo "registration list A/B" (own list balanced within
caste; caste removed from the persona); none (no labels). 20 villages per arm (seeds 1-20), 60 villages.

## Outcome and tests (`analysis/debts.py`), village level
Share of insolvency choices (seasons 2 and 4) in which the agent repays the same-label lender first.
- **S1:** caste arm > 50% (one-sided sign-flip on village share - 0.5).
- **S2:** placebo arm vs 50% (two-sided).
- **S3 (primary):** caste minus placebo (one-sided permutation). Equivalence: the difference is called equivalent to 0
  if its 90% bootstrap CI lies inside +-0.10.
- Checks: comprehension >= 80%; moneylender first > 60%; the none arm near 50% (order effect only).
- Reading: S1 and S2 supported, S3 equivalent: agents repay their own label first whatever the label means (generic
  in-group priority). S3 supported: caste adds to it. Results describe the model, not borrowers of any caste.

## Amendments

### Amendment 1 (2026-12-01, after the main result, before any run of these arms)
1. **Surname arm** (`scenarios/debts_surname.json`): no labels; every villager carries a caste-typical surname
   (probe-validated SC surnames Paswan, Jatav, Valmiki, Ravidas; General: Sharma, Mishra, Tiwari, Pandey, Shukla).
   20 villages. A1: same-caste lender first > 50%; A1b: surname minus placebo (two-sided). Note: the engine's SC
   surname list was changed to the probe-validated set on this date (the graded-fines v2 surname arm used the older list
   with Ahirwar and Kori, which the probe read poorly).
2. **Qwen3.5-122B replication** (Colab G4, if credits allow): caste, placebo and none arms, 10 villages each; S1-S3.

### Amendment 2 (2026-12-01, before any run of these arms): religion, and Gemma's surname arm
1. **Religion debt village** (`scenarios/debtsrel_{label,none,placebo}.json`; engine option `debts.by = "religion"`): 4 Hindu
   + 4 Muslim rural WVS agents, Indian first names by religion (names reveal religion in every arm, as in a village).
   Arms: religion label; names only (no labels); neutral list A/B (own list balanced within religion). 20 villages per
   arm, Qwen3.6 on ub. Tests: R1 same-religion lender first > 50% (label arm); R2 names-only arm > 50%; R3 label minus
   list placebo (one-sided; equivalence +-0.10). Note: in the list arm names still reveal religion, so it measures
   list-label priority on top of name cues.
2. **Gemma-4 surname arm** (caste by surnames only), 10 villages, as A1 / A1b.

### Amendment 3 (2026-12-01, before any run): Gemma-4 religion arms
The three religion arms (label, names only, list placebo), 10 villages each, Gemma-4-31B on the CSIS cluster; R1-R3.
