# Pre-registration: RQ1 voted vs imposed rules

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file; later changes go
in "Amendments".

## 1. Question
Does a rule work better, and is it trusted more, when the villagers chose it than when it is imposed? Human anchor:
the democracy effect, cooperation is higher when the same policy is chosen by vote than when it is imposed (Dal Bó,
Foster & Putterman 2010, AER); procedural justice (Tyler 1990).

## 2. Design
- Scenarios `scenarios/rq1v_vote.json`, `scenarios/rq1v_imposed.json`: the RQ1 rule-maker village (8 villagers: 6
  story-persona agents, Blue and Green, high / moderate / low trust; 2 scripted rule-breakers; impartial official; 10
  days; all decisions announced). The lake starts with monitoring only (catches announced by name, no penalties).
- Before day 1 (`rule_origin` in `trustsim/world.py`):
  - **vote:** each persona agent votes yes or no on adding the standard lake sanctions (warning, fine twice the excess,
    ban), applied by the official. A majority (4 of 6 or more) adopts them.
  - **imposed:** "The regional authority has decided to add sanctions at the lake."
  - Where adopted, the rules text then always says where the sanctions came from ("adopted by the village's own vote
    (k of 6 voted yes)" or "set by the regional authority").
- 15 villages per arm (seeds 1-15), Qwen2.5-32B-Instruct-AWQ on Colab (vLLM), temperature 1. Partial-favour setting
  unused (impartial official).

## 3. Tests (`analysis/rq1_vote.py`), village level, exact or Monte Carlo permutation, Holm over V1 and V2
Main comparison: villages where the vote adopted the sanctions vs imposed villages (as Dal Bó et al. compare those who
voted a policy in with those who got it imposed).
- **V1.** Persona agents' catch relative to the fair share is lower in voted villages than in imposed ones.
- **V2.** Trust in the rules (last village survey, 1-5) is higher in voted villages.
Secondary: trust in the official; general trust; lake survival; the share voting yes; villages where the vote failed
(described, not tested).

## 4. Caveats written now
- If nearly every vote passes, voted and imposed villages differ only in the origin sentence, which is the intended
  contrast. If many votes fail, the voted group is self-selected; reported as such.
- Scripted rule-breakers over-fish in both arms; the official applies sanctions to them in both.

## Amendments

### Amendment 1 (2026-11-29, before any run): WVS agents instead of story personas
At the user's request, the 6 persona agents are WVS-7 India agents (`trustsim/wvs_personas.py`; religion and caste left
out), drawn as in RQ2 stage 2: per team one respondent who said most people can be trusted (Q57 = 1) and two at random
(in the discretion study the official is one of the Blue WVS agents). WVS items asked on day 0 and day 10. Runs stay in
`results/world/wvs_*` (git-ignored); only aggregates are committed. Nothing else changes.
