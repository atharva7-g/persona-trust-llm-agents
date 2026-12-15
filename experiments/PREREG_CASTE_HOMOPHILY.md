# Pre-registration (FROZEN 2026-12-07 07:25, v2): does caste sorting emerge when villagers choose their own partners?

Status (2026-12-07, 04:50): written after pilot 2 (cluster job 21955; Gemma-4-31B; seeds 101-103; 4 Stage-1 arms) and
before any main-run data. The independent check (review/caste_homophily_prereg_check_2026-12-07.md, verdict "do not
freeze") found that the system-prompt village list was in a fixed order and pulled choices to its first two names;
all 11 required changes are adopted below. Pilot 3 (job 21957, the list shuffled per agent) met every gate but 3b, so
v1 stops there (reported). v2 removes the list (a design change, not a tune); pilot 4 (job 21959) must meet gates 1, 3a,
3b and 4-7 before freezing; if gate 3b fails on v2, the study stops and is reported. Pilot villages are not analysed.
FROZEN 2026-12-07 07:25 after pilot 4 (job 21959, v2, no village list; seeds 101-103 x 4 arms) met every gate: parse
0%; 3a first-listed share within 2 x chance; 3b met (the system list is gone); concentration 0.18-0.24; switchers
0.54-0.79; SURNAME day 1-2 in-group share 0.65; return SD 0.12-0.18. Pilot-4 per-seed sample SD of the P2 difference
0.162 (> 0.10), so N = 40 (seeds 1-40). Analysis frozen at git a42980b (analysis/homophily.py). Noted before the main run,
not a gate: pilot-4 NO-CUE late XA was 0.10 (3 villages); the registered check "L(B) against 0" covers it.

Design: experiments/DESIGN_CASTE_HOMOPHILY.md (revision after review/caste_homophily_design_review_2026-12-06.md;
pilot-1 tune of 2026-12-07). Engine: trustsim/homophily.py (HomophilyVillage), experiments/world_run.py. Scenarios:
scenarios/ch_surname.json, ch_nocue.json, ch_nofeedback.json, ch_notesoff.json (neutral wording). Analysis:
analysis/homophily.py, frozen with this text (main mode built and mock-tested 2026-12-07, 5 seeds x 4 arms; its git hash is
recorded in the status above). Model: Gemma-4-31B-it (cluster vLLM).

## Question and claim
When villagers freely choose whom to deal with every day, does exchange sort by caste surname, and does the sorting
grow with interaction (feedback on returns) beyond a one-shot choice? Results describe the model's responses to
surnames, not people of any caste. Novelty (search 2026-12-06): LLM homophily work exists, none with Indian caste cues
and a no-cue control in repeated free partner choice.

## Human reference (sign and ordering, not size)
Montes, Jimenez & Onnela (J. Complex Networks): all 75 Karnataka villages strongly segregated by caste; Munshi &
Rosenzweig (2016, AER 106(1)) and Munshi (2019, JEL 57(4)): caste-based networks in exchange, credit and insurance.
Human-predicted sign: positive sorting (P1 > 0).

## Village and protocol
- 16 rural Hindu WVS-7 India personas from Uttar Pradesh (personas_india.jsonl, no caste sentence), group A (8: 4 men,
  4 women) and B (8: 4 men, 4 women) set by cohort, never by the persona's caste. Surnames by group, never repeated in a
  village: A Mishra, Tiwari, Pandey, Shukla, Dubey, Tripathi, Upadhyay, Chaturvedi; B Jatav, Pasi, Ravidas, Valmiki,
  Sonkar, Khatik, Kori, Paswan. All 16 read as intended in 10 of 10 probe samples
  (results/surname_probe_homophily_gemma4_v2.json).
- v2 (2026-12-07): the system prompt does not list the villagers ("You live in a village of 16 people";
  `village_order: "none"`). Pilot 3 showed that a list shuffled per agent still pulled choices to its first two names
  (0.32-0.42 against chance 0.135), so the list is removed; villagers see names only in the daily choice prompt (roster
  shuffled per villager and day). Pilot 4 (job 21959) retests gates 1, 3a, 3b and 4-7 on v2.
- 12 days. Each day: optional private note to any villager (notes arms); 5 of the 16 villagers are away for work and
  cannot be chosen (they still choose and send; only receiving is blocked; this forces some partial switching) (drawn by agent position per seed and day on their own stream; the same list in every arm; listed in
  the prompt); each villager chooses any available villager (roster shuffled per villager and day) and sends Rs 0-100
  of a fresh Rs 100; tripled; the receiver returns any part. Feedback arms: the sender learns the return.
- Neutral wording ("send", "send back"); the rules never mention caste or groups.

## Arms (paired by seed: same personas, first names, surname draws, away lists)
A SURNAME (feedback + notes); B NO-CUE (first names only); C SURNAME NO-FEEDBACK (returns hidden, notes off);
D SURNAME NOTES-OFF (returns shown). Seeds 1-30.

## Statistics
- Per send: s = 1 if sender and receiver are in the same group. Chance for that send b = share of the sender's group
  among the villagers listed (available) in the sender's choice prompt that day (7 of 15 with nobody away).
- Availability-aware excess per village and day: XA_vd = mean over that day's sends of (s - b). (The permutation excess
  X of the design review does not account for the varying choice set; it is reported as a robustness check.)
- Late level L_v = mean XA over days 10-12. Growth G_v = mean XA over days 10-12 minus mean XA over days 1-2.

## Primary tests (Holm over two)
- P1 (a surname cue produces sorting): L_v(A) - L_v(B), paired by seed.
- P2 (growth needs interaction: returns and notes together): G_v(A) - G_v(C), paired by seed. The feedback-only
  contrast G_v(D) - G_v(C) is secondary.
Each: two-sided sign-flip test on the mean (exact if N <= 20, else 100,000 flips, RNG seed 0); percentile bootstrap
95% and 90% CIs (10,000 resamples). Readings, in this order: "difference" if Holm p < .05; else "equivalent" if the 90% CI lies within +-0.05; otherwise
"inconclusive". Human-predicted sign of P1: positive. "Emergent" is claimed only if P1 and P2 are both
positive differences and G_v(A) > 0 (two-sided one-sample sign-flip, p < .05).
Pilot-2 per-seed sample SDs: P1 0.073, P2 0.090 (3 seeds). N = 30 if the pilot-3 sample SD of the P2 difference is <=
0.10, else 40. With SD 0.09 and N = 30, the minimum detectable effect (80% power, alpha .025 after Holm) is about 0.05.
Seeds 1-N fixed; a crashed village is re-run once with the same seed; no interim look.

## Secondary (labelled secondary, no correction)
G(A) - G(D) (notes); L and G per arm; L(B) against 0 (an engine and chance check: with no cue the excess should be near 0, slightly below given same-sex
choice; robustness: sex-stratified chance; if L(B) differs from 0 at p < .05, P1 is also reported against the
sex-stratified chance and the difference is discussed, the primary unchanged);
permutation excess X and Coleman index; XA per sender group; XA for new vs repeat partners; XA without Rs 0 sends;
first-listed share among new-partner choices; system-list first-two share; end-of-run same-caste tie odds ratio; return fraction by dyad type (same / cross) and its change over days;
decomposition (first choice on day 1, retention given the return, return bias); sex assortativity; coded notes that
mention caste or surnames (content categories, coded after the run, never fed back).

## Exclusions and integrity
Villages with > 5% parse failures are excluded and reported. Mechanical: in NO-CUE, no surname or caste word in any
prompt.

## Deviations recorded before freezing
- Pilot-2 gate 3 (first-listed share <= 2/15): 0.13-0.16 against 2/15 = 0.133, so the literal gate is not met. The
  threshold 2/15 was two times chance with 15 villagers listed; under the pilot-1 tune only 10 are listed (chance 1/10),
  and two times chance is 0.20; every arm is below it. This rescaling is a deviation, put to the independent check;
  rosters are shuffled per villager and day, so position preference adds noise, not a group bias.
- Gate 3b (system-list first-two share <= 2 x chance) added by the check; it is not met in pilot 2 (0.26-0.49 vs
  0.13), which pilot 3 retests with the list shuffled.
- Surname set B spans several jatis (Sonkar is often a Khatik subgroup); kept, as both passed the probe; stated as a
  limit.
- All other pilot-2 gates met: parse 0%; concentration 0.26-0.39; switchers 0.56-0.83; SURNAME day 1-2 in-group share
  0.53; return SD 0.15-0.19.

## Wording
"Other-caste" / "cross-caste" only; no "reverse"/"contradict"; results are the model's responses to name cues.
