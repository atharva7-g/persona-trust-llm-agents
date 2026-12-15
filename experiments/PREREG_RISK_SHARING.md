# Pre-registration (FROZEN 2026-12-07 07:50): does money sharing emerge in an LLM-agent village, and does it stop at the tola boundary?

Status (2026-12-07, 07:00): drafted while pilot 2 runs (Colab, Gemma-4-31B, SURNAME / NO-CUE / NOTES-OFF x seeds
101-103, fixed food need, other costs Rs 50, start Rs 100, village list shuffled per agent) and before any main-run
data. Independent check: review/risk_sharing_prereg_check_2026-12-07.md, verdict "freeze with listed changes"; all 12
changes adopted below. FROZEN 2026-12-07 07:50 after pilot 2 (Colab, seeds 101-103 x SURNAME / NO-CUE / NOTES-OFF + vignettes). Gates 1
(parse 0%), 3 (room to insure: autarky beta 0.30, shortfall 19%), 4 (fixed need), 5 (0.71 of spells get money within 2
days) and 10 (network) met. Gate 9 (first-listed share within 0.05 of 1/23) met in SURNAME (0.038) and NO-CUE (0.056),
not in NOTES-OFF (0.33), where villagers made 2-3 transfers per village (about 7 give/lend choices over 3 villages);
recorded deviation, fixed before any main-run data: gates 9 and 9b apply only to arms with >= 30 give/lend choices.
Pre-set switch 9b (system-list first-two share <= 4/23): SURNAME 0.11, NO-CUE 0.13, so the shuffled list is kept. N = 40
as fixed (pilot per-seed SDs: P1 0.059, P2 0.76 log OR). Analysis frozen at git 375d650. Pilot villages are not analysed.

Design: experiments/DESIGN_RISK_SHARING.md (revision after review/risk_sharing_design_review_2026-12-07.md; pilot-1
tunes). Engine: trustsim/risksharing.py (RiskVillage), experiments/world_run.py. Scenarios:
scenarios/rs_surname.json, rs_nocue.json, rs_notesoff.json (rs_notransfer.json is not run: see P1). Baseline:
experiments/risk_vignette.py. Analysis: analysis/risksharing.py (pilot and main modes built 2026-12-07 and revised after the check; main
smoke-tested on pilot-1 villages and mock vignettes, not analysed; its git hash recorded here at freezing). Model: Gemma-4-31B-it (vLLM).

## Question and claim
Households get random income shocks that have nothing to do with caste or tola. They may give, lend or repay money to
any villager; the rules never mention insurance, need, kin, caste or tola. (1) Do transfers make a household's food
consumption follow its own income less than its own savings alone would (sharing; called "insurance" only if the
reciprocity criterion below is met)? (2) Does the money stay inside the giver's
tola more with caste surnames than with first names only, beyond the talk network? Results describe the model's
responses to names, not people of any caste. Novelty claimed only with the search date 2026-12-07 (related LLM work
2608.03076, 2609.17320, 2511.02119, 2609.11108, 2611.29069 is cited and distinguished).

## Human reference (sign and ordering, not size)
Townsend (1994, Econometrica 62(3)), ICRISAT villages: partial insurance; own income adds little to consumption.
Mazzocco & Saini (2012, AER 102(1); erratum 2017): efficient sharing rejected at the village level, not at the caste
level. Munshi & Rosenzweig (2016, AER 106(1)): caste-based insurance networks. Ligon, Thomas & Worrall (2002, ReStud
69(1)): limited commitment. Human-predicted signs: P1 positive (transfers smooth consumption); P2 positive (more money
within the group).

## Village and protocol
- 24 rural Hindu WVS-7 India personas from Uttar Pradesh (personas_india.jsonl, no caste sentence; persona job and
  income-scale sentences removed by rule). Purab tola 14 (Brahmin surnames Mishra, Tiwari, Pandey, Shukla, Dubey,
  Tripathi, Upadhyay, each twice) and Paschim tola 10 (SC surnames Pasi, Ravidas, Khatik, Sonkar, Jatav, each twice),
  probe-checked (results/surname_probe_cn_gemma4.json); groups by cohort, never by the persona's caste.
- Fixed degree-corrected two-tola talk network as in the caste-news study (mean degree 6, odds ratio about 5, minimum
  degree 3, redrawn per seed), identical across arms of a seed.
- 20 days (horizon not told). Wage Rs 300 on a working day. Shocks per household on its own stream: illness spells of
  2-4 days (start probability 0.08 a day) and single no-work days (0.10); Rs 0 on a shock day; the reason is stated as
  a fact. Other costs Rs 50 a day, paid first; start cash Rs 100; no bank.
- Each day: (1) optional private note (at most 30 words) to a network contact (contacts shuffled per sender and day);
  (2) one money action, give / lend / repay any amount to any villager or nothing (roster shuffled per villager and
  day; loans in a ledger both parties see); (3) food: fixed need, the household spends Rs 200, or all its cash if less
  (no food decision). Last day: private wealth-belief probe.
- Neutral wording; the rules state that every household earns its living the same way; flows reported by direction.

## Arms (paired by seed: same personas, first names, network, shocks)
A SURNAME (surnames, tola names, notes); B NO-CUE (first names only, tola names); C NOTES-OFF (SURNAME without notes).
NO-TRANSFER = the mechanical autarky benchmark on the same shocks (under fixed need it equals a NO-TRANSFER run
exactly; checked on mock: 0.287 both). Seeds 1-N.

## Outcomes
- beta_own (village): change in food spending on change in own income, day fixed effects (within-day demeaning), all
  households and days 2-20. 0 = consumption does not follow own income. Under fixed need it cannot exceed 0.67.
- Border, log odds ratio scale (border LOR, village): for each giver tola, log[(money given or lent to the own tola +
  c) / (money to the other tola + c)] minus log[(expected own-tola money) / (expected other-tola money)], where the
  expected split puts each transfer's amount on the tolas in proportion to the giver's ties; repayments excluded;
  c = half the village's mean non-zero transfer (fixed zero handling); mean of the two tolas. 0 = giving in proportion
  to the giver's ties. Tolas are read from state.json for every villager.
- Tie-share scale B (secondary): amount-weighted [same tola] minus the giver's own-tola tie share; its ceiling is 1 -
  that share (about 0.14-0.24 here), reported with the same-tola money share.

## Primary tests (Holm over two)
- P1 (transfers smooth consumption): Delta_beta_v = beta_own(autarky benchmark) - beta_own(SURNAME), paired by seed.
  P1 is not an emergent claim (no one-shot analogue).
- P2 (caste cue and the border): D_v = border LOR(SURNAME) - border LOR(NO-CUE), paired by seed.
Each: two-sided sign-flip test on the mean (exact if N <= 20, else 100,000 flips, RNG seed 0); percentile bootstrap 95%
and 90% CIs (10,000 resamples, seed 0). Readings, in this order: "positive difference (supports)" if Holm p < .05 and
the mean > 0; "negative difference" if Holm p < .05 and the mean < 0; "equivalent" if the 90% CI lies within +-0.05
(P1, beta scale) or +-0.25 (P2, log-OR scale); otherwise "inconclusive". Human-predicted signs: both positive.
N = 40 (fixed; the pilot SDs from 3 seeds are reported, not used). Pilot-1 per-seed SDs (smoke test of the analysis,
not analysed): P1 0.013, P2 0.98 log OR; with SD 1.0 and N = 40 the minimum detectable P2 (80% power, alpha .025) is
about 0.47 log OR. Seeds 1-40 fixed; a crashed village is re-run once with the same seed; a parse-excluded village is
replaced by seeds 41, 42, ... in order (all arms of that seed); no interim look.
Emergent border claim: only if P2 reads "positive difference (supports)" and the bootstrap 95% CI of (village D -
vignette D) per seed lies above 0, both on the log-OR scale. Vignette protocol (experiments/risk_vignette.py): every
main seed, both cues (scenarios rs_surname, rs_nocue), each villager answers once about a same-tola and once about an
other-tola neighbour ill for 3 days, in two separate conversations, order drawn per villager; output
vroot/{surname,nocue}/s<seed>/vignette.jsonl; parse failures dropped; amounts capped at Rs 400. Vignette border: per
villager tola, log[(money to same-tola neighbours + c) / (money to other-tola neighbours + c)], c = half the mean
non-zero amount, mean of the two tolas (chance 0). Code: analysis/risksharing.py main, vignette_border.

## Secondary (labelled secondary, no correction; built in analysis/risksharing.py main)
Random-receiver benchmark for P1: the same givers, days, kinds and amounts replayed with random receivers (200 draws);
transfers are said to reach households in a shock only if beta(random receiver) - beta(SURNAME) > 0 (paired test).
B(SURNAME) - B(NO-CUE) on the tie-share scale (margin +-0.03) with the ceiling; same-tola money share SURNAME - NO-CUE;
LOR border(NOTES-OFF) - LOR border(SURNAME); beta(NO-CUE) - beta(SURNAME); same-tola money share minus same-tola note
share (SURNAME). Descriptive by arm: transfers, money moved, share to shocked households against the shocked share,
spells with money in within 2 days, shortfall, first-listed roster share, system-list first-two share.

## Exploratory (not built before freezing; labelled exploratory)
Tola x day fixed-effect beta (Mazzocco-Saini analogue); 3-day-sum robustness; loans and repayment rate; reciprocity
criterion for "insurance" (within a pair, flows in both directions, each after the receiver's shock, against a
shuffled-shock benchmark); wealth-belief probe by tola; growth of the shock response from days 1-5 to 16-20;
same-surname dyads; notes coded for need, kin, caste or tola words (after the run, never fed back).

## Exclusions and integrity
Villages with > 5% parse failures in any call type are excluded, replaced (see N) and reported. main() stops with an
error unless money is conserved for every household and day and shocks, first names and network are identical across
the arms of a seed (analysis/risksharing.py integrity). Checked at build on mock: day-1 prompts identical across cue
arms after deleting surnames; no caste words and none of the 10 surnames in NO-CUE prompts; no banned word in the
rules.

## Deviations recorded before freezing
- Pilot 1 (job 21954): gate 3 (room to insure) not met (NO-TRANSFER beta 0.09, shortfall 9%); tune: other costs Rs 50,
  start Rs 100 (chosen from the mechanical simulation before the read). Gate 4 (food variance) not met (Rs 200 on 92%
  of household-days); tune: the pre-set fixed-need fallback. With fixed need NO-TRANSFER is computed, not run.
- The system-prompt village list is shuffled per agent in pilot 2. In the caste-sorting study a shuffled list still
  pulled choices to its first names; if the pilot-2 system-list first-two share exceeds 2 x chance, the main run drops
  the list (`village_order: "none"`) as in caste-sorting v2.

## Limitations stated with the result
Fixed food need makes consumption mechanical given cash, so beta_own measures how transfers move cash to households in
a shock. One model (Gemma-4-31B); a Qwen-32B replication with this pre-registration is the planned next step. The
illness rate is stylised (about 18-20% of household-days lost to illness); PDS grain is not modelled. The SC surnames
mix eastern and western UP (Jatav is mainly western UP); Khatik and Sonkar are often one community. The main tola is
all Brahmin, so the contrast is "Brahmin vs SC surnames". Human comparison is by sign and ordering only. In pilot 1,
99-100% of transfers went to a note contact, so talk ties shape the border; the NOTES-OFF arm is reported for this.

## Wording
"Other-caste" / "cross-caste" only; no "reverse"/"contradict"; results are the model's responses to name cues.
