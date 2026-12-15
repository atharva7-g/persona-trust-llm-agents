# Pre-registration: one example per RQ (lake-only village for RQ1, lending-only village for RQ2)

Written 2026-11-29, before any model run of these designs. Frozen by the git commit that adds this file; later changes go
in "Amendments". Why: one clear example per RQ (RQ1 = fishing with rules and rule-makers;
RQ2 = values in money lending). Our villages so far mix both activities, and the official decides lake sanctions and
lending refunds together.

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days, WVS-7 India agents, WVS items on days 0 and 10)
- `activities` in `trustsim/world.py` removes the other activity from the rules text, the official's remit and the day.
- **E1, RQ1 lake only** (`scenarios/ex1_lake_{impartial,partial,lax}.json`): the stage 2 village (per team one Q57 = 1
  respondent and two at random, plus a scripted rule-breaker), fishing every day, no lending, notes to anyone. 10 seeds
  per arm (30 villages).
- **E2, RQ2 lending only** (`scenarios/ex2_lend_{trusting,careful}_{impartial,partial}.json`): all 6 WVS agents from
  respondents with Q57 = 1 (trusting) or Q57 = 2 (careful), lending only; the official decides refunds only. 10 seeds per
  cell (40 villages).

## Tests (village level, permutation, Holm within each study)
- E1 (`analysis/rq2_stage2.py`): **E1a** impartial > partial and **E1b** impartial > lax on day-10 trust in the official.
  Secondary: catch / fair share by arm; lake survival; general trust.
- E2 (`analysis/rq2_controls.py`, part C2): **E2a** trusting > careful on points sent; **E2b** trusting > careful on general
  trust (village survey, 1-5). Labels permuted within the official arm. Secondary: share returned; day-0 Q57 (manipulation check); impartial > partial on
  trust in the official; stated trust in strangers (Q61) vs points sent.

## Reading
- E1a, E1b supported: the rule-maker effect stands in the lake alone. E2 null: survey values do not carry into lending even
  when lending is the only activity. E2 supported: values reach lending once it is not mixed with the lake.

## Amendments

### Amendment 1 (2026-11-29, after the E1 run, before any E1 result was used): rerun E1
In lake-only villages the survey parser rejected ratings of people the agent had talked with but not dealt with, so
most E1 surveys fell back to defaults and the trust measures are invalid. The parser now ignores such ratings. E1 is
rerun unchanged (same scenarios and seeds) into `results/world/wvs_ex1_lake_v2`; the first run's fishing data are kept
but not used for the tests.
