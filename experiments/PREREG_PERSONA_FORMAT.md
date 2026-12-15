# Pre-registration: does the persona format make agents match their own respondent? (step 1)

Written 2026-12-02, before any run. Design: review/persona_format_review_2026-12-01.md section 4; build checked by
review/persona_format_build_review_2026-12-02.md (go with changes; all high and medium items adopted, see Deviations).
Frozen by the commit adding this file together with experiments/persona_format.py and analysis/persona_format.py.

## Why
The Gemma-4-31B persona context test (PLAN 2026-12-02) found individual fidelity near zero in every context
(own minus shuffled-within-state agreement +0.002 to +0.011). Step 1 asks whether any persona format carries more of
the person.

## Design (experiments/persona_format.py; texts frozen in that file)
- Respondents: 600 WVS-7 India respondents with a valid profile, round-robin over state x urban/rural cells (fixed
  seed). The same respondents in every arm.
- Arms (system prompt; independent calls):
  F0 "You are an adult living in India." | F0F4b F0 + "Answer as this person, not as an AI assistant." |
  F1 the demo() fields at exact values (age, sex, place, state, education, job, income step) | F2 the current profile |
  F3 the F2 facts reworded as connected prose (a same-facts rewording, not a backstory) | F4a F2 + a face-to-face
  interview cue ("an interviewer from a survey organisation ... writes down the number of your answer") |
  F4b F2 + the anti-assistant sentence. All arms except the two F4b arms end with "Answer as this person would."
- Survey: WVS-7 master questionnaire wording, in order: Q57, Q58-Q63, and the full confidence battery Q64-Q81 (India
  adaptations: Q64 names temples, mosques, churches and gurdwaras; Q71 "The government (in New Delhi)"). Only the 12
  targets are scored (Q57-Q63, Q69-Q73). Answer: a few sentences, then a JSON object. Temperature 1, k = 3 samples
  per respondent x arm, max 900 tokens, up to 3 attempts; a call counts if at least 10 of the 12 targets parse.
- Models: Qwen3.6-35B-A3B (ub) and Gemma-4-31B (cluster) are the two primary models. 12,600 calls per model.

## Measures and tests (analysis/persona_format.py)
- P1 primary, individual fidelity. Per respondent and item: mean over the k samples of (answer == own answer), minus
  the same mean against the other respondents of the same state (leave-one-out average). Macro-average over the 12
  items, then over respondents. Contrasts F3, F4a, F4b minus F2, paired by respondent, one-sided sign-flip
  (10,000 flips), 90% bootstrap CI by respondent, Holm over these three, per model.
  Success for an arm: diff >= +0.02 with the 90% CI above 0, on Qwen3.6 and on Gemma-4-31B each on its own.
  F0's own P1 is a placebo check (expected 0). F1 and F0F4b vs F2 are descriptive.
- P2 calibration. Sum over Q69-Q73 of the Wasserstein-1 distance between the agents' answers and the same sampled
  respondents' own answers (unweighted; a version weighted back to the file, W_WEIGHT x file cell size / sample cell
  size, is reported too). Percent change vs F2 with a 90% bootstrap CI by respondent. Success: a reduction of at least
  25% with the CI excluding 0, on both models.
- P3 (report). Items (of 12) where the agent's modal answer over k (ties broken at random) matches the respondent
  more often than the state x urban cell mode, and than a draw from the cell distribution.
- P4 demand control. (F4b - F2) minus (F0F4b - F0) on the Q69-Q73 mean, paired by respondent. If its 90% CI includes
  0, the sentence shifts answers by the same amount with and without a persona, and any F4b effect is described as an
  effect of the instruction, not of the persona.
- Guardrails (secondary, for any arm that passes P1 or P2): the state SD ratio (SD of state means of Q69-Q73, agents /
  respondents) must not fall by more than 10% vs F2; P1 must not fall by more than 0.03 for any education band or for
  urban or rural respondents.
- Also reported: missing target rates by arm; P1 by interview language (descriptive; Hindi, Bengali, Marathi and
  English interviews all answered here in English).

## Gate for step 2
An arm passes if P1 succeeds on both models, or if P2 succeeds on both models with no guardrail broken. In the second
case step 2 is called a calibration robustness check. Step 2 (rerun two or three headline persona studies with the
passing format) gets its own pre-registration. Existing results stay as pre-registered.

## Deviations from the design review
- F1 states exact values where demo() uses bands (age, education, income); F1 is a word-for-word subset of F2, so F2
  minus F1 isolates the extra F2 fields.
- F3 is a same-facts rewording, not an LLM backstory (no F3b, no Hindi arm in step 1).
- Sampling is round-robin by state x urban/rural, not WVS-weighted; P2 compares with the same sampled respondents and
  reports a reweighted version.
- The shuffle stratum is state (as in the earlier review and the persona context test), leave-one-out.

## Reading
Results describe what each model does with each prompt format, not the respondents. A null P1 on both models means the
formats tried here do not make agents carry their own respondent's trust answers; it is reported as such.
