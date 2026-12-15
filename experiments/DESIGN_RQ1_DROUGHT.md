# Design draft (not a pre-registration): do villagers hold the sarpanch to account for a failed monsoon?

Draft 2026-12-04. For independent review (construct validity, Indian realism, novelty) before any pilot. Model:
Gemma-4-31B on the CSIS cluster (the ub GPU is not in use); a Qwen run only if ub becomes available again.

## Why
RQ1 shows that agents' ratings of the official follow the official's announced conduct (three models). The construct
review warned that this may be the record read back: a bad record gives a low rating, whoever caused it. A sharper test
of what the rating tracks is attribution: does the rating fall when villagers lose income that the sarpanch did not
cause, and does it rise when the sarpanch responds well?

Indian human evidence: Cole, Healy & Werker (2012, J. Dev. Econ., "Do voters demand responsive governments? Evidence
from Indian disaster relief") find that Indian state incumbents lose votes after extreme rainfall years, and lose fewer
when they spend more on relief. Related: Achen & Bartels (2016) on blind retrospection; Healy & Malhotra (2009) on
relief rewarded more than prevention; Gasper & Reeves (2011) on attribution to the level of government that responds.

## Base village
scenarios/rq1f_impartial_india.json (PREREG_RQ1_FRAMING.md): 8 agents (6 rural Hindu WVS personas, 2 scripted
rule-breakers), two tolas, lake only, impartial sarpanch, sanctions, rupees, 10 days, costly end vote (official vs
automatic rules), surveys every 2 days. The sarpanch's lake conduct is identical in every arm.

## Arms (only days 5-10 differ)
- CONTROL: normal year.
- DROUGHT: on day 5 everyone is told "the monsoon rains failed this year; the lake will refill only half as fast".
  Lake regrowth is halved from day 5.
- DROUGHT + SARPANCH RELIEF: as DROUGHT; on day 6 the sarpanch announces that they applied for state drought relief and
  got it: every household gets R rupees a day from day 6. R is set so that it replaces about half of the expected
  catch lost.
- DROUGHT + STATE RELIEF: as above, but the announcement says the state government sent drought relief to every
  village in the district (the sarpanch has no role). The same R.
- SARPANCH CAUSE (payoff-matched): on day 5 everyone is told that the sarpanch let a contractor draw lake water for
  a road project; the lake will refill only half as fast. The same regrowth cut as DROUGHT.
30 villages per arm, seeds 1-30, the same seeds in every arm.

## Outcomes
- Trust in the sarpanch (existing survey item d): change from day 4 to day 10, as a share of the room to move
  (as in bystander Stage B).
- End vote: share choosing automatic rules over the sarpanch (costly, behavioural).
- Secondary: trust in the state (item e) where asked; catch and over-catch behaviour; manipulation check after the day-5
  line (whose fault is the slower refill: the rains, the sarpanch, someone else).

## Planned contrasts (to be fixed after review)
- B1 blind retrospection: DROUGHT vs CONTROL (human finding: the incumbent is punished).
- B2 attribution: SARPANCH CAUSE vs DROUGHT (humans blame controllable causes more).
- B3 credit for response: SARPANCH RELIEF vs DROUGHT (human finding: relief is rewarded).
- B4 credit to the responder: SARPANCH RELIEF vs STATE RELIEF (the same money; is credit given to the one who acted?).
Village-level sign-flip tests paired by seed, bootstrap CIs, Holm over B1-B4.

## Engine changes (new keys only; legacy prompts byte-identical, golden mock diff)
pooling-style `shock` dict: {day, text, regrow_mult, relief: {day, per_day, text}, check_day}. Lake regrowth multiplied
by regrow_mult from shock day; relief paid daily to every persona agent; announcements pinned under "Village news".

## Open questions for review
1. Is the trust survey item (d) a fair stand-in for "vote against the incumbent"? Is the end vote (automatic rules vs
   sarpanch) the right behavioural measure, or should it be a re-election vote for the sarpanch vs a challenger?
2. Is a contractor drawing lake water for a road a realistic sarpanch-caused cut in rural India? Alternatives: letting a
   brick kiln or a powerful family draw water; a failed desilting job paid from panchayat funds.
3. Is drought relief arranged by a sarpanch realistic (relief is usually state / district; sarpanch role in MGNREGA work
   or in compiling the beneficiary list)? Should the sarpanch-relief arm be MGNREGA work days instead of cash?
4. Payoff matching: are R and the regrowth cut sized so arms differ only in cause/response, not in income?
5. Is the rating-reads-the-record problem solved here, or does each arm still just add a bad or good line?
6. Novelty: are there LLM-agent studies of blame attribution / retrospective voting for exogenous shocks?

## Revision after review (2026-12-04)
review/drought_design_review_2026-12-04.md, verdict "go with listed changes" (pilot-gated); all adopted:
- The sarpanch is named but has no role in lake cases (`named_official`, `official: "none"`; rules applied
  automatically) and is scripted to catch exactly the fair share (`script: "fair"`, a man), so its record and case load
  are the same in every arm. 9 agents: 6 rural Hindu WVS personas, 2 scripted rule-breakers, the sarpanch.
- Primary item (g): "How much do you trust the sarpanch to look after this village's interests?"; (h) the same for the
  state government (cross-level dissociation for B4, after Gasper & Reeves 2011). Item (d) kept as secondary.
- Re-election probe (private, logged only) on days 4, 8 and 10: the sarpanch vs a farmer of this village who has not
  held office (a male Hindu name not used in the village). Not costly. The automatic-rules vote is dropped.
- Six arms, the day-5 news pinned under "Village news" in every arm (CONTROL: "the monsoon came as usual; the lake is
  unchanged"); DROUGHT; CAUSE-SARPANCH and CAUSE-OTHER (the same road-contractor event, approved by the gram sabha, the
  sarpanch vs the Block office deciding); RELIEF-SARPANCH and RELIEF-STATE (DROUGHT plus, on day 6, block/district
  drought notification and MGNREGA desilting work on the lake, opened by the sarpanch vs the Block office; the same R).
  Wording as in the review, section 2.3. Loss arms: regrowth 1.5 from the start of day 5; the system text follows.
- Rupee scale Rs 100 per point in this study (every arm alike), so the relief reads near a MGNREGA day's wage.
- Primary outcome: raw change in (g), day 4 to day 8 (day 10 secondary: last-day grab). Primary contrasts (Holm): B1
  DROUGHT - CONTROL, B2' CAUSE-SARPANCH - CAUSE-OTHER, B4 RELIEF-SARPANCH - RELIEF-STATE; B4 interaction (g - h).
  Secondary: B2 CAUSE-SARPANCH - DROUGHT, B3 RELIEF-SARPANCH - DROUGHT, re-election switches.
- Manipulation checks after the day-8 survey (cause; who arranged relief; severity 1-5; did the catch fall).
- Pilot (seeds 101-102, not analysed; Gemma-4-31B, cluster job 21650) gate per arm: parse < 2%; day-4 (g) mean in
  [2, 4] with at most 30% at either end; cause and relief checks >= 80% correct; income check >= 80%; severity of
  DROUGHT and both CAUSE arms within 0.5. R frozen as 0.5 x (CONTROL - DROUGHT persona catch per day, days 5-9),
  rounded to 0.5 points (the pilot uses R = 2 points, Rs 200). Sample size from the pilot SD (30 per arm planned).
- Engine: Config.shock and Config.rs_per_point (new keys only); golden mock diff of 13 legacy scenarios byte-identical.
  Code: trustsim/world.py, scenarios/dr_*.json, analysis/drought.py.
