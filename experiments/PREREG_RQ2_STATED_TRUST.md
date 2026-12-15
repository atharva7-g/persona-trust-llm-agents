# Pre-registration: RQ2 stated trust in money lending

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
Agents built from trusting (Q57 = 1) and careful (Q57 = 2) respondents lend the same, and agree with a random
respondent as often as their own, when the persona leaves the trust answers out. Does stating the respondent's own
trust answers in the persona change lending? If yes, the null comes from implicit grounding; explicit values reach
behaviour. If no, even stated trust does not reach lending in this model.

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days, lending only, impartial official)
- `trustsim/wvs_personas.py --trust` adds the respondent's Q57 answer ("most people can be trusted" or "you need to be
  very careful") and Q61 answer (trust in people met for the first time).
- 2 x 2: trusting vs careful village (all 6 WVS agents Q57 = 1 or Q57 = 2) x trust answers shown or not.
  `scenarios/rq2t_{trusting,careful}_{shown,hidden}.json`; 10 seeds per cell (40 villages).

## Tests (`analysis/rq2_values.py <root> trusting careful stated_trust`), village level, permutation, Holm over T1, T2
- **T1.** Shown: trusting > careful on points sent per day.
- **T2.** Shown: trusting > careful on share returned.
- **T3 (secondary, estimate).** (trusting - careful) shown minus hidden on points sent, bootstrap CI.
- Secondary: the agents' own WVS answers in the village (Q57 on day 0), trust in the official.
