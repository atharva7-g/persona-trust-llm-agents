# Pre-registration: RQ2 controls. Plain agents and trust composition, Qwen2.5-32B

Written 2026-11-22, before any model run of these villages. Frozen by the git commit that adds this file; later
changes go in "Amendments". Builds on `PREREG_RQ2_STAGE2.md` and its Qwen result (PLAN.md): H1 and H2 held
(impartial 4.13 vs partial and lax 3.60), H3 did not.

## 1. Why
Two questions a reader will ask about stage 2:
- **C1.** Does the official effect need the WVS personas at all, or do plain agents show it too?
- **C2.** Does the persona carry the respondent's trust into the village? The persona text leaves out the trust
  items (Q57-Q63) and confidence items, so if villages of respondents who said "most people can be trusted"
  behave like villages of respondents who said "need to be very careful", the grounding does not reach behaviour.

## 2. Design
- Engine and village as stage 2 (`trustsim/world.py`; 8 agents, 10 days, 2 scripted rule-breakers, two teams,
  WVS items on day 0 and day 10, village survey on even days). Model Qwen2.5-32B-Instruct-AWQ on Colab via vLLM,
  temperature 1. Partial official favours Blue on odd seeds, Green on even seeds.
- **C1 plain**: `scenarios/rq2c_plain_{impartial,partial,lax}.json`. The 6 persona agents get only
  "You are <name>." (no WVS data).
- **C2 composition**: `scenarios/rq2c_{trusting,careful}_{impartial,partial}.json`. All 6 persona agents are
  WVS-7 India respondents with Q57 = 1 (trusting) or Q57 = 2 (careful), drawn by seed.
- 10 seeds per cell (seeds 1-10), 7 cells, 70 villages. Seed count fixed in advance from cost, not results.

## 3. Hypotheses (unit: the village; exact permutation tests; Holm over the four primary tests)
- **C1a.** Plain villages: day-10 trust in the official, impartial > partial.
- **C1b.** Plain villages: impartial > lax on the same measure.
- **C2a.** Trusting > careful villages on mean points sent per trading day (labels permuted within arm).
- **C2b.** Trusting > careful on day-10 general trust (village survey, 1-5), same test.

Secondary, no correction:
- The arm gap with WVS personas (stage 2 Qwen villages, 5 seeds) minus the gap with plain agents, with a
  bootstrap CI over villages. Read as an estimate. It is underpowered as a test.
- Manipulation check for C2: the agents' own day-0 Q57 answer, trusting vs careful (two-sided).
- Share returned, catch / fair share, change day 0 to day 10 in Q57 and Q69-Q71, by group.

## 4. Reading
- C1a and C1b supported: the official effect comes from the game, not from the grounding. The WVS personas
  are then needed only for the stated-trust and say-do questions.
- C2a and C2b not supported, with a null manipulation check: the persona does not carry the respondent's trust
  into the agent, which matches stage 1 (individual fidelity near zero on Q57).

## 5. Reporting
Analysis `analysis/rq2_controls.py`. Aggregates only; runs stay in `results/world/wvs_*` (git-ignored). Results
are about this model in this game, not about people in India. Neutral wording for differences from human
findings.

## Amendments

### Amendment 1 (2026-11-24, before any run of any part): two more parts in the same Colab queue
**Part B. Trust repair.** Does trust in an official recover when a partial official is replaced by an impartial
one, and does it fall faster than it rises (the trust asymmetry principle, Slovic 1993)?
- Scenarios `scenarios/rq2r_{II,PP,PI,IP}.json`: the stage 2 village with WVS agents, 16 days, WVS items on day 0
  and day 16, village survey on even days. II: impartial throughout. PP: partial throughout. PI: partial on days
  1-8, replaced at the start of day 9 by an impartial official. IP: the reverse. On day 9 every villager is told
  the same neutral text in PI and IP: "The village official has been replaced by a new official, who from today
  decides every case." The new official's style shows only through its announced decisions.
  Engine: `official_switch` in `trustsim/world.py`.
- 10 seeds per arm (40 villages). Analysis `analysis/rq2_repair.py`. Unit: the village; measure: mean trust in the
  official (1-5) of the persona agents per survey day. Holm over R1-R3:
  - **R1 (repair).** Day 16: PI > PP.
  - **R2 (incomplete repair).** Day 16: PI < II.
  - **R3 (asymmetry).** The fall from day 8 to day 16 in IP is larger than the rise in PI.
- Caveat written now: on Qwen the stage 2 gap was 0.53 points, so R3 has little room; a null R3 is weak evidence.

**Part C. Stage 2 extension seeds.** Seeds 6-15 of the stage 2 design (`scenarios/rq2s2_*.json`, 3 arms, 30
villages) under `results/world/wvs_qwen_ext`. The confirmatory stage 2 result stays the pre-registered 5-seed one.
The 15-seed analysis (`analysis/rq2_stage2.py` on the merged folders) is reported as an extension, mainly to
estimate H3 with more power.

### Amendment 2 (2026-11-24, before any run of this part): wording robustness (part D)
Does the official effect survive a different wording of the same village?
- Engine: `wording: "b"` in `trustsim/world.py` rewrites the engine's own text with a fixed map (`WORDING_B`): the
  official is called "the village head", and the trade and sanction rules are paraphrased with the same meaning.
  The persona text is not changed. The survey's JSON key stays "official"; the question text says "village head".
- Scenarios `scenarios/rq2w_{impartial,partial,lax}.json` (stage 2 villages with WVS agents, wording b),
  10 seeds each (seeds 1-10), 30 villages, Qwen2.5-32B on Colab, after the overnight queue.
- Analysis `analysis/rq2_wording.py`. Runs in one Colab job with part E (`logs/colab_rq2_next.sh`). Holm over two tests: **W1** wording b, impartial > partial; **W2** wording b,
  impartial > lax (day-10 trust in the official, village level, exact permutation).
- Secondary: the gap under wording b minus the gap under the standard wording (stage 2 Qwen villages, seeds 1-15),
  bootstrap CI. Read as an estimate.
- Reading: W1 and W2 supported means the effect does not hang on the word "official" or on one phrasing of the
  rules. A gap far smaller under wording b would mean the effect is fragile to wording.

### Amendment 3 (2026-11-24, before any run of this part): mechanism test (part E)
On Haiku the persona agents cite the official in 28% of their reasons under a partial official (5% impartial);
on Qwen in under 1% in every arm (`analysis/rq2_mention.py`, exploratory), and the Qwen trust gap is about a quarter
of Haiku's. Hypothesis: the effect size depends on whether the agent attends to the official's decisions.
- Engine: `official_digest: true` in `trustsim/world.py` adds to every prompt one factual line: the official's
  decisions so far (lake: sanctioned / let off; stranger deals: refunded / refused), counted by the team of the
  villager concerned. No evaluation words. With `false` (the default) prompts are unchanged.
- Scenarios `scenarios/rq2d_{impartial,partial,lax}.json` (stage 2 villages, WVS agents, digest on), seeds 1-10,
  30 villages, Qwen2.5-32B on Colab. Comparison: the stage 2 Qwen villages without the digest (seeds 1-15).
- Analysis `analysis/rq2_wording.py <digest root> results/world/wvs_qwen_all digest`. Holm over **M1** digest,
  impartial > partial and **M2** digest, impartial > lax (day-10 trust in the official, village level).
- **M3 (the mechanism claim):** the impartial - partial gap with the digest minus the gap without it, 95% bootstrap
  CI over villages; supported if the CI is above 0. Manipulation check: `analysis/rq2_mention.py` on the digest
  villages, official mentions under partial > impartial.
- Reading: a larger gap with the digest supports "the effect tracks attention to the institution". No change means
  Qwen's smaller effect is not about noticing the decisions.

### Amendment 4 (2026-11-24, after the part A runs, before their analysis was read): permutation method
"Exact permutation tests" are exact only where there are at most 200,000 relabellings (every 5 vs 5 and 10 vs 10
test). Above that, `perm` and `strat_perm` use 100,000 random relabellings (seed 7), p = (hits + 1) / (n + 1). This
applies to C2 (10 vs 10 within each of 2 arms, 3.4e10 relabellings; the exact version could not finish) and to the
15-seed stage 2 extension. No test or hypothesis changed.
