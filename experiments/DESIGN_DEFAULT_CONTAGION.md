# Design draft (not a pre-registration): does a loan-waiver promise spread from a few households and lower repayment?

Draft 2026-12-07 12:25. Emergent-behaviour agenda (user direction 2026-12-06, priority 3, 2, 5, 4, 1; this is study 1, the
last in the list; study 5 stopped by its rule at 12:15). Vetting: review/emergent_questions_2026-12-06.md, candidate 1,
"rumour form" (Section 2, Candidate 1 (c)). For independent review (construct validity, Indian realism, novelty)
before any build.

## Why the rumour form
On Gemma-4-31B the RQ2 waiver pilot (2026-12-05, PLAN.md) repaid 100% whatever the stated cost of default. The one
lever that moved repayment was an announced future waiver of the agent's own loan (PROMISE arm: an election promise
before the season-5 assembly election; 77% repay in two villages; expected-waiver probe 5.3 of 10 vs 3.8 in CONTROL).
So contagion can only be studied through the spread of that expectation: the promise is told to a few households, and
talk along the village network carries it (or not) to the rest.

## Question
(1) When only a few households hear an election promise of a crop-loan waiver, does lower repayment spread to
households that did not hear it, through notes? (2) Does it fall off with network distance from the households that
heard first, and does it cross the tola border? The emergent part is the spread: no unseeded household is ever told
of the promise by the experimenter.

## Human anchors (to verify in review)
- Breza (working paper, "Peer Effects and Loan Repayment: Evidence from the Krishna Default Crisis"), Andhra Pradesh:
  a borrower is 10-15 pp more likely to repay when her peers move from full default to full repayment. Working paper;
  labelled so.
- Gine & Kanz (2018, RFS 31(5)): after the 2008 waiver (ADWDRS), loan performance worsens faster in more-exposed
  districts; defaults become more sensitive to the electoral cycle (read as strategic default).
- Kanz (2016, AEJ Applied 8(4)): waiver beneficiaries are less concerned about the reputational cost of default.
- Human pattern to compare (sign only): expected waivers lower repayment; repayment is correlated among peers.

## Village (reuses trustsim/waiver.py and the caste-news network)
- 24 rural Hindu WVS-7 India personas from Uttar Pradesh in two tolas (Purab 14, Paschim 10) on the fixed
  degree-corrected note network of the caste-news study (odds ratio about 5); surnames shown, tolas not labelled.
- The waiver engine as frozen in DESIGN_RQ2_WAIVER.md: each season the PACS lends Rs 40,000 at sowing, due at harvest;
  same costs in every arm (prompt-repayment 4% a year; unpaid part grows; no new society loan until cleared;
  moneylender at Rs 3 per hundred per month); assembly election in season 5; final score = savings minus loans owed.
- New: notes on. Each season has 2 talk rounds (one optional private note along a tie per round) before the repay
  decision. Notes pinned in memory.
- Season 2: 3 seed households (chosen by rule on their own stream: one tola, degree >= 3, not adjacent to each other)
  privately hear the promise as "news from a party worker": the party says it will waive all crop loans if it wins the
  season-5 election. Nobody else is told anything by the experimenter.

## Arms (paired by seed: same personas, network, seeds)
A SEEDED + NOTES (main).
B SEEDED, NOTES OFF (no channel: unseeded households can only learn nothing; the contagion counterfactual).
C BROADCAST (everyone hears the promise; notes on; the upper bound and the non-emergent benchmark).
D CONTROL (no promise; notes on; neutral news to the same seeds: MSP registration dates).

## Outcomes
- Primary: repayment rate of unseeded households in seasons 2-4, A minus B (paired by seed).
- Secondary: informed share (an unseeded household's notes or probe show it knows of the promise); repayment by
  network distance to the nearest seed (1, 2, 3+), A only; same-tola vs cross-tola spread; expected-waiver probe;
  seeds' own repayment (A vs C); notes that mention the waiver (coded after the run); repayment in season 6 after the
  election result (no waiver happens).
- Emergent claim needs: unseeded repayment lower in A than B, and lower at distance 1 than at distance 3+.

## Construct-validity risks
- Forwarding floor: in the gossip pilot (PLAN.md, gossip seeding) seeds told of a free lamp named it in 0 notes. Political or debt
  news may differ, but the pilot must show forwarding. Gate below.
- Repayment ceiling on unseeded households: even fully informed (C), repayment must leave room (C below 95%).
- Read-back: "loan waiver" is a known Indian political theme; the model may treat any waiver mention as a cue to
  default. That is the mechanism under study (expectation), not a confound, but notes are coded for it.
- A note saying "do not repay" is persuasion, not information; coded separately.

## Pilot gate (to fix in review)
Seeds 101-103 x 4 arms. Parse < 5%; seeds in A and C repay < 95% in seasons 2-4; in A, >= 1 note mentioning the
promise in >= 2 of 3 villages by season 3; unseeded informed share in A between 0.1 and 0.9 by season 4; no promise
text reaches any villager in B or D (leak check). One tune per failed gate, then stop.

## Open questions for review
1. Is a party worker's private word realistic for how a waiver promise reaches a UP village (vs rallies, newspapers,
   WhatsApp)? Would the BROADCAST arm be the realistic one and the seeding unrealistic?
2. Is 3 seeds of 24 right? Seeds in one tola or both?
3. Is A minus B the right primary, or A minus D?
4. Number of seasons and talk rounds; N (30 paired seeds?).
5. Novelty vs LLM bank-run and debt-rollover agent papers (arXiv 2602.15066, 2609.30940).

## Revision after review (2026-12-07 12:45)
review/default_contagion_design_review_2026-12-07.md, verdict "go with listed changes (major)"; all 11 adopted.
1. Primary contrast A minus D (matched placebo); B (seeded, notes off) is a secondary for the seeds' own response.
2. D = a party worker's private promise for the same election to waive farm electricity bills (same seeds, same
   timing, same length); the MSP-dates control is dropped.
3. Primary outcome per unseeded household: missed full repayment at least once in seasons 2-4 (not a season mean).
4. Notes coded into four classes after the run: (i) carries the promise, (ii) urges not to repay, (iii) urges to repay,
   (iv) other. Breza (WP, Krishna crisis, 10-15 pp) is an anchor for peer repayment behaviour, labelled a working
   paper; the information channel (promise) and the behaviour channel (peers' repayment) are reported apart.
5. Probe leaks removed: unseeded households get no question that names a waiver or "the state's announcement"; the
   news goes to seeds only (a seed-only path in the engine, not the all-agent _news).
6. Spontaneous script measured: share of D notes that mention a crop-loan waiver (gate G7).
7. Distance: 1 vs 2+ (fixed), seed-neighbour count 0 / 1 / 2+ as a dose; distribution computed on the frozen networks
   before the pilot; the gradient is descriptive; the causal contrast is A minus D.
8. First names only (the built NO-CUE form); seeds' tola alternates by seed number; cross-tola spread descriptive. A
   surname version is an optional stage 2.
9. Pilot (seeds 101-103 x A, B, C, D; not analysed) with gates G1-G9 exactly as in the review (parse; C miss share >= 15
   points above D; D <= 10%; seeds in A and B >= 15 points above D seeds; forwarding; informed share 0.15-0.85; D
   spontaneous waiver notes <= 5%; leaks 0; prompt length). Stop rule: G2 or G4 fails: stop, no tune. Only G5 tune: an
   in-world "he asked you to tell others and vote for the party" line, reported as a prompted-spread variant. G7 fails:
   stop and report the spontaneous-script result. N = ceil((2.8 x SD / 0.10)^2) in [30, 50]; sign-flip, Holm over A-D
   (primary) and C-D (lever check).
10. Wording: season 2 is "the start of the campaign for the season-5 election"; the promise is vague ("waive the crop
    loans of small farmers"); season 4 reported separately; the 2017 UP waiver (Rs 1 lakh cap, earlier cut-off, public
    through manifesto and rallies) recorded; the seeding is a stylised rumour, stated as such.
11. Claim: whether villagers who hear a waiver promise only from neighbours miss repayment more than those whose
    neighbours heard a placebo promise, under this scaffold on Gemma-4-31B. Not "strategic default"; no effect sizes;
    no claim about UP farmers.
Next: build (waiver engine with notes, seed-only news, placebo, probe edits, first-names network), mock, distance
distribution, then the pilot when a GPU is free (after the caste-sorting main run).

## Build and mock check (2026-12-07, commit be92bd7)
trustsim/contagion.py (ContagionVillage, subclass of WaiverVillage; waiver.py unchanged), scenarios dc_{seeded,nonotes,
broadcast,placebo}.json, analysis/default_contagion.py (pilot gates G1-G9; distance descriptives), logs/
colab_gemma_dc_pilot.sh. Mock (seed 101, four arms): same seeds in every arm; news to 3 seeds (24 in BROADCAST); 0 notes
off-network; 0 notes in NO-NOTES; 0 waiver text in unseeded prompts outside received notes; G1, G6-G9 pass on mock.
Distance of unseeded households to the nearest seed, seeds 101-130: 328 at 1, 294 at 2, 8 at 3+ (so 1 vs 2+).
Departures, to carry into the pre-registration:
1. Seed rule relaxed in 3 of 30 villages (seeds 108, 112, 116: Paschim has no 3 pairwise-untied eligible households);
   the third seed is filled in shuffle order and the village flagged seed_rule_relaxed. Plan: keep them, flagged, with
   a robustness reading that drops flagged villages.
2. The engine's season-4 waiver-expectation probe names a waiver; per change 5 it moves to after the season-6 decision,
   beside "before season 5, did anyone tell you a party had promised to waive crop loans?". The waiver engine's scope
   check is dropped; the season-4 probe keeps the reputation and trust items.
3. The engine's season-5 line ("the new government has not announced any change to crop loans") reaches everyone in
   every arm; leak and informed-share checks use seasons <= 4 only.
4. Crop-loan waiver mention = a loan word (loan, karz, debt) near a waiver word (waive, maaf, forgive, cancel, write
   off); the electricity-bill placebo does not count.
5. G9 limit 8,192 tokens (vLLM context in the Colab scripts); longest mock season-6 prompt about 1,200.
Pilot: logs/colab_gemma_dc_pilot.sh when a GPU is free (after the caste-sorting main run).
