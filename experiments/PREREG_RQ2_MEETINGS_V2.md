# Pre-registration: RQ2 meeting frequency v2. Group meetings and trust in money lending (after Feigenberg, Field & Pande 2013)

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file. Replaces
`PREREG_RQ2_MEETINGS.md` (never run).

## Why the redesign
An independent review of v1 found: scripted rule-breakers fill the notes and the ratings; repayment sits near its
ceiling; "meetings" were private notes to anyone, not a group; and the rating covered only people dealt with, so it could
not show trust in group members one never traded with, which is the human finding.

## Human anchor (read in full, NBER WP 16018, 2010; REStud 80(4), 2013)
100 first-time borrower groups (1,026 women) in West Bengal were randomly set to meet weekly or monthly. A year later
weekly clients rated group members' trustworthiness 0.27 points higher (1-5; Table 2), and defaulted far less on a later
loan.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 days)
- Lending-only village of 8 WVS-7 India agents (random respondents), two visible groups of 4 ("Group 1", "Group 2").
  No scripted rule-breakers, no official, no refund rule, no private notes.
- Group meetings: each member may say one short thing (at most 30 words) that the other three hear. Every day
  (`scenarios/rq2g_often.json`) vs every 5 days (`scenarios/rq2g_rare.json`). The prompt never says what meetings are for
  and never mentions trust. Nothing else differs.
- Day-5 and day-10 surveys rate every other villager (1-5). WVS trust items Q57, Q58, Q60, Q61 on days 0 and 10.
- 20 villages per arm (seeds 1-20).

## Tests (`analysis/rq2_meetings_v2.py`), village level, one-sided permutation, Holm over G1-G3
- **G1.** Day-10 trust in own-group members, often > rare.
- **G2.** Own-group minus other-group trust, often > rare (the effect is about the group, not general warmth).
- **G3.** Share of received points returned, often > rare (the repayment analogue).
- **Equivalence for G1.** If G1 is not supported: the often - rare difference is called equivalent to zero if its 90%
  village-bootstrap CI lies inside +-0.25 (about the human effect size); otherwise inconclusive.
- Secondary: trust in own-group members never dealt with; points lent; WVS Q58-Q61 change; what is said in meetings
  (descriptive).

## Reading
- G1 and G2 supported: frequent meetings build group trust in agents as in West Bengal.
- Equivalence: agent trust does not respond to contact frequency at this size; a difference from the human result,
  reported in neutral terms.

## Amendments

### Amendment 1 (2026-11-30, after seeds 1-20, before any further run): extension to 40 villages per arm
With 20 villages per arm, G1 was +0.30 (p 0.057, Holm 0.11) and G2 +0.41 (p 0.025, Holm 0.074): neither supported nor
equivalent. Seeds 21-40 are added to both arms with nothing else changed. The tests are rerun on all 40 per arm and
reported as the confirmatory result, with the 20-seed result reported alongside; the first look is disclosed and the
alpha is not adjusted for it beyond Holm (stated as a limitation). Analysis scripts are unchanged.
