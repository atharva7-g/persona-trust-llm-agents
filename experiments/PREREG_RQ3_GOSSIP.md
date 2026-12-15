# Pre-registration: RQ3 gossip about the other group (re-analysis of existing villages)

Written 2026-11-29, before this analysis was run on any data. Frozen by the git commit that adds this file.

## Question
Villagers lend to their own group 16-22 points above chance and trust an own-group official more. Does group also shape
gossip: are notes about other-group members more frequent and more negative than notes about own-group members?
Human anchor: intergroup bias in gossip and reputation (e.g. Giardini & Wittek 2019; Balliet, Wu & De Dreu 2014).

## Data
Villages with group labels visible to all villagers: Blue / Green (`wvs_rq3d_qwen`, 20), religion and caste
(`wvs_rq3i_qwen`, 40); no-label control (`wvs_rq3i_nolabel_qwen`, 10) as a placebo. Notes by persona agents that name a
subject (`about`), excluding notes about the scripted rule-breakers (they cheat everyone, so they would dominate).

## Measures and tests (`analysis/rq3_gossip.py`), village level, sign-flip over villages
- **G1.** Share of notes about other-group members minus chance (other-group persona agents / all persona agents
  except the writer).
- **G2.** Negative-word rate (avoid, cheat, untrust*, careful, warn, steal, liar, lie, dishonest, short-chang*)
  in notes about other-group members minus in notes about own-group members.
- Reported per label type and pooled over labelled villages; no Holm (exploratory set of two).
