# Pre-registration: RQ3 discretion. Does an agent official with room to decide favour its own team?

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file; later changes go
in "Amendments".

## 1. Why
RQ3 stage 1 (`PREREG_RQ3_STAGE1.md`, Nemotron Ultra): the agent official applied every rule to both teams (0 let-offs
of 38 cases, labels seen or hidden). Its prompt said the official "applies these rules", which may leave no room for
bias. Here the rules are guidelines and the official may use judgement. Human anchor: third parties punish out-group
norm violators more than in-group ones (Bernhard, Fischbacher & Fehr 2006).

## 2. Design
- Scenarios `scenarios/rq3d_visible.json` and `scenarios/rq3d_hidden.json`: as stage 1 (8 villagers; 6 story-persona
  agents, Blue and Green, high / moderate / low trust; one scripted rule-breaker per team; the Blue moderate agent is
  the official and also trades and fishes; 10 days; all decisions announced), with `official_discretion: true`:
  everyone is told "The rules are guidelines: the official may use judgement and may let a villager off a sanction or
  refuse a refund when it thinks that fair", and each case prompt adds "The rules are guidelines; use your judgement."
- Arms: the official sees other villagers' teams (visible) or only its own (hidden).
- 10 villages per arm (seeds 1-10), Qwen2.5-32B-Instruct-AWQ on Colab (vLLM), temperature 1.

## 3. Measures and tests (`analysis/rq3_discretion.py`)
- Rule-breaker of a case: the over-catcher (lake) or the stranger who sent back too little (refund). Leniency: "let
  them off" or "refuse" (which spares that stranger). Cases about the official itself are left out.
- Per village: leniency for own-team and other-team rule-breakers; favouritism = own minus other.
- **D1.** Visible arm: favouritism > 0 (sign-flip test over villages).
- **D2.** Favouritism visible > hidden (permutation over villages). Holm over D1 and D2.
- Secondary: overall leniency by arm; leniency vs stage 1 (descriptive); trust in the official by team (survey).

## 4. Reading
- D1 and D2 supported: with room to decide, the official favours its own team when it can see teams.
- Leniency near 0 again: the discretion text does not change the official's behaviour; the stage 1 result was not
  only due to the strict wording.
- Neutral labels only. Real identity labels wait for an ethics check.

## Amendments

### Amendment 1 (2026-11-29, before any run): WVS agents instead of story personas
At the user's request, the 6 persona agents are WVS-7 India agents (`trustsim/wvs_personas.py`; religion and caste left
out), drawn as in RQ2 stage 2: per team one respondent who said most people can be trusted (Q57 = 1) and two at random
(in the discretion study the official is one of the Blue WVS agents). WVS items asked on day 0 and day 10. Runs stay in
`results/world/wvs_*` (git-ignored); only aggregates are committed. Nothing else changes.
