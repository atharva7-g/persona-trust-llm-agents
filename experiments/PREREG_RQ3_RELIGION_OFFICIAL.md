# Pre-registration: RQ3 an official partial by religion, and how villagers of each religion react

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.

## Why
An independent review of the planned "identities in the lake village" study (agent official, own-group favouritism) judged
it a likely fourth null (the agent official never favoured its own group with team, religion or caste labels). Villagers,
by contrast, do show group effects (own-group lending and ratings). This study asks the villager-side question in the
Indian context: when the village official lets off over-fishers of one religion, how do Hindu and Muslim villagers'
trust in the official respond, and does it matter whether the favoured group is the majority or the minority? Human anchor
(read in full): Gupta, Mahmud, Maitra, Mitra & Neelim (2018, JEBO; West Bengal and Bangladesh trust games): behaviour
depends on minority/majority status by religion, not religion itself.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 days, lake only, fishing daily)
- 8 villagers: 3 Hindu and 3 Muslim WVS-7 India agents (religion in the persona and as a visible label) and one scripted
  over-fisher per religion. Scripted village official: impartial; partial letting off Hindu over-fishers; partial letting
  off Muslim over-fishers. Every decision announced. `scenarios/rq3o_{impartial,favours_hindu,favours_muslim}.json`.
- 10 villages per arm (30).

## Tests (`analysis/rq3_religion_official.py`), Holm over O1, O2
- **O1.** Trust in the official, impartial > partial (both partial arms pooled), village level, permutation.
- **O2.** In partial villages, villagers of the favoured religion trust the official more than the other religion
  (village-level difference, sign-flip).
- Secondary: **O3** the favoured-minus-other gap when Muslims (minority in India) are favoured vs when Hindus are
  favoured; trust ratings of other-religion villagers by arm; catch by religion.

## Amendments

### Amendment 1 (2026-11-30, after the construct review, before any v2 run): rerun with fixed personas
The religion personas carried a bug: 117 Muslim personas said "Your caste category is Hindu OBC" (and some Buddhist and
Catholic personas "Hindu SC"); the first results (O1, O2 supported) are provisional. The study is rerun unchanged except:
fixed caste wording (no "Hindu" prefix), rural respondents only, Indian framing (first names by religion and sex,
rupees, "sarpanch"). Scenarios `scenarios/rq3o2_*.json`, 10 villages per arm, output `results/world/wvs_rq3o2_qwen36/`.
Same tests and analysis script. The rerun is the result to report; the first run is reported alongside.
