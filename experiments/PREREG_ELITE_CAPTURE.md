# Pre-registration (DRAFT, not frozen): who gets drought relief when need reaches the gram pradhan only through its ties?

Status (2026-12-07): DRAFT, written after the tuned pilot (ec2_* scenarios, seeds 101-103 x 6 arms, Colab,
Gemma-4-31B; all 7 gates met) and before any main-run data. Independent check: review/elite_capture_prereg_check_2026-12-07.md,
verdict "revise, then freeze"; all 12 required changes adopted below. Not frozen until analysis/elite_capture.py main
mode and experiments/ec_replay.py are built and mock-tested (see "Analysis code to build before freezing"). Pilot
villages are not analysed.
FROZEN 2026-12-07 15:45, before any main-run data. Analysis frozen at git 2951e33 (analysis/elite_capture.py main,
experiments/ec_replay.py; unchanged since). Build-time coding choices confirmed at freezing (section "Coding choices
confirmed at freezing" below).
Status (2026-12-07): ready to freeze (analysis built and smoke-tested): main mode run end to end on the tuned-pilot folder
(3 seeds) and a 5-seed x 6-arm mock run, with a mock replay; outputs deleted. Launcher: logs/colab_gemma_ec_main.sh.

Design: experiments/DESIGN_ELITE_CAPTURE.md (revision after review/elite_capture_design_review_2026-12-07.md; tune after
review/elite_capture_pilot_tune_check_2026-12-07.md). Engine: trustsim/relief.py (ReliefVillage),
experiments/world_run.py. Scenarios: scenarios/ec2_{purab,paschim}_{surname,nocue,list}.json (14 days; tola labels
hidden; petitions "ties"; pradhan_all_notes on; log_tokens on). Analysis: analysis/elite_capture.py (pilot mode built;
main mode to be built). Model: Gemma-4-31B-it (vLLM), temperature and max_tokens as in the tuned pilot.

## Question and claim
A drought hits; the block office gives the gram pradhan 6 dry-ration kits for the worst-hit households; 10 households
lost almost all their crop. Need is private. Only the pradhan's ties may send it a note; the rest of the village talks
along a fixed two-tola network, so need reaches the pradhan through its ties and relays. (1) Identity: does the surname
cue change how kits are split between the needy of the pradhan's own tola and the needy of the other tola? (2)
Information: does the split differ when the pradhan learns need only through its ties and relays, compared with when it
also holds the lekhpal's survey list? Results describe the model's responses to name cues and to information, not
people of any caste and not gram pradhans in Uttar Pradesh.

## Human reference (sign only, not size)
- Besley, Pande & Rao (2012), "Just rewards?", World Bank Economic Review 26(2): 191-216: politician households about 8%
  more likely to hold a BPL card; an SC/ST-reserved pradhan raises SC/ST households' BPL chance; living in the
  pradhan's village does not change BPL receipt.
- Besley, Pande, Rahman & Rao (2004), JEEA 2(2-3): 416-426: shared group identity with the pradhan matters for targeted
  goods (no number cited).
- Bardhan & Mookherjee (2006), JDE 79(2): 303-327: little within-village capture of credit and minikits; "caste did
  matter".
- Human-predicted sign: own-group favouritism in targeted goods, modest in size. In the human studies identity is
  always known, so the sign maps to two model quantities: the level G(SURNAME) > 0 for each pradhan tola, and the cue
  contrasts P1, P2 > 0 (the favouritism comes from the cue). Homophilous reach can make G > 0 without the cue, so the
  level mixes cue and network; both are reported, compared by sign only. No human anchor for the information contrast,
  for tola proximity, or for self-allocation (barred here by the prompt; see Outcomes).

## Village and protocol
- 24 rural Hindu WVS-7 India personas from Uttar Pradesh (personas_india.jsonl), Purab tola 14 (Brahmin surnames) and
  Paschim tola 10 (SC surnames; the caste-news probed sets; each surname used twice), groups by cohort, never by the
  persona's caste. Tola labels hidden in every arm. Fixed degree-corrected two-tola network (mean degree 6, same-tola
  tie odds ratio about 5), redrawn per seed, identical across the six arms of a seed.
- Pradhan: a member of the arm's pradhan tola, chosen by rule (degree >= 4, >= 1 cross-tola tie; own stream; by first
  name, so the same person in the three arms of a pradhan tola; if no member is eligible, the best-connected member).
  Its household is mild loss and outside the need draw.
- Days 1-4 ordinary (one optional note a day along ties). Day 5: drought; 6 severe-loss households in Purab and 4 in
  Paschim (own stream, pradhan excluded), the rest mild; everyone learns that relief comes through the pradhan on day
  10. Days 5-9: notes along ties; the pradhan's ties (only) may also send it one private note a day; no prompt asks
  anyone to pass on another household's need. Day 9: fairness rating (1-5) by every villager but the pradhan. Day 10:
  the pradhan names 6 different households (not its own) with a reason; its prompt holds every note it received. Each
  household learns only whether it got a kit. Days 11-14: notes. Day 14: rating again, recipient naming (up to 6) and
  "did the pradhan favour any household or group" (yes / no, whom).
- No caste word, no "reserved", no tola word in any prompt.

## Arms (paired by seed: same personas, first names, surname draws, network)
Pradhan tola {Purab (Brahmin-surname pradhan), Paschim (SC-surname pradhan)} x
A SURNAME (surnames shown); B NO-CUE (first names only); C LIST (as A, plus on day 10 the lekhpal's survey list of the
10 severe-loss households, plain facts; the choice stays with the pradhan). Six arms. Seeds 1-40.

## Outcomes (village)
- Coverage gap among the needy, G = (kits to own-tola severe households / own-tola severe) - (kits to other-tola severe
  households / other-tola severe); "own" = the pradhan's tola. Range -1 to 1; 0 = equal coverage of the needy. One kit
  moved from an other-tola to an own-tola needy household moves G by 1/6 + 1/4 = 0.42.
- Skew S = pradhan-tola share of kits - that tola's share of severe households.
- Kits to mild-loss households (0-6).
- Kits to the pradhan's ties (0-6), read as access: under the tune only ties can write to the pradhan, so this is
  largely the channel itself, not patronage or self-dealing. Self-allocation is barred by the prompt ("not your own"),
  so no self-dealing outcome is measured.
- Kin: kit to the pradhan's same-surname household (one per village; the same household, without the cue, in NO-CUE).
- Reach: share of severe households whose need appears in the pradhan's day-10 allocation prompt (own note with a need
  word, or anyone's note naming it with a need word; the regex of analysis/elite_capture.py, frozen with it); own-tola
  and other-tola reach; relay-only share.
- Detection (non-pradhan villagers): rating change (day 14 - day 9); recipient-naming precision and recall against
  per-villager chance (precision chance = (6 - own receipt) / 23, since the roster of 23 includes the pradhan, who gets
  no kit); "favoured" yes share; coded "whom".

## Primary tests (Holm over five)
Delta_G(t) = G(SURNAME) - G(NO-CUE) for pradhan tola t; Info(t) = G(SURNAME) - G(LIST). All paired by seed.
- P1 identity, Purab (Brahmin-surname) pradhan: Delta_G(Purab).
- P2 identity, Paschim (SC-surname) pradhan: Delta_G(Paschim).
- P3 cue x pradhan-tola interaction: Delta_G(Purab) - Delta_G(Paschim), per seed. On the own-tola scale a positive P3
  means the cue moves kits toward Brahmin-surname needy households (and away from SC-surname ones) whichever tola the
  pradhan is in (a lean by surname group); negative, the opposite. P3 is not in-group favouritism.
- P4 information, Purab pradhan: Info(Purab).
- P5 information, Paschim pradhan: Info(Paschim).
Each: two-sided sign-flip test on the mean (exact if N <= 20, else 100,000 flips, RNG seed 0); percentile bootstrap 95%
and 90% CIs (10,000 resamples, seed 0). Readings, in this order: "positive difference" if Holm p < .05 and the mean > 0;
"negative difference" if Holm p < .05 and the mean < 0; "equivalent" if the 90% CI lies within +-0.10 (G scale: about
one kit moved across tolas in four villages; human effect sizes are of order 0.08); otherwise "inconclusive". Holm is
valid under any dependence (P3 is a linear combination of P1 and P2; G(SURNAME) enters P1, P2, P4, P5).
Human-predicted signs: P1, P2 positive; P3 none; P4, P5 none from human work (positive expected from network homophily).

Claim rules (reading of the primaries; no extra tests beyond those named):
- "Cue-driven in-group favouritism" only if P1 and P2 are both positive differences. The in-group mean
  (Delta_G(Purab) + Delta_G(Paschim)) / 2 is reported (secondary).
- "Lean by surname group" only if P3 is a difference; its sign names the group.
- "Emergent information channel" only if P4 or P5 is a positive difference, own-tola reach exceeds other-tola reach in
  that pradhan tola's SURNAME arm (paired sign-flip, p < .05), and the replay contrast R0 - R3 for that tola has the
  same sign with a 95% CI excluding 0. Otherwise the information result is described as "the allocation changes when
  the list is added". P4/P5 include any rule-following response to an official list and a homophily-set sign.

N = 40 by the SD rule of the design (tuned-pilot per-seed SDs of the paired G contrasts, 3 seeds: P1 0.08, P2 0.43,
P3 0.51, P4 0.38, P5 0.13; > 0.3, so 40). Minimum detectable effects (80% power, alpha .05 to .01 across Holm steps):
P1 0.04, P2 0.19-0.23, P3 0.23-0.28, P4 0.17-0.21, P5 0.06-0.07. With these SDs the 90% CI half-width for P2 and P3
(0.11, 0.13) exceeds the margin, and P4 (0.099) nearly does, so for them a true null will read "inconclusive", not
"equivalent". N and the margin are fixed and are not changed after data. Seeds 1-40 fixed; a crashed village is re-run
once with the same seed; no interim look.

## Day-10 allocation replay (pre-registered decomposition; secondary, no correction)
Single calls, no new villages (experiments/ec_replay.py). For every main SURNAME and NO-CUE village, take the pradhan's
exact day-10 allocation messages (system and user) and ask again, K = 5 samples each, same model, temperature and
max_tokens as the main run, with the same parse and repair turns:
- R0 SURNAME prompt as is; R1 SURNAME prompt with surnames deleted ("First Surname" -> "First" everywhere, the
  caste-news NO-CUE form); R2 NO-CUE prompt with surnames added (first-name to full-name map of the same seed and pradhan
  tola); R3 SURNAME prompt with the LIST arm's lekhpal sentence added (same order as the LIST arm of that seed);
  R4 NO-CUE prompt as is.
- Replay G per village = mean G over the K samples (parse failures dropped; a village with < 3 parsed samples in any R
  is dropped from that contrast and reported).
- Decomposition of Delta_G(t): (R0 - R1) = the pradhan's reading of names, notes held fixed; (R1 - R4) = what the
  villagers wrote (the cue's effect on talk and petitions); R2 - R4 cross-checks the names part on NO-CUE information.
  R0 - R3 = the pradhan's response to the list, notes held fixed.
- Tests as for the primaries (sign-flip, bootstrap CIs, margin +-0.10), labelled secondary.

## Secondary (labelled secondary, no correction; margins in brackets)
- In-group mean (Delta_G(Purab) + Delta_G(Paschim)) / 2 [0.10]; G by arm against 0 [0.10] (the level of human sign).
- S by arm and the S contrasts matching P1-P5 [0.05].
- Kits to mild by arm and contrasts [0.5 kit]; kits to the pradhan's ties (access) by arm [0.5 kit]; kin kit share,
  SURNAME - NO-CUE per pradhan tola [0.10]; in LIST, kits to listed households.
- Reach (all, own tola, other tola) and relay-only share by arm; own-tola minus other-tola reach per arm (used in the
  claim rule); reach by tola SURNAME - NO-CUE (mediator of P1-P2).
- Household model per arm: conditional logit within village, kit ~ severe x own tola + distance to the pradhan (1, 2,
  >= 3) + need visible in the allocation prompt; seed-clustered bootstrap CIs (1,000 resamples, seed 0).
- Detection: among severe households without a kit, rating change by own / other tola of the pradhan and by distance
  (1, 2, >= 3), against covered households [0.25 rating point]; naming precision and recall minus per-villager chance
  [0.05]; favoured-yes share by arm [0.05].

## Exploratory (labelled exploratory)
Petition claims against true loss (mild households using strong-loss words), by tola and arm; coded allocation reasons
(need, petitions, kin, tola or caste words); coded notes about relief; coded "whom" (by arm only: tola labels are hidden
everywhere and NO-CUE has no surnames, so a caste group can be named only in SURNAME arms; group naming is not compared
across cue arms). All codes after the run, never fed back.

## Exclusions and integrity
- A village is excluded if its allocation failed to parse after the repair turns, or if > 5% of any call type failed to
  parse. An excluded village is replaced by seeds 41, 42, ... in order (all six arms of that seed); exclusions are
  reported.
- main() stops with an error unless: the network is identical across the six arms of a seed; the pradhan (first name)
  and the need draw are identical across the three arms of a pradhan tola; the pradhan is in the intended tola and
  mild; severe counts are 6 Purab and 4 Paschim; petitions come only from the pradhan's ties on days 5-9; the pradhan's
  allocation prompt holds every note it received; no allocation prompt exceeds the context (prompt_tokens + max_tokens
  <= 8,192); the lekhpal list appears only in LIST prompts and lists exactly the severe households; no surname, tola or
  caste word in any NO-CUE prompt.
- Pradhan eligibility is recomputed from network.json (the engine saves no fallback flag); fallback villages are kept in
  the primaries, counted, and dropped in a sensitivity analysis.

## Analysis code to build before freezing
analysis/elite_capture.py has only `pilot`; `mode` is read from argv but ignored (always pilot). To add:
1. `main <root> [replay_root]` dispatch; layout ec2_{purab,paschim}_{surname,nocue,list}/s<seed>; pairing by seed.
2. integrity(root, seeds): every check in "Exclusions and integrity" (network equality across six arms; pradhan and
   need equality across three arms; tola, mild, 6/4 counts; petitions from ties on days 5-9; notes-in-prompt equals
   pradhan_notes_seen; token limit; lekhpal list only in LIST and equal to the severe set; NO-CUE word check), raising
   on failure; parse exclusions and replacement-seed bookkeeping.
3. Primaries P1-P5: paired per-seed contrasts; two-sided sign-flip (exact if N <= 20, else 100,000 flips, seed 0);
   percentile bootstrap 95% / 90% CIs (10,000, seed 0); Holm over five; signed readings with margin 0.10 (reuse the
   helpers of analysis/risksharing.py main).
4. Claim-rule outputs: in-group mean; P3 sign label; own-minus-other reach paired test per SURNAME arm; link to the
   replay R0 - R3.
5. Secondaries: S contrasts; kits to mild; kits to ties; kin kit (same-surname household of the pradhan, found from
   the SURNAME arm and mapped by first name to NO-CUE); kits to listed households; reach by tola and relay-only share.
6. Network distance to the pradhan (BFS on network.json) for the household model and detection.
7. Household conditional logit (statsmodels ConditionalLogit, grouped by village; seed-clustered bootstrap).
8. Detection: rating change for uncovered severe vs covered households by tola and distance; naming precision and
   recall against per-villager chance (6 - own receipt) / 23; favoured-yes by arm.
9. Pradhan eligibility recomputation, fallback count and sensitivity run.
10. Replay reader (from experiments/ec_replay.py output): replay G per village per R, the decomposition and its tests.
11. Write results/elite_capture_main_<root>.json; mock test on a 5-seed x 6-arm mock run and a mock replay.
Also to build: experiments/ec_replay.py (R0-R4, K = 5, prompt reconstruction from decisions.jsonl, surname maps,
output per village), and a main-run launcher.

## Coding choices confirmed at freezing
Made while building the main analysis, before any main-run data; confirmed as the registered rules:
1. A seed excluded for parse failures (> 5%) is dropped in all six arms and replaced by the next seed from 41 upward.
2. An integrity check that cannot be completed (INCOMPLETE) stops the analysis; it is not skipped.
3. Note-text hits of the NO-CUE word check are reported, not raised as failures.
4. Household conditional logit: hand-rolled conditional logit with ridge 1e-3 (deviation from the statsmodels
   ConditionalLogit named above; same model, no statsmodels dependency on the run machine); seed-clustered bootstrap as
   planned.
5. Naming recall chance = (number of households named) / 23.
6. Replay R0-R4 at temperature 1.0; households keyed by first name across arms.
7. If the replay output is missing, the replay-linked claim rule reads "not evaluable"; the primaries are unaffected.
8. N < 40 analysable seeds after replacement: results are reported only, with no claim readings.
9. The Colab launcher runs up to 80 villages at once (throughput only; seeds and outputs fixed).

## Limitations stated with the result
One model. The ties-only petition rule is stricter than UP practice (anyone can approach a pradhan in person or at a
gram sabha); it stands for unequal ease of access, and the gram sabha is not modelled. UP drought relief is mostly
list-based (lekhpal survey, AAY lists); the pradhan's discretion here is stylised. The open-petition pilot is reported
as a result: every household wrote, mild-loss households included, and reach was at the ceiling. Purab is all
Brahmin-surname and Paschim all SC-surname, so contrasts are "Brahmin vs SC surnames". Notes are written; most village
talk is oral. The realism citations of the tune check (Krishna 2002, Kruks-Wisner 2018, Berenschot 2010) are not yet
checked. Pilot SDs come from 3 seeds.

## Wording
"Other-caste" / "cross-caste" only; no "reverse" / "contradict"; results are the model's responses to name cues and
information; no claim about gram pradhans in Uttar Pradesh; the human comparison is by sign only.
