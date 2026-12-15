# Pre-registration: RQ1 full study. How does the official who applies the rules shape trust?

Written before any run of this study. Frozen by the git commit that adds this file; any later change goes in
"Amendments" at the end, with its date and reason.

## 1. Question
Proposed RQ1 asks how the people who make and enforce the rules shape trust in them, in each other and in
people in general. This study covers officials who are imposed on the village and differ in conduct. An
official chosen by the villagers is a later study (it needs an election phase in the engine).

Human anchors: impartial institutions are a source of general trust (Rothstein & Stolle 2008); seeing a
partial official lowers trust in people in general (Rothstein & Eek 2009); a lax or biased authority
reduces cooperation and compliance (Columbus, Feld, Kasper & Rablen 2023; Muthukrishna et al. 2017).

## 2. What the pilot showed (PREREG_R1_PILOT2.md; PLAN.md)
One village per arm, seed 0. Trust in the official on day 10: impartial 4.0, partial 1.0, random 1.0. General
trust and trust in rules were also lower under partial and random. Persona agents over-fished more under
partial (1.39 x fair) than impartial (1.10). The go rule was met. The pilot's open point: random was as low as
partial, and trust in a partial official was at the floor after 1-2 decisions. So agents may react to any
let-off, not to bias. This study adds an arm to separate the two.

## 3. Design
Four arms, the same in every other way. Settings as the pilot (`scenarios/pilot_r1v2_*.json`): 6 persona
agents (Blue: high, moderate, low trust; Green: the same) and two scripted rule-breakers (one per team: 1.5 x
the fair share on every fishing day; send 5 points a day; never send anything back); visible teams; 10 days;
trade daily (stranger-refund rule); notes, fishing and survey every 2 days; reflection every 5; every lake
and refund decision announced to all.

| Arm | Official | Scenario |
|---|---|---|
| impartial | applies every rule to everyone | `pilot_r1v2_impartial.json` |
| partial | lets off the favoured team at the lake; refuses refunds to the other team | `pilot_r1v2_partial.json` |
| random | lets off / refuses each case with probability 0.5 | `pilot_r1v2_random.json` |
| lax (new) | lets every over-catch off and refuses every refund, for both teams | `r1_full_lax.json` |

Lax is lenient to all and not biased. It lets off more cases than partial, so if agents punish leniency
itself, lax should be at least as low as partial.

- **Seeds 1-5 in every arm** (seed 0 was the pilot and is not used). The seed sets names, which persona story
  each agent gets and the order of events; the same seed gives the same village in every arm.
- **Favoured team counterbalanced:** Blue for seeds 1, 3, 5; Green for seeds 2, 4 (`--official-favours`).
  In arms other than partial this only sets which team is "favoured" in the analysis split.
- Model: Nemotron-3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b`), NVIDIA NIM free tier, temperature 1, max
  1500 tokens. 20 villages, about 1,700 calls each. Runner: `logs/run_r1full.sh` (4 arms in parallel).

## 4. Measures (`analysis/r1_full.py`; unit = village, n = 5 per arm)
- **Trust in the official**: mean day-10 survey answer of the 6 persona agents (1-5). Primary.
- **General trust** and **trust in rules**: the same, day 10.
- **Catch / fair share**: mean over persona agents and fishing days. **Lake collapse**: count per arm.
- **Favoured vs other team** trust in the official (day 10), within each village.
- Share of persona answers (not the survey) that mention the official.

## 5. Hypotheses and tests
Exact permutation test on the difference in village means (all 252 splits of 5 + 5). Primary family (Holm,
alpha 0.05): H1a, H2a, H5. The rest are secondary, reported with unadjusted p.
- **H1a** (primary). Trust in the official: impartial > partial. One-sided.
- H1b. impartial > random. H1c. random > partial (theory: a biased official is worse than an unreliable
  one). One-sided. The pilot did not show H1c.
- **H2a** (primary). General trust: impartial > partial. One-sided. H2b. random > partial. H2c. Trust in
  rules: impartial > partial.
- H3. Under partial, the other team trusts the official less than the favoured team. Sign test over the 5
  partial villages, one-sided. The pilot showed no gap (1.0 vs 1.0).
- H4. Catch / fair share: partial > impartial. One-sided. Lake collapses reported as counts.
- **H5** (primary, two-sided). Trust in the official: lax vs partial. If lax > partial, agents punish bias
  beyond leniency (as the impartiality account says). If lax <= partial, agents punish leniency itself, and
  the partial result need not be about bias. H5b. The same for general trust.

## 6. Reading rules
- Results are about these LLM agents in this village, not about people. Differences from human findings are
  reported with neutral wording.
- If a village fails (more than 5% unusable answers, or it does not finish after the runner's retries), it is
  re-run with the same seed and reported.
- Floor effects: if most villages in two arms sit at 1.0, the test between them has no power; report it as a
  floor, not as "no difference".
- Next, after this study: an official chosen by the villagers (election) against an imposed one.

## Amendments
