# Design draft (not a pre-registration): is the landless "bystander" effect the news read back?

Draft 2026-12-02. Construct review 2026-11-30, action item 6 ("trust items asked in a separate prompt; a placebo news
arm for the bystander effect"). For independent review (construct validity, Indian realism) before any pilot.

## Why
Amaravati v2 (PLAN 2026-11-30): after the state's annuity delay is announced on day 7, landless villagers' trust in the
state falls by 0.50 from day 6 to day 8 vs 0.03 in control (p = .012, exploratory), more than owners who lose the
payment. The construct review flagged that this may be the news repeated back: the survey prompt carries the memory
digest, whose recent events include the announcement, so any announced bad news about the state may lower the rating
whether or not it bears on the rater.

## Arms (same village, persona draw, days and pooling window as amaravati2; only the day-7 news differs)
- CONTROL: no day-7 announcement.
- DELAY: the original annuity-delay announcement (a breach that touches owners).
- PLACEBO-NEUTRAL: an announcement of the same length about the state that is neither good nor bad for anyone in the
  village (e.g. the state renames the district office and moves it to a new building in the same town).
- PLACEBO-NEGATIVE: bad news about the state that touches no one in the village (e.g. a road project in another
  district is delayed by a year), to separate "bad news about the state" from "a broken promise to this village".
Optional fifth arm: DELAY with the survey asked in a separate prompt (below), if the review prefers a within-arm test.

## Survey in a separate prompt (the second control)
The trust survey is today asked with the full memory digest. Add a survey variant that asks the same items in a fresh
prompt holding only the persona, the village intro and a neutral line "It is day k." (no digest, no notes). Run both
survey versions on the same agents on days 6 and 8 (the digest version stays primary for comparability). If the
landless drop appears only with the digest, it is a read-back of the news; if it also appears in the bare prompt, the
agents' disposition changed.
Caveat for review: a bare prompt has no information about the delay at all, so a drop there could only come from
carried-over state, which the engine does not have (no hidden memory). The useful version may instead be "digest
without the day-7 line" vs "digest with it", i.e. a counterfactual-memory probe.

## Outcomes and tests (to fix after review)
- Primary: landless change in trust in the state, day 6 to day 8, by arm (8 landless per village is 2; 15-20 villages
  per arm). DELAY vs PLACEBO-NEGATIVE is the key contrast: is the bystander effect specific to a broken promise?
- Secondary: owners' change; the same on the separate-prompt survey; the counterfactual-memory probe.

## Indian realism
Amaravati annuity delays (2019-24) were statewide news; landless families in the capital villages received a pension
under the same scheme, so they are not pure bystanders. The review should judge whether a pension-delay arm (the
landless are touched) is needed to read the landless result at all.

## Open questions for review
1. Is PLACEBO-NEGATIVE the right control, and is the example plausible to a capital-region villager?
2. Bare-prompt survey vs counterfactual-memory probe: which isolates "read-back"?
3. Are landless villagers bystanders, given the scheme's landless pension?
4. n per arm from the v2 SD of the landless change.

## Revision after review (2026-12-02)
review/bystander_controls_review_2026-12-02.md, verdict "go with listed changes"; adopted:
- Dropped: the bare-prompt survey (no hidden state, so it identifies nothing). The counterfactual-memory probe is kept
  only as Stage A (it splits the effect into the day-7 line vs what follows from it; it cannot separate read-back
  from belief update). The testable question is relevance sensitivity: does trust respond to who the broken promise
  touches and what kind of news it is?
- Stage A ($0, no new villages): a paired probe on the logged day-8 prompts (about 440 control, 440 delay): insert each
  placebo line into control prompts; remove the day-7 line (and heard notes about it) from delay prompts.
- Stage B: 5 arms x 30 villages (2 owners + 2 landless per community): CONTROL, ANNUITY-DELAY and PENSION-DELAY (each
  with a private "your payment did not arrive" line for touched agents), BREACH-ELSEWHERE (housing-scheme payments in
  Srikakulam district delayed), NEUTRAL (state school exam dates moved by a week). All new arms pay the landless
  pension (Rule 16(3)); history text kept; Qwen3.6. A personal trust item (f) "keep its promises to you and your
  family" is added. Not used: the district-office and road texts (both loaded in Amaravati after 2019).
- Tests (Holm): S1 stake = landless-minus-owner change, PENSION-DELAY vs ANNUITY-DELAY (group x arm, within village);
  S2 content = ANNUITY-DELAY vs BREACH-ELSEWHERE on the landless; S3 = NEUTRAL vs CONTROL with an equivalence bound.
  Primary: change as a share of the room to move.
- Engine: new keys only (pooling.event with text / withheld payment / private line, pooling.pension,
  pooling.survey_personal); golden mock diff of every v2 and history prompt before and after.
- Pilot (2 villages per arm, not analysed) gate: parse < 2%; the event line in 100% of day-8 survey prompts; >= 80% of
  agents say correctly whether the news changed their own income; >= 70% read NEUTRAL as neither good nor bad (else
  swap the text once).
