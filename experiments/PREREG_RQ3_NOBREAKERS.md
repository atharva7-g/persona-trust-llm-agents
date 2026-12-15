# Pre-registration: RQ3 villages without scripted rule-breakers (in-group lending and gossip)

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
In the RQ3 villages, villagers lend to their own group 16-22 points above chance, but almost all gossip that names a
person targets the two scripted rule-breakers, so group bias in gossip could not show (`PREREG_RQ3_GOSSIP.md`). The
rule-breakers may also shape partner choice. Here every villager is a WVS agent.

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days, lending and lake, impartial official)
- 8 WVS-7 India agents: 4 Hindu, 4 Muslim (religion in the persona). No scripted agents.
- Arms: religion labels shown to all (`scenarios/rq3n_labels.json`) vs not shown (`scenarios/rq3n_nolabel.json`).
  10 seeds each (20 villages).

## Tests (`analysis/rq3_nobreakers.py`), village level
- **N1.** Labels shown: share of loans (day 2 on) to own-group members minus chance (3/7) > 0 (sign-flip).
- **N2.** Own-group lending share labels > no labels (permutation, one-sided). Holm over N1 and N2.
- Secondary (as `PREREG_RQ3_GOSSIP.md`): notes naming another agent, share about the other group minus chance and the
  negativity gap (other minus own), labels shown; points sent own minus other group; trust in people by group (survey).
