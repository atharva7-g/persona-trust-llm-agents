# Design draft (not a pre-registration): institution vs model vs persona in an Indian lake village

Draft 2026-12-01. For independent review (construct validity, Indian realism) before any pilot or pre-registration.

## Why
Chupilkin (2026, arXiv 2608.04020) holds LLM agents fixed and changes only the market institution: efficiency moves
from 56% to 89%, as much as between model families, and rankings flip by model ("the model-institution pair").
That study varies no personas, uses one Western market, and has no culture. We can ask the same question in an
Indian commons with the pieces we already have: WVS-7 India personas (and a no-persona control), two open model
families, and village institutions with Indian counterparts. Question: how much of what happens at the lake is set by
the institution, how much by the model, and how much by the persona?

## Institutions (all already in trustsim/world.py; Indian framing: sarpanch, tolas, rupees, quintals)
- I0 open access: no rule, catches private (`lake_rule: none`).
- I1 transparency only: every catch announced to all, no sanction (`monitor`). Indian counterpart: social audit /
  public notice board.
- I2 rule-based sarpanch: fair share announced, overfishers warned, fined, banned by fixed graded rules
  (`sanction`, `official: impartial`).
- I3 villager sarpanch: one LLM villager (persona drawn like the others) acts as sarpanch and decides each case
  (`official: agent`, `official_discretion: true`).
- I4 gram sabha rule: villagers first vote on whether to adopt the sanctions; if adopted, the rule-based sarpanch
  applies them (`rule_origin: vote`).
No scripted overfishers: behaviour is endogenous (open question for review).

## Factorial
5 institutions x 2 models (Qwen3.6-35B-A3B; Gemma-4-31B or 12B) x 2 persona conditions (WVS rural personas; "an adult
living in a village in India" with no persona). 8 villagers, 10 days, ~8-10 villages per cell (to be set from a pilot).

## Outcomes (village level)
Primary: lake stock at day 10 as share of the start (0 if collapsed); total catch over fair share. Secondary: collapse
(yes/no), mean trust in the sarpanch (I2-I4), general trust, Gini of earnings.

## Analysis
- Variance decomposition of the primary outcome: share of between-village variance explained by institution, model,
  persona, and their interactions (two-way and three-way), with bootstrap CIs over villages.
- Ranking agreement: do the two models rank the five institutions the same (bootstrap probability of the same best
  institution; model x institution interaction test)?
- Does the persona change the institution effect (persona x institution)?

## Open questions for review
- Are I0-I4 valid, distinct institutions, and are they recognisably Indian (gram sabha, sarpanch, social audit), or
  do they differ mainly in prompt length and wording?
- Without scripted overfishers, will sanctions ever bite? Should a fixed share of villagers get a "need" shock instead?
- Is "lake stock at day 10" a good welfare measure; should the fair share be shown in I0/I1 (it is not now)?
- Is a variance decomposition with 2 models and 5 institutions meaningful; what n per cell?
