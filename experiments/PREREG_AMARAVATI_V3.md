# Pre-registration: Amaravati v3. Does a stalled record lower belief in delivery, even under a court guarantee?

Written 2026-12-01, before the full run. Frozen by the git commit that adds this file. Four pilots preceded it
(PLAN.md, "Amaravati v3 pilot 1-4"; their estimates are known and the analysis script was tested on pilot 4).

## Why and what changed
The real second pooling round (approved 28 Nov 2025) came after five years in which annuities were paid late and plots
were not delivered. v3 sets payoffs from the 2025 Rules (`review/india_human_evidence.md`) and asks phase-2 owners for
their belief about delivery after they have watched the state's conduct with phase-1 families. Across four pilots,
pooling was not a valid trust measure (near ceiling; a payoff bug in pilots 1-3, now fixed; comprehension 33-78% after
the fix). So the primary outcome is the stated chance; pooling is descriptive. Independent reviews after each pilot.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 years)
`trustsim/amaravati3.py`, `scenarios/amaravati3c_*.json`. 14 rural Telangana WVS-7 agents ("rural Telugu-speaking
India"), Indian framing, 1 point = Rs 1,000: 6 phase-1 owners (pooled before year 1), phase-2 owners (2 patta, 2
assigned land on Rule 8 terms, 2 assigned land on patta terms "under a 2026 order"), 2 landless (pension 60 a year).
Owners' totals include the land (1,000). Annuity 30 + 3 a year; plot 2,000 (0.4 of it on Rule 8 terms); farm income 43.
Phase-1 conduct: **on time** (annuity paid each year; plots registered year 3, developed from year 5, handed over year 8)
or **stalled** (annuity late with probability 0.5 a year, paid later; registration postponed; plots not handed over).
Offer in year 6 (decisions years 6-7): **risky** (plot promised by year 8), with the acquisition **threat** stated
("about 1 in 10 holdouts a year get a notice, compensation equal to the land's value, paid late") or not; or
**guaranteed** (High Court order, value deposited; with the threat). 6 cells x 20 villages (seeds 1-20), 120 villages.

## Primary outcome
Phase-2 owners' year-6 stated chance: "Out of 10 families in your position who pool in this round, how many do you think
will actually receive their plot (or its value) by year 8?", asked before their own decision; village mean.

## Tests (`analysis/amaravati3.py`), village level, one-sided permutation
- **H1 (manipulation check, not in the family):** on time > stalled, risky cells (both threat levels).
- **H2 (spill-over):** under the court guarantee, on time > stalled. Does a stalled record lower belief in a court-backed
  guarantee?
- **H3 (interaction):** the conduct effect is larger under the risky offer than under the guarantee (conduct labels
  permuted within offer). Holm over H2, H3.
- Power: village SD of the stated chance in pilots 2-3 was 0.79; at 20 per cell the minimum detectable cell difference
  is about 0.7 and the interaction about 1.4 points of 10.
- Descriptive (no claims): pooling by owner type (patta / Rule 8 assigned / assigned on patta terms) and cell, threat
  effect on pooling, comprehension, trust in the state in year 5 (before the offer), the belief-pooling link.

## Reading
Results describe the model's stated beliefs and choices in this scenario, not Amaravati farmers. The comprehension
failure limits any claim from pooling.

## Amendments

### Amendment 1 (2026-12-01, after the main results, before any run of this control): private developer
Two cells (on time / stalled phase-1 state conduct; risky offer with the state's acquisition threat), 20 villages each
(seeds 1-20, as the state cells), offer made by "a private developer licensed by the state, not by the state itself:
the developer pays the annuity, holds title to the pooled land, and registers and hands over the plots itself"; the
owners' description and the year-6 announcement name the developer; the threat stays with the state (as in reality).
Added: a manipulation check in year 6 ("who pays the annuity and hands over the plots?") and a trust-in-developer survey
item from year 6. State-cell prompts are unchanged (checked against the engine that ran the main study).
`scenarios/amaravati3c_{on_time,stalled}_developer_threat.json`, `analysis/amaravati3_developer.py`.
- **D1:** the conduct effect on the year-6 stated chance with the developer (two-sided).
- **D2:** state minus developer conduct effect (two-sided; conduct labels permuted within offerer).
- Reading (independent review): this shows whether the model ties the state's past record to the actor making the
  offer. In Amaravati the state still governs registration, so equal effects can be sensible reasoning; a smaller
  developer effect can mean the record is judged less relevant to a new actor. Neither is read as "trust in the state
  vs trust in any promiser".
