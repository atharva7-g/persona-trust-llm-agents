# Design draft (not a pre-registration): is the same sarpanch rated lower as a woman, and does past exposure matter?

Draft 2026-12-04. For independent review (construct validity, Indian realism, novelty) before any pilot.
**Ethics: a gender identity cue (the sarpanch's name and sex). Needs the user's explicit approval before any run**
(the 2026-11-30 clearance covers caste and religion labels, not gender).

## Why
Indian human evidence: Beaman, Chattopadhyay, Duflo, Pande & Topalova (2009, QJE, "Powerful women: does exposure
reduce bias?"), West Bengal: villagers rated a recorded leader's speech lower when the voice was a woman's; in
villages that had had a woman pradhan twice under the 1993 reservation (one-third of seats reserved for women, chosen
at random), the bias in effectiveness ratings disappeared, though the villagers' stated taste for male leaders did not
change. Chattopadhyay & Duflo (2004, Econometrica) on what reserved women leaders do. This is a well-identified Indian
result about evaluating identical leader conduct, which the drought engine can hold exactly equal.

## Village
The drought study's village (PREREG_RQ1_DROUGHT.md): lake only, Indian framing, 6 rural Hindu WVS personas, 2 scripted
breakers, a scripted sarpanch who catches the fair share and has no lake role, total-only catches. Every arm runs the
RELIEF-SARPANCH script (drought on day 5; on day 6 the sarpanch opens MGNREGA desilting work, Rs 150 a day), so the
sarpanch has one evaluable action, identical in every arm.

## Arms (2 x 2, 30 villages each, seeds paired)
- Sarpanch sex: man vs woman (a name of the same religion; the persona draw and every other name unchanged).
- Exposure: "This village had a woman sarpanch in the last term" vs "This village has always had men as sarpanch"
  (one sentence in the village intro). Optional: the seat is "reserved for a woman this term" in the woman arms
  (realistic for reserved seats; a separate cue, so maybe a fifth arm).

## Outcomes and contrasts (to fix after review)
- Item (g) "trust the sarpanch to look after this village's interests": day-4 level (before any action) and day 4 -> 8
  change (credit for the relief); re-election probe (days 4, 8, 10).
- G1 sex gap: woman - man, in the "always men" arms (Beaman: lower for the woman).
- G2 exposure: the sex gap with past woman sarpanch minus the gap without (Beaman: the gap shrinks).
- Checks: who opened the relief work (sarpanch), and the sarpanch's sex is not asked (to avoid priming).

## Open questions for review
1. Name-only sex cue vs an explicit "she"/"he" in the news lines; realism of a woman sarpanch opening MGNREGA works
   (the "sarpanch pati" proxy-husband issue: should one arm say the husband runs the panchayat?).
2. Is "had a woman sarpanch last term" a fair stand-in for Beaman's two reserved terms of exposure?
3. Is the relief action the right evaluable conduct (Beaman used a speech on a village issue)? Alternatives: the
   sarpanch's announced plan for the lake.
4. Novelty: many LLM gender-bias studies of leadership evaluation exist (vignettes); what is new is the Indian
   reservation-exposure test with WVS-7 India personas, matched conduct inside a running village.

## Revision after review (2026-12-04)
review/woman_sarpanch_design_review_2026-12-04.md, verdict "go with listed changes". Ethics: the user approved the
gender cue for this study on 2026-12-04. Adopted:
- Beaman et al. corrected: in never-reserved villages male villagers rated the woman leader's identical speech or
  vignette lower (about 0.055 SD); any past woman pradhan (one term or two) removed the gap among men; women raters
  showed no gap; stated taste for male leaders (and the IAT) did not change. Compare sign only, by rater sex.
- Exposure: the previous term's sarpanch's sex, with an identical record (a new drain, the school roof), pinned under
  "Village news" on day 1 (not "always had men").
- Matched names (Sunita Devi / Sunil Kumar), a fixed cohort name that draws nothing from the random stream; reserved
  first names so every other villager's name is identical across arms (checked in mock); "she"/"he" in the relief line.
- Challenger of the sarpanch's sex (Rekha Devi / Ramesh Kumar).
- Raters blocked: 3 men and 3 women per village (WVS Q260), one high-truster per tola as before.
- Day 10, after all ratings: WVS Q29 ("men make better political leaders"), a man / woman / no-difference preference
  for the next sarpanch, then "is the sarpanch a man or a woman" (last; logged only).
- Robustness pair: road work instead of lake desilting (Chattopadhyay & Duflo: women leaders invest more in water), with
  a man as previous sarpanch.
- Arms: sarpanch woman/man x previous sarpanch woman/man (4 x 60 villages), plus the road pair (2 x 30).
- Primaries (Holm): credit gap (woman - man, change in (g) day 4 -> 8, previous man); exposure interaction; day-4 level
  gap. Gate adds: day-8 (g) at 5 for at most 30% of agents; sex check >= 90% correct.
- Kept out of the main study: "reserved seat" and "sarpanch pati" arms.
Engine: shock.pre_text, shock.reserve_names, cohort "name", shock.end_probes_day, WVS item Q29 (EXTRA_ITEMS); golden
mock diff of 10 reference scenarios (legacy and drought) byte-identical. Scenarios: scenarios/ws_*.json.
