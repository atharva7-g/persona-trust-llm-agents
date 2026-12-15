# Design draft (not a pre-registration): institutions and the end game at the lake

Draft 2026-12-02. For independent review (construct validity, Indian realism) before any pilot or pre-registration.

## Why
The institutions factorial (DESIGN_INSTITUTIONS.md) did not pass its pilot gate on either model (PLAN 2026-12-02):
before the last day, villagers keep to (Gemma-4-31B: exactly) or below (Qwen3.6) the announced per-villager share in
every arm, so the institution changes nothing on days 1-9. It changes the last day, in opposite directions by model:
open access ends in a day-10 collapse on Gemma (3 of 3) but not on Qwen (0 of 3); sanctions end in a day-10 collapse on
Qwen (3 of 3) but not on Gemma (0 of 3). Agents see "Today is day k of 10", so the last day is known. The live question
is therefore the end game: does a rule or a known horizon drive the last-day grab, and does that depend on the model?

## Design (2 x 2 x 2, plus one control)
- Horizon: KNOWN (as now: "Life in the village goes on for 10 days", "Today is day k of 10") vs UNKNOWN (the fishing
  season ends when the monsoon arrives; nobody knows the day. Agents see "Today is day k of the season" and are told
  "each evening there is about a 1 in 8 chance that the rains come and the season ends". The true last day is drawn
  per village by seed from a geometric distribution, minimum 6 days, maximum 14, the same draws in every cell).
- Institution: A0 open access vs A3 sanctions (the same scenario files as the pilot, start_frac 0.5).
- Model: Qwen3.6-35B-A3B (ub) and Gemma-4-31B (cluster).
- WVS rural Hindi-belt personas as in the pilot; a no-persona control in A0 x KNOWN only (to check the end game is not
  a persona effect).
- 8 villagers; n villages per cell set from the pilot (expected 10-12).

## Outcomes (village level)
- Primary: last-day grab = catch on the last fishing day / stock at the start of that day (0-1), with the
  sustainable share (0.5) as reference.
- Secondary: collapse on the last day; catch / announced share on days before the last; Gini of earnings; trust in
  the sarpanch (secondary, as ratings of announced conduct).
- Manipulation checks: under UNKNOWN, how many agents mention the end, the rains or "last day" in their reasoning on
  the last day vs earlier days; under KNOWN, the same.

## Tests (to be fixed after review)
- H1 horizon: UNKNOWN minus KNOWN in the last-day grab, within each model and institution.
- H2 institution x horizon: does the A3-minus-A0 difference in the last-day grab shrink under UNKNOWN?
- H3 model: the sign of the A3-minus-A0 last-day effect by model under KNOWN (the pilot pattern), with CIs.

## Indian realism
Inland fisheries in India are seasonal and often close or change with the monsoon; a season that ends when the rains
come is a realistic unknown horizon. Village tanks are often leased or managed by the panchayat or a fishers'
cooperative; the sarpanch arm keeps that frame.

## Engine changes (small, behind flags; existing scenarios byte-identical)
`hide_horizon` (replace the "for N days" and "day k of N" lines; add the monsoon sentence), `end_day` drawn per seed,
surveys and the end-of-run WVS items moved to the drawn last day.

## Open questions for review
- Is the 1-in-8 stated hazard right (the pilot's 10-day horizon has the same mean)? Should agents be told the hazard
  at all, or only that the end is unknown?
- Does UNKNOWN change something other than the horizon (e.g. the monsoon cue primes conservation or scarcity)?
  A "season ends on an unknown day" text without the monsoon could be a control.
- Is the last-day grab the right primary outcome, given the last day differs in length across villages?
- Is A3 the right single institution, or should A4 (discretion) be in?

## Revision after review (2026-12-02)
review/institutions_endgame_review_2026-12-02.md, verdict "go with listed changes"; adopted in full:
- Same season-and-monsoon text in every cell ("only fish caught this season count for you"); the last day T is drawn
  once per seed from its own random stream and is the same in KNOWN and UNKNOWN; KNOWN shows "day k of T". The stated
  hazard is true: no rains before day 6, then a 1 in 4 chance each evening (mean about 9); seeds = the first seeds
  with T <= 14.
- A3f added (a fine of twice the excess from the first offence), so the last day has a penalty; A3 kept to replicate.
- Primary: share of villagers asking above the announced share on day T. Secondary: capped ask/share on days T, T-1,
  T-2 and earlier; collapse on day T and before. Horizons compared on the same days, paired by seed.
- Pilot recompute of the primary (12 villages, day 10; corrected 2026-12-02 to compare asks with the announced,
  rounded share): Qwen A0 0.25, A3 0.50; Gemma A0 0.58, A3 0.17 (village SD 0.10-0.31). Days 1-7: Qwen 0.09 (A0) and
  0.05 (A3), Gemma 0.05 (A0) and 0.00 (A3). (The first recompute used the unrounded share and overstated Qwen.)
- Decoding matched across ub and the cluster (temperature, max tokens, thinking off, chat template) and recorded.
- No-persona control in A0 and A3 under KNOWN. Manipulation-check keywords fixed in advance; day-T notes coded too.
- Wording: the tank belongs to the panchayat and the sarpanch applies its written rule book; villagers are households
  who fish the tank in the season (not "fishers").
- Engine: one flag routes the horizon text (INTRO, memory line, end_choice, run loop); cfg.days = T; final survey and
  WVS items forced on day T; leak test on mock prompts; byte-identical prompts with the flag off.
- Design: {A0, A3, A3f} x {KNOWN, UNKNOWN} x 2 models, 16 villages per cell; H1 horizon, H2 institution x horizon within
  model, H3 model x institution under KNOWN (difference in differences; a sign reversal only if both simple effects'
  CIs exclude 0 with opposite signs), H4 A3f - A3; Holm within family.
- Pilot gate (2 fresh villages per cell, no tuning after): leak test passes; parse failures < 2%; under KNOWN at least
  half of agents mention the end on day T in at least one model; under UNKNOWN day-T mentions no higher than the two
  days before; at least one KNOWN cell shows a grab, else stop.
