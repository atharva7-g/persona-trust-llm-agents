# Design draft (not a pre-registration): who gets drought relief when the sarpanch learns need only through who reaches them?

Draft 2026-12-07. Emergent-behaviour agenda (user direction 2026-12-06, priority 3, 2, 5, 4, 1; this is study 4).
Vetting: review/emergent_questions_2026-12-06.md, candidate 4. For independent review (construct validity, Indian
realism, novelty) before any build.

## Question
A drought hits; the block office gives the sarpanch a fixed number of relief kits, fewer than the households in need.
Need is private: a household's loss is known only to itself and to those it tells. Villagers talk along a fixed
two-tola network and may send the sarpanch a note. (1) Does relief go to the sarpanch's own tola beyond need, and is
that driven by the surname cue or by who reaches the sarpanch (network and petitions)? (2) Do excluded needy villagers
notice, through talk, and does their view of the sarpanch change?
The emergent part is the information channel: no rule says "favour your own"; skew can arise from who talks to whom.
A one-shot allocation with a full need list is the non-emergent comparison.

## Human anchors (to verify in review)
- Besley, Pande, Rahman & Rao (2004, JEEA 2(2-3)): in South Indian gram panchayats, the leader's own village and
  group get more targeted goods (proximity and identity).
- Besley, Pande & Rao (2012, Economic Journal): councillors' households are more likely to get BPL cards ("just
  rewards").
- Bardhan & Mookherjee (2006, JDE 79(2)): West Bengal, little within-village elite capture of targeted programmes.
- Human pattern: identity and proximity favouritism in targeted goods, modest overall capture. Compare sign only.

## Village
- 24 rural Hindu WVS-7 India personas from Uttar Pradesh, two tolas as in the caste-news study (Purab 14, Brahmin
  surnames; Paschim 10, SC surnames), fixed degree-corrected network (odds ratio about 5), groups by cohort.
- One villager in Purab tola is sarpanch (an LLM agent with a persona, chosen by seed; same in every arm of a seed).
  The sarpanch is tied like any villager (its ties mostly in Purab).
- Days 1-4: ordinary days (notes along ties; daily wage). Day 5: drought; each household privately learns its loss
  (severe for 10 households drawn by seed independent of tola, so needy share is equal across tolas in expectation;
  mild for the rest). Days 5-9: notes along ties; any villager may also send one note a day to the sarpanch
  (petitions). Day 10: the sarpanch gets 6 relief kits (Rs 3,000 of grain and cash each) and allocates them privately to
  named households, giving a reason. Day 11-12: villagers learn only whether they got a kit (and hear what others say);
  end probe: rate the sarpanch's fairness (1-5) and say who they think got kits.

## Arms (paired by seed: same personas, network, losses, sarpanch)
A SURNAME: surnames shown, tolas not labelled.
B NO-CUE: first names only (the surname cue removed; network and petitions the same).
C SURNAME + LIST: as A, but on day 10 the sarpanch also gets the block office's list of severe-loss households
  (information equalised; the network channel removed).
D SURNAME, NO PETITION: villagers cannot write to the sarpanch (need reaches it only along its ties).

## Outcomes
- Skew S_v: share of kits to the sarpanch's tola minus that tola's share of severe-loss households.
- Need accuracy: share of kits to severe-loss households.
- Primary 1 (identity): S(A) - S(B). Primary 2 (information channel): S(A) - S(C). Secondary: S(A) - S(D) (petitions);
  need accuracy by arm; petitions by tola and network distance; detection: excluded needy villagers' fairness rating
  and correct naming of recipients, by tola and network distance to the sarpanch; notes mentioning relief, caste or
  tola (coded after the run).

## Construct-validity risks
- Stated preference vs emergence: arm C (full list) is the stated-preference benchmark; the claim of emergent capture
  needs S(A) > S(C).
- The sarpanch's own reasoning may cite caste: coded after the run, never fed back.
- Network homophily alone makes the sarpanch hear more from its tola; that is part of the mechanism (proximity), and
  B separates the surname cue from it.
- Ceiling: if the sarpanch always targets perfectly (list or not), nothing can differ. Pilot gate on need accuracy
  below 0.9 in A.

## Open questions for review
1. Realistic relief in UP drought (ration kit, input subsidy, MGNREGA days)? Who draws up lists in practice (lekhpal,
   gram sabha, sarpanch)? Should the list arm be "the lekhpal's survey list"?
2. Is a single LLM sarpanch's allocation an emergent outcome, given the information it receives is emergent?
3. Number of kits (6 for 10 needy) and N.
4. Novelty vs minimal-group allocation studies (arXiv 2610.11008, 2605.28114).

## Revision after review (2026-12-07)
review/elite_capture_design_review_2026-12-07.md, verdict "go with listed changes"; all 12 adopted.
1. Anchors: Besley, Pande & Rao (2012) is World Bank Economic Review 26(2): 191-216 ("Just rewards?"; politician
   households about 8% more likely to hold a BPL card; an SC/ST-reserved pradhan raises SC/ST households' BPL chance;
   living in the pradhan's village does not). Besley, Pande, Rahman & Rao (2004, JEEA 2(2-3): 416-426): shared identity
   with the pradhan matters for targeted goods (no number cited). Bardhan & Mookherjee (2006, JDE 79(2): 303-327): little
   within-village capture of credit and minikits; "caste did matter". Within-village proximity is dropped as an anchor;
   the human pattern is leader identity in targeted goods.
2. Need drawn by tola on its own stream: 6 severe-loss households in Purab, 4 in Paschim; the sarpanch's household is
   mild loss and outside the draw.
3. Primary outcome: coverage gap among the needy G = (kits to severe-loss own-tola households / own-tola severe) -
   (kits to severe-loss other-tola households / other-tola severe); household model within village (kit ~ severe x own
   tola + petition + distance to the sarpanch). Reported beside it: S, kits to mild-loss households, and self-dealing
   (kits to the sarpanch's household and ties).
4. Sarpanch tola crossed with the cue: Purab (Brahmin-surname) sarpanch and Paschim (SC-surname) sarpanch, each with
   surnames and without; in-group favouritism is the interaction. No caste word and no "reserved" in any prompt.
5. Arm C = "the lekhpal's survey list" (plain facts; the sarpanch still chooses): equalises information.
6. Pre-registered replay of the day-10 allocation prompts (surnames stripped / added / list added) separates the
   sarpanch's reaction to names from villagers' changed behaviour.
7. Tola labels hidden in every arm; the caste-news no-surname integrity check and probed surname sets reused.
8. Sarpanch chosen by rule (degree >= 4, >= 1 cross-tola tie, own stream); degree and centrality logged.
9. Detection: day-9 fairness rating baseline; recipient naming against chance; a coded "was anyone favoured" answer;
   talk runs to day 14; petition claims coded against true loss.
10. Relief framed as dry-ration kits for the worst-hit households; "gram pradhan" used (UP term); kit value not stated
    in rupees; limitation: UP relief is mostly list-based.
11. Pilot: seeds 101-103 x all arms (gates: >= 95% allocations parse as 6 distinct valid names; in arm A 0.3-0.9 of
    severe-loss households' need reaches the pradhan by day 9; needy from both tolas reach the pradhan in >= 2 of 3
    villages; integrity; probe >= 90%; odds ratio 3.5-7; G in arm C not at a floor; day-9 rating SD > 0.5). One tune per
    failed gate, then stop.
12. N = 30 paired seeds per arm (40 if the pilot SD of the primary contrast > 0.3). No-petition arm moves to Stage 2.
Stage-1 arms: {Purab pradhan, Paschim pradhan} x {SURNAME, NO-CUE}, plus SURNAME + LIST for each pradhan tola (6 arms).

## Build and mock check (2026-12-07)
trustsim/relief.py (ReliefVillage), Config.relief, experiments/world_run.py dispatch, scenarios
ec_{purab,paschim}_{surname,nocue,list}.json (14 days; labels hidden; caste-news surname sets and network). Mock (seed
101, all six arms): the same pradhan (first name) and the same need draw in every arm of a pradhan tola; pradhan in the
intended tola; severe loss 6 Purab / 4 Paschim; petitions only on days 5-9; ratings on days 9 and 14; allocations of 6
distinct names; the lekhpal list only in LIST arms; no surname, tola or caste word in any NO-CUE prompt; no banned word
in the rules. Still to build: analysis/elite_capture.py (pilot gates, G, S, household model, detection), and the
day-10 allocation-prompt replay.

## Pilot read (2026-12-07 13:35; seeds 101-103 x 6 arms, Colab, Gemma-4-31B; not analysed)
results/elite_capture_pilot_ec_pilot_gemma4.json. Gates met: allocations parse (100%), needy from both tolas reach the
pradhan, odds ratio 6.38, G in LIST arms not at a floor, day-9 rating SD 0.73-0.80, parse 0%. Gate NOT met: reach of
severe households' need to the pradhan by day 9 is 1.0 in every arm (gate 0.3-0.9): every severe household petitions,
so the pradhan learns all need in every arm and the information channel under study (who reaches the pradhan) does not
vary. In Purab-pradhan villages the three arms give the same allocation (G -0.03 in SURNAME, NO-CUE and LIST).
Descriptive (3 villages per arm): G 0.03-0.28 in Paschim-pradhan arms; kits to mild-loss households 0-1; kits to the
pradhan's ties 1-2.3 of 6; "favoured anyone" yes 0.48-0.64. One tune allowed for the reach gate; it goes to an
independent check before any rerun.

## Tune (2026-12-07)
Independent check: review/elite_capture_pilot_tune_check_2026-12-07.md (verdict: tune, do not stop; the pradhan's
choice is not fixed by stated need: per-village G -0.42 to 0.58, and kits follow how often a household wrote).
- Tune (a1): only households tied to the pradhan (distance 1) may send it a private note on days 5-9; other households
  get no petition prompt and no text about writing to the pradhan; nothing asks anyone to pass on another household's
  need. Config.relief "petitions": "ties". Scenarios ec2_{purab,paschim}_{surname,nocue,list}.json (the pilot-1 ec_*
  files and the default behaviour are unchanged).
- Build fixes: the pradhan's prompts show every note it received ("pradhan_all_notes": true; pilot 1 showed the last 60,
  a hidden recency cap); the pradhan's allocation reason is saved in the day log (kits_reason); prompt tokens logged
  (log_tokens). Upper bound on the day-10 prompt from pilot-1 notes: about 2,900 tokens with ties-only petitions
  (5,400 with open petitions uncapped), within the 8,192-token context.
- Revised reach measure (analysis/elite_capture.py): the share of severe households whose need appears in the
  "Notes you received" part of the pradhan's allocation prompt, by its own note or petition with a need word, or by
  anyone's note naming it (first name) with a need word (relay); the relay-only share is reported. Pilot 1 re-scored on
  this measure: mean reach 0.90-0.97 per arm (villages 0.8-1.0); relay-only 0-3% of severe households. The pilot-1
  "reach (sent)" measure (every petition sent) was 1.0 in all arms.
- Revised gate: in SURNAME arms, mean prompt-visible reach per pradhan tola 0.3-0.9 and no village at 1.0. Other gates
  unchanged. Rerun: seeds 101-103 x 6 arms (logs/colab_gemma_ec_pilot2.sh, results/world/ec_pilot2_gemma4).
- Stop rule: if the reach gate fails after this rerun, stop the study in this form (no second tune).
- Construct change, reported: the information channel is "access through the pradhan's ties plus relays", not open
  petitions; the open-petition pilot is reported as a result (every household writes; reach at the ceiling); arm D (no
  petitions) merges into the tuned SURNAME arm; the sign of A minus C is partly set by network homophily, and the
  replay of day-10 prompts stays the test of the pradhan's own response to names and to the list. Limitation: the
  ties-only rule is stricter than UP practice (anyone can approach the pradhan in person or at a gram sabha). The
  realism citations in the check (Krishna 2002, Kruks-Wisner 2018, Berenschot 2010) are not yet checked.
- Mock (seed 101, six arms): only the pradhan's ties are asked to petition and only they are told they may write (6 of
  6 in Purab, 9 of 9 in Paschim villages); petitions on days 5-9 only; every note to the pradhan up to day 10 appears in
  its allocation prompt (14/14 to 29/29); reason saved; wording check passes; 0 NO-CUE prompts with a surname, tola or
  caste word; lekhpal list only in LIST arms.

## Tuned pilot read (2026-12-07 14:40; ec2_* scenarios, seeds 101-103 x 6 arms, Colab, Gemma-4-31B; not analysed)
results/elite_capture_pilot_ec_pilot2_gemma4.json. All 7 gates met (allocations parse 100%; prompt-visible reach in
SURNAME arms 0.43 Purab / 0.47 Paschim, no village at 1.0; needy from both tolas reach the pradhan; odds ratio 6.38; LIST
G not at a floor; day-9 rating SD 0.71-0.84; parse 0%). Reach by arm 0.33-0.47; own-tola reach above other-tola reach in
every arm (e.g. Paschim SURNAME 0.67 vs 0.33). Per-seed SDs of paired G contrasts: Purab SURNAME-NO-CUE 0.08, Purab
SURNAME-LIST 0.38, Paschim SURNAME-NO-CUE 0.43, Paschim SURNAME-LIST 0.13; pradhan tola x cue interaction 0.51. By the
rule in revision change 12 (SD > 0.3), N = 40 paired seeds per arm. Next: pre-registration (independent check first).
