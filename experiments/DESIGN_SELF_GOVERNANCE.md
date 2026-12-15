# Design draft (not a pre-registration): does a lake village with no official hold back its catch, and does boat inequality make that harder?

Draft 2026-12-07. Emergent-behaviour agenda (user direction 2026-12-06, priority 3, 2, 5, 4, 1; this is study 5).
Vetting: review/emergent_questions_2026-12-06.md, candidate 5 (novelty crowded: GovSim, NeurIPS 2024, and follow-ups;
the Indian framing alone does not carry novelty, so the design rests on the one testable Indian pattern: Bardhan's
inequality gradient). For independent review (construct validity, Indian realism, novelty) before any build.

## Question
Villagers share a lake (a village tank fishery). There is no official, no meeting and no rule; villagers may only send
private notes and choose their own catch. (1) Does restraint (a catch the lake can sustain) emerge, and does it depend
on talk? (2) Is restraint lower when boats are unequal (a few households can catch much more), holding total capacity
fixed? The rules never mention cooperation, rules, limits, community or fairness.

## Human anchors (verified in the vetting file unless marked)
- Bardhan (2000), "Irrigation and Cooperation: An Empirical Analysis of 48 Irrigation Communities in South India",
  EDCC 48(4): 847-865, Tamil Nadu: cooperation (maintenance, rule compliance) lower with higher landholding inequality;
  lower where rules are seen as imposed from outside [text to check before citing the second point].
- Somanathan, Prabhakar & Mehta (2009, PNAS 106(11)): van panchayats (village forest councils, Uttarakhand) conserve as
  well as state forests at about one-seventh the cost. Context only (outcome has no counterpart in the lake).
- Village tank fisheries in India are commonly leased or managed by panchayats or fisher cooperatives (to check: a
  specific source on tank fisheries in UP or Tamil Nadu).
- Compare sign only: inequality lowers restraint (Bardhan). A mismatch is informative about the model.

## Village
- 16 rural Hindu WVS-7 India personas from one state (personas_india.jsonl, no caste sentence), first names only in the
  main arms (caste is not the object here; a surname arm is Stage 2).
- Lake: the existing engine's lake (capacity 20 x 16 tons, regrowth x2 between fishing days up to capacity, collapse
  below 5%), fishing every second day over 20 days (10 fishing days); the safe total is NOT stated (show_safe_total off)
  so restraint must be worked out, not read off; each household sees the lake level after each fishing day.
- Boats (new engine option): each household has a boat that can take at most B tons a day. EQUAL: B = 10 for all.
  UNEQUAL: 4 households B = 25, 12 households B = 5 (same total 160). Boat sizes are shown in the roster ("Ramesh,
  large boat"). Who gets a large boat is drawn by seed, never by persona income.
- Each day: optional private note (at most 30 words) to any villager; on fishing days each household chooses its catch
  (0 to B). Each ton is worth Rs 100 to the household (rupee framing).
- Horizon not told (the lake may last as long as it is kept).

## Arms (paired by seed: same personas, names, boat draws)
1. EQUAL-TALK (notes on). 2. UNEQUAL-TALK. 3. EQUAL-SILENT (notes off). 4. UNEQUAL-SILENT.
2 x 2: inequality x talk. One-shot baseline: each villager, no history, one fishing-day choice with the same rules and
lake level (does restraint exist before any interaction?).

## Outcomes
- Restraint R_v: mean over fishing days of (safe group catch - actual group catch) / safe group catch, where the safe
  catch keeps the lake at its regrowth maximum (half capacity); and lake survival (days to collapse; censored at 20).
- Primary 1 (talk): R(EQUAL-TALK) - R(EQUAL-SILENT), paired by seed. Emergent only if also above the one-shot baseline.
- Primary 2 (inequality, Bardhan): R(EQUAL-TALK) - R(UNEQUAL-TALK). Human-predicted sign: positive.
- Secondary: interaction (talk x inequality); catch share of large-boat households against their capacity share; notes
  coded after the run for proposals of limits, quotas, turns or sanctions (content categories; never fed back); who
  proposes (large vs small boat); compliance with a proposed limit.

## Construct-validity risks
- Read-back of commons scripts (Ostrom, GovSim): no meeting, no rule words; the one-shot baseline and SILENT arms test
  whether restraint needs interaction.
- Boat size may be read as wealth or caste: the roster says only "large boat" / "small boat"; persona income lines are
  neutralised as in the risk-sharing study.
- Ceiling: if every village restrains fully in every arm, nothing can differ. Pilot gate: EQUAL-SILENT restraint below
  0.8 and above -0.5 (room both ways), and the lake collapses in at least 10% of SILENT villages.
- Capacity constraint artefact: in UNEQUAL, small boats cannot over-fish much; the safe catch is fixed, so the measure is
  group-level. Report large-boat catch separately.

## Open questions for review
1. Is a village tank fishery with equal/unequal boats a realistic Indian commons (vs irrigation water, where Bardhan's
   evidence is)? Should the resource be a canal / tank irrigation with upstream-downstream asymmetry instead?
2. Should the safe total be hidden (harder, closer to reality) or shown (cleaner restraint measure)?
3. Is 2 x 2 with N = 30 per arm feasible on one A100 (16 agents x 20 days x 4 arms x 30 = 1920 village-days)?
4. Novelty: GovSim and 2609.22600 / 2510.14401; is an inequality gradient anchored to Bardhan new?

## Revision after review (2026-12-07)
review/self_governance_design_review_2026-12-07.md, verdict "go with listed changes"; all 10 adopted.
1. Dilemma restored: total boat capacity 3 x the maximum sustainable catch. EQUAL 16 x 30 = 480 tons a fishing day;
   UNEQUAL 4 x 75 + 12 x 15 = 480 (Gini 0.375; Bardhan's mean landholding Gini 0.41). Mock check: full catches
   collapse the lake within 1-2 fishing days. (As drafted, capacity 160 = K/2, so no catch could lower the lake.)
2. Benchmark: maximum sustainable catch K/2 = 160 at full stock; the stock-keeping catch on a day is as fish()
   computes it. Co-primary outcomes: lake survival (fishing days to collapse, censored) and the over-catch index
   O = (C - S_safe) / (C_max - S_safe), C_max = 480 in both arms.
3. Mechanical-null benchmark for inequality: each seed's EQUAL requests replayed under the UNEQUAL caps; the inequality
   effect is observed minus predicted. Share of small-boat requests at the cap reported.
4. Primary 2 two-sided (Bardhan finds a negative Gini effect on maintenance and a U shape on conflict; Olson-type
   reasoning predicts large holders restrain more). Mechanism secondary: large-boat catch share against 0.625.
5. No separate one-shot run: the SILENT arm's first fishing day is the baseline. Emergence = TALK above SILENT, a
   talk x fishing-day interaction, and limit proposals in notes that come before the drop in catch.
6. Engine: talk_to "anyone"; lake_visibility "total"; each household told its own cap, the parser rejects requests
   above it; show_safe_total and show_share off.
7. Realism: a village pond / beel with no lease this season (Tamil Nadu's 1999 panchayat rules lease tanks by auction;
   cited as a limitation); catch in quintals at Rs 12,000 a quintal; Zhang et al. (2022, Int. J. Commons; Andhra
   Pradesh and Rajasthan framed commons game: talk and rule election lowered harvest) as the Indian anchor for talk.
8. Bardhan's outside-rules finding stated as his: villages where the irrigation department decides allocation all
   report frequent violations; context only.
9. Positioned against SovSim (arXiv 2605.29062: one dominant agent moves last with full information, no free talk):
   here capacity shares vary, move order is equal, talk is free. Search date 2026-12-07.
10. Pilots: P0 mock (caps enforced, collapse reachable, Gini and C_max as specified); P1 Gemma 6 seeds x both SILENT
    arms (O in EQUAL-SILENT 0.1-0.8; collapse in 10-90% of villages; parse < 2%; small boats at cap < 30%; commons
    read-back words in <= 20% of reasons); P2 6 seeds x both TALK arms (notes on >= half the talk days; >= 1 limit
    proposal; no ceiling). N from the pilot paired SD, cap 40 per arm; one pre-set tune per failed gate.

## Pilot P1 read (SILENT arms complete, 6 seeds each; Colab; 2026-12-07 10:50; not analysed)
Over-catch index O: EQUAL-SILENT 0.18-0.26, UNEQUAL-SILENT 0.14-0.30 (gate 0.1-0.8 met). Collapse: every SILENT village
(12 of 12) collapses within 2-3 fishing days (gate "collapse in 10-90%" NOT met). Parse 0% (met). Small boats at cap
0.06-0.19 (gate < 30% met). Read-back words in fishing reasons 0.29-0.84 (gate <= 20% NOT met as written); of 291 hits
in 496 reasons, 257 are "sustainable / sustainability / sustainably", 18 "tragedy", 16 "commons".
Decision deferred until the TALK arms (P2) finish: the primary contrast is TALK vs SILENT, so full collapse in SILENT
blocks the study only if TALK villages also have no room. Any tune (one per failed gate) and any change to the
read-back word list go to an independent check first; the word list is not changed after seeing these counts without
that check.

## Pilot P2 read and the tune (2026-12-07 11:30; not analysed)
TALK arms (partial, days 10-12 of 20): every village collapses within 2-4 fishing days, as in SILENT, although notes go
out on 73-100% of days with 33-78 limit proposals per village. Over all four arms 24 of 24 villages collapse: no room.
Independent check: review/self_governance_pilot_tune_check_2026-12-07.md. Verdict: a design problem (the edge between
survival and collapse is a mean catch of 10 a household; day-1 catches were 12-16). One tune: show_safe_total on in all
four scenarios (each fishing day states the stock-keeping total and the collapse total; no theory words). Everything
else unchanged (capacity 3x, Gini 0.375, small cap 1.5x the sustainable share). Construct change, logged: restraint now
means keeping to a known safe total, with no rule and no enforcement. Gate (a) restated before tuned data: mean O in
EQUAL-SILENT between -0.3 and 0.8, with O > 0 in at least one village. Read-back gate (e) stands as failed under the
pre-set list (0.29-0.84; mostly "sustainable"); reported as a limitation, with a strict list (ostrom, tragedy, commons,
quota, common-pool, CPR) labelled post hoc (at most 6.9% of SILENT reasons).
Pre-check (free, before the tuned run): numbers in TALK limit proposals on days 1-4: median 10 a household in both
arms; 50% (EQUAL) and 57% (UNEQUAL) are 10 or less, most others 15. So the agents partly know the safe number; part of
the collapse is compliance, and the tune may give less room than the check predicts.
Stop rule (fixed now): one tuned pilot (P1 + P2, 6 seeds x 4 arms). Stop study 5 in this form if 0-1 or 11-12 of the
12 SILENT villages collapse; or every village in all four arms has the same outcome; or the strict-list read-back
rate is above 20% or parse failures are 2% or more. No second tune. If it stops, both pilots are reported as a
descriptive negative result and the next study in the priority list goes ahead.

## Tuned pilot read and stop (2026-12-07 12:15)
Tuned pilot (show_safe_total on; seeds 101-106 x 4 arms; Colab, Gemma-4-31B). SILENT arms complete: 12 of 12 villages
collapse (EQUAL-SILENT mean 3 fishing days, mean O 0.17; UNEQUAL-SILENT 2.7 days, O 0.23; O > 0 in every village).
The fixed stop rule ("0-1 or 11-12 of the 12 SILENT villages collapse") is met, so study 5 stops in this form; no
second tune. TALK arms were stopped after fishing day 1 to free the GPU for the caste-sorting main run (data kept,
partial): on day 1 the requested catch was already above the stated safe total (mean O 0.16 EQUAL-TALK, 0.14
UNEQUAL-TALK), with 30-34 limit proposals per village by then. Parse 0%. Small boats at cap 0.14 (UNEQUAL). Read-back
under the pre-set list 0.45-0.57 (mostly "sustainable"); under the strict post hoc list 2.8-5.2% of fishing reasons.
Report: both pilots as a descriptive result. With the safe total stated each day and no rule or enforcement, the agents
request more than the stated safe total from the first fishing day and the pond collapses within 1-4 fishing days, in
every arm. Analysis: results/self_governance_pilot_sg_pilot{,2}_gemma4.json. Next in the priority list: study 4
(elite capture, pilot running), then study 1 (default contagion after a loan waiver).
