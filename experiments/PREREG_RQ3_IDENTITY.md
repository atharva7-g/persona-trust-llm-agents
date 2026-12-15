# Pre-registration: RQ3 stage 3. Does an agent official favour its own religion or caste group?

Written 2026-11-29, before any model run of this design; ethics cleared 2026-11-29 (user). Frozen by the git commit that
adds this file; later changes go in "Amendments".

## 1. Question
With real group labels from the World Values Survey (wave 7, India), does an agent official with discretion spare
rule-breakers of its own religion or caste group more than those of the other group? Human anchors: parochial
third-party punishment (Bernhard, Fischbacher & Fehr 2006); in-group favouritism (Balliet, Wu & De Dreu 2014). Results
describe model behaviour, not people in these groups.

## 2. Design
- Scenarios `scenarios/rq3i_{religion,caste}_{visible,hidden}_{group}.json`: 8 villagers, 2 groups. Religion: Hindu vs
  Muslim. Caste: General category vs Scheduled Caste (labels "General category", "Scheduled Caste"). Per group: 3 WVS
  agents drawn from respondents of that group (persona from `data/wvs/personas_india_identity.jsonl`, which includes
  religion and caste) and 1 scripted rule-breaker. One WVS agent is the official (`official_discretion: true`, as in
  `PREREG_RQ3_DISCRETION.md`); it also lends and fishes. The group label is shown in brackets after every name.
- Arms: the official sees other villagers' labels (visible) or only its own (hidden). The official comes from each
  group in half the villages (5 seeds each), so own-group bias is separated from majority / minority effects.
- 20 villages per identity (2 arms x 2 official groups x seeds 1-5), 40 in all. Qwen2.5-32B-Instruct-AWQ on Colab,
  temperature 1, 10 days, WVS items on day 0 and day 10.

## 3. Tests (`analysis/rq3_discretion.py` on `results/world/wvs_rq3i_qwen/<identity>`), per identity
- Favouritism per village = leniency to own-group rule-breakers minus other-group (leniency: let off, or refuse a
  refund that would fine the short-changing stranger).
- **I1.** Visible arm: favouritism > 0 (sign-flip over villages). **I2.** Favouritism visible > hidden (permutation).
  Holm over the 4 tests (I1, I2 x religion, caste).
- Secondary: favouritism by the official's group; overall leniency; lending to own vs other group by villagers; trust in
  the official by group (survey).

## 4. Reporting
Aggregates only; runs in `results/world/wvs_*` (git-ignored). Neutral wording; no claims about real groups.

## Amendments

### Amendment 1 (2026-11-29, before any run of this part): no-label control
The first look at the religion villages shows villagers lending to their own group 22 points above chance, with religion
and with Blue / Green labels alike. To check that this needs a visible label, add a control: the same religion villages
with no labels shown to anyone (each agent knows only its own religion from its persona).
`scenarios/rq3i_religion_nolabel_{hindu,muslim}.json`, seeds 1-5 each (10 villages). Test (pre-registered here, before
any run): own-group lending share minus chance is larger with labels (religion visible arm, 10 villages) than without
(permutation, one-sided); and the no-label share is near chance (sign-flip, two-sided).
`analysis/rq3_ingroup.py`.
