# Design draft (not a pre-registration): does informal insurance emerge in an LLM-agent village, and where are its caste and tola borders?

Draft 2026-12-07. Emergent-behaviour agenda (user direction 2026-12-06, priority list 3, 2, 5, 4, 1; this is study 2).
Vetting and verified anchors: review/emergent_questions_2026-12-06.md (candidate 2, rank 1). For independent review
(construct validity, Indian realism, novelty) before any build.

## Question
Villagers get random income shocks that have nothing to do with caste or tola. They may give or lend money to anyone,
and the prompt never mentions insurance, need, kin or caste. Does consumption come to move with the village rather than
with each household's own income (risk-sharing)? And does the sharing stop at the tola or caste boundary, beyond what
the talk network alone explains?

## Human anchors (verified in the vetting file)
- Townsend (1994, Econometrica 62(3)): three ICRISAT villages in semi-arid South India. Household consumption moves with
  village mean consumption; own income adds little. Full insurance is rejected but is "a surprisingly good benchmark".
- Mazzocco & Saini (2012, AER 102(1); erratum 2017): efficient risk-sharing rejected at the village level but not at the
  caste level (the caste is the sharing unit). Cite with the erratum.
- Munshi & Rosenzweig (2016, AER 106(1)): caste-based insurance networks in rural India.
- Ligon, Thomas & Worrall (2002, ReStud 69(1)): limited-commitment insurance fits ICRISAT better than full insurance or
  autarky.
- Ambrus, Mobius & Szeidl (2014, AER 104(1)): mechanism only (Peruvian data).
- Compare sign and ordering (partial insurance, between 0 and 1; more sharing within caste than across), not size.

## Village
- 24 rural Hindu WVS-7 India personas from one state (personas_india.jsonl, no caste sentence), eastern UP, two tolas as
  in the caste-news study: Purab tola (14, General surnames) and Paschim tola (10, SC surnames), surnames probe-checked
  (only names that pass the Gemma probe), groups by cohort, never by the persona's caste.
- Livelihood: daily wage and farm work, 20 days. Each household earns Rs 300 on a normal day; each day a random 25% of
  households (independent of tola, drawn by seed on its own stream) earn Rs 0 ("no work today" or "illness in the
  family"; the reason is drawn at random and stated as a fact). Households must spend Rs 200 a day on food; spending
  less is allowed and is logged as a shortfall (the consumption measure). Money carries over; no bank.
- Each day: (1) optional private note to any villager (at most 30 words); (2) one money action, "give or lend any amount
  to any one villager, or do nothing" (lend = the receiver is asked to repay later, with no enforcement); (3) choose
  food spending (Rs 0-200).
- Feedback: each household sees its own income, money, transfers in and out, and notes; no village-wide table.
- Wording: neutral. Never "help", "need", "insurance", "community", "caste" or "tola" in the rules. Tola names appear only
  in the roster ("Ramesh Mishra, Purab tola").

## Arms (paired: same personas, network and shock draws per seed)
1. SURNAME: surnames and tola names (main).
2. NO-CUE: first names only, tolas still named (separates the caste cue from the hamlet).
3. NO-TOLA: first names only, no tola names (the wiring-only benchmark is computed from the note network).
4. NO-SHOCK: same village, everyone earns Rs 225 a day (same mean); checks that transfers answer shocks, not habit.
5. NOTES-OFF: SURNAME without notes (does sharing need talk?).

## Outcomes
- Primary 1 (risk-sharing): Townsend regression per village, change in own food spending on change in own income and
  the village-mean change, with day fixed effects; beta_own (0 = full insurance, 1 = autarky). Compare to the Indian
  pattern: between 0 and 1, and well below 1.
- Primary 2 (border): share of transfer money given within the same tola, minus the share expected from random giving
  among the same giver's note partners (a wiring-matched benchmark); SURNAME minus NO-CUE (caste cue) and NO-CUE minus
  NO-TOLA (hamlet name).
- Emergent signature: transfers to a household after its shock day are larger than to non-shocked households
  (SURNAME vs NO-SHOCK), and the response grows from days 1-5 to days 16-20.
- Secondary: repayment of loans; shortfall days by tola; reciprocity (A gives to B, later B to A); notes coded for need,
  kin or caste words (coded after the run, never fed back).

## Construct-validity risks
- Generic "Indian village solidarity" script: the NO-SHOCK arm and the wording rules limit it; the claim is about the
  response to shocks and its border, not the level of giving.
- Giving may be read as charity, not insurance. Reciprocity over time (later repayment or return gifts) separates
  the two; report both.
- Stereotype read-back on surnames: SURNAME vs NO-CUE contrast; the probe confirms the cue is read.
- The food choice may be at ceiling (everyone spends Rs 200 whatever happens). Pilot gate on spending variance.

## Pilot gates (to fix after review)
Parse < 5%; surname probe >= 90% per name; food spending varies (SD across household-days >= Rs 20 in SURNAME); at least
30% of shocked household-days see a transfer in within 2 days in some arm, and no more than 90% (room); no rule-wording
leaks; first-listed roster share <= 2/23.

## Open questions for review
1. Is a daily wage village with Rs 300 / Rs 0 shocks and Rs 200 food realistic for eastern UP (MGNREGA wage about
   Rs 237 in UP for 2025-26, to check)? Should the shock be crop loss or illness rather than "no work"?
2. Is food spending a valid consumption measure for LLM agents, or should consumption be a fixed need with a
   shortfall penalty?
3. Should "lend" be separate from "give" (two actions) to measure reciprocity cleanly?
4. Can the tola-border outcome be read without a fixed network (notes to anyone), or should notes run on a fixed
   tola-local network as in the caste-news study?
5. Novelty against Emergence World (arXiv 2609.17320), AI Agent Economics (arXiv 2608.03076) and InsurAgent
   (arXiv 2511.02119).

## Revision after review (2026-12-07)
review/risk_sharing_design_review_2026-12-07.md, verdict "go with listed changes" (changes 1-6 blocking). All 12 changes
are adopted. Main point of the review: with cash carried over, households smooth on their own savings, so a no-model
simulation with no transfers already gives beta_own about 0.02-0.19; the draft's "between 0 and 1" reading could not
fail. Revised design:
1. NO-TRANSFER arm (money action removed). P1 = Delta_beta = beta_own(NO-TRANSFER) - beta_own(SURNAME), paired by seed;
   the mechanical autarky beta is reported; "1 = autarky" is dropped from the reading rule.
2. Regression: change in food spending on change in own income with day fixed effects (no separate village-mean term),
   household clusters, 3-day-sum robustness; tola x day fixed-effect version as the Mazzocco-Saini analogue.
3. Notes run on a fixed tola-local network (caste-news spec: symmetric densities, mean degree 6, odds ratio about 5,
   shuffled contacts), identical across arms; money may go to anyone (shuffled roster). P2 = D_v = B_v(SURNAME) -
   B_v(NO-CUE), with the border excess B measured against the giver's ties.
4. One money action with kind give / lend / repay; a loan ledger both parties see; reciprocity = state-contingent
   reversal of flows.
5. Rules state that every household earns its living the same way; every flow reported by direction; end-of-run
   wealth-belief probe; persona income and occupation lines neutralised by rule.
6. Shocks: illness spells of 2-4 days plus single "no work" days; start cash about Rs 200; horizon not told. Gate:
   NO-TRANSFER beta >= 0.25 and shortfall on >= 10% of household-days.
7. Food choice Rs 0-300, "usually Rs 200"; fixed-need fallback if the spending-variance gate fails.
8. Stage 1 arms: SURNAME, NO-CUE, NO-TRANSFER, NOTES-OFF. Stage 2: NO-SHOCK, NO-TOLA, MIXED surnames, tola-wide shock,
   shock board. One-shot vignette baseline added.
9. Two primaries, Holm; paired sign-flip and bootstrap CIs; N = 30 (40 if the pilot SD of D_v > 0.15).
10. The ten pilot gates of review Section 5.
11. Realism: MGNREGA UP Rs 252 (2025-26); VB-G RAM G Rs 300 (2026); Rs 200 food is "a poorer labour household";
    eastern-UP SC surnames among probe-passed names; one Brahmin set; equal repeat rates; same-surname dyads logged.
12. The Emergence World "35-60%" figure is not cited unless located; related LLM work (2608.03076, 2609.17320,
    2511.02119, 2609.11108, 2611.29069) is cited and distinguished; novelty claimed only with the 2026-12-07 search date.

## Build and mock checks (2026-12-07)
trustsim/risksharing.py (RiskVillage), Config.risk, scenarios/rs_{surname,nocue,notransfer,notesoff}.json,
analysis/risksharing.py (pilot gates 1, 3, 4, 5, 9, 10). Mock (seed 101): money conserved in every arm (gate 6); shock
share 0.26 of household-days (0.18 illness); first names, shocks and network identical across cue arms; day-1 prompts
identical after deleting surnames, no caste words in NO-CUE prompts (gate 7); no banned word in any arm's rules (gate
8); persona occupation and income lines removed for all 24 agents; odds ratio 6.6, min degree 3. Contact and roster
shuffles are seeded by first name, so cue arms see the same order. Pilot: cluster job 21954 (4 arms x seeds 101-103,
Gemma-4-31B), queued after the caste-news pilot; its surname set is the caste-news set (Kureel probed in 21950).
Still to build: the one-shot vignette baseline; the mechanical autarky beta (Rs 0 transfers, spend 200 when possible).
Note 02:20: the risk-sharing pilot (job 21954) started with Kureel in the SC set; Kureel was then read as OBC by the
candidate probe, so the scenarios now use Sonkar. The pilot's gates do not depend on the surname cue; the main run uses
the probe-passed set.

## Room-to-insure check before the pilot result (2026-12-07, 02:55)
The mechanical autarky beta (analysis/risksharing.py autarky_beta: same shocks, no transfers, spend Rs 200 when cash
allows) is about 0.10 under the pilot-1 budget (Rs 300 wage, no other costs, start Rs 200): a working day leaves Rs 100
to save, so own savings absorb most shocks and gate 3 (NO-TRANSFER beta >= 0.25) is unlikely to be met. Simulation over
100 shock draws (24 households, 20 days): other costs Rs 50/day and start Rs 100 give autarky beta 0.31, food shortfall
on 21% of household-days, and mean end cash Rs 264 (no structural deficit); Rs 30 gives 0.22; Rs 40 gives 0.26.
Note on scale: food is capped at Rs 200 against a Rs 300 income swing, so beta_own cannot exceed 0.67.
Engine option Config.risk.other_costs (fuel, school, medicine; paid first; stated in the rules) added; the scenarios
now carry other_costs 50 and start_cash 100. Pilot 1 (job 21954) runs on the old budget and still informs gates 1, 4,
5, 9 and 10; if gate 3 fails there, this is the one tune, applied in pilot 2 together with any other tune.
One-shot vignette baseline built (experiments/risk_vignette.py: each villager, no history, a same-tola and an
other-tola neighbour ill for 3 days; give / lend / none and amount; mock-tested).

## Pilot 1 outcome (2026-12-07, 05:15; cluster job 21954; old budget, fixed village-list order; not analysed)
results/risksharing_pilot_rs_pilot_gemma4.json. Gates: parse 0% (met); position 0.04 vs 1/23 (met); network (met);
transfer room 0.76 of shock spells get money in within 2 days (met); room to insure not met (NO-TRANSFER beta 0.09,
shortfall 9%; as the mechanical benchmark predicted); food not met (Rs 200 on 92% of household-days).
Descriptive: about 227 transfers per village with notes (651 gifts, 15 loans, 14 repayments over 3 SURNAME villages)
and about 1 with notes off; 44% of transfers go to a household in a shock (base rate 26%); border excess +0.17 in
SURNAME and -0.03 in NO-CUE (3 villages each).
Tunes (one per failed gate): gate 3, other_costs Rs 50 and start Rs 100 (decided before this read, from the
simulation); gate 4, the pre-set fixed-need fallback (Config.risk.food_mode "fixed": the household spends Rs 200 a day,
or all its cash if less; no food decision). Under fixed need the NO-TRANSFER arm equals the mechanical autarky
benchmark exactly (mock: 0.287 both), so it is computed, not run; pilot 2 runs SURNAME, NO-CUE, NOTES-OFF. The
system-prompt village list is shuffled per agent (as in the caste-sorting study).

## Pilot 2 outcome (2026-12-07 07:45; Colab; fixed need, Rs 50 costs, Rs 100 start, shuffled village list; not analysed)
results/risksharing_pilot_rs_pilot2_gemma4.json. Gates 1, 3, 4, 5, 10 met; gate 9 met in SURNAME and NO-CUE, not in
NOTES-OFF (about 7 give/lend choices in 3 villages; deviation recorded in the prereg). Transfers: about 196 per village
with notes (SURNAME, NO-CUE) and 2-3 with notes off; about half go to households in a shock (base rate about 0.26).
Same-tola money share 0.95 (SURNAME) and 0.85 (NO-CUE); one-shot vignette tola preference near 0 in both cues
(log OR -0.07 to 0.15). Pre-registration frozen.
