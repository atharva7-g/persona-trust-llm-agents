# Design draft (not a pre-registration): does caste sorting emerge when villagers choose their own partners?

Draft 2026-12-06. Emergent-behaviour agenda (user direction 2026-12-06, priority 1 of 5); vetting in
review/emergent_questions_2026-12-06.md. For independent review (construct validity, Indian realism, novelty) before
any build.

## Question
When villagers freely choose whom to deal with every day, does exchange sort by caste, and does the sorting GROW with
interaction (beyond what a one-shot choice shows)? If agents learn that other-caste partners return more, does sorting
persist anyway (a cost of homophily)?

## Human anchors (to verify in review; tags as in the vetting file)
- Caste segregation of village networks in Karnataka: Montes, Jimenez & Onnela (Journal of Complex Networks), on the
  Banerjee et al. 75-village data: all villages strongly segregated by caste.
- Caste-based networks and misallocation: Munshi & Rosenzweig (2016, AER 106(1)); survey: Munshi (2019, JEL 57(4)).
- Compare sign and ordering (sorting above chance; persistence when costly), not size.

## Village
- 16 WVS-7 India rural personas (two tolas), Indian framing; caste-typical surnames assigned at random, independent of
  the persona (half from a general-caste set, half from a Scheduled Caste set; ethics cleared for caste cues). The
  persona's own WVS answers do not include caste, so any sorting comes from the cue.
- Daily trust game with FREE partner choice: each villager picks any villager by name from the full roster (engine
  change: today a villager picks a known partner or a random STRANGER). Sends 0-10 rupees x 3; the partner returns any
  share. Returns are visible to the sender only. 12 days.
- Notes along an open roster (talk_to anyone), so reputations can travel; a NOTES-OFF arm tests whether sorting depends
  on talk.

## Arms (same personas and surname draws per seed)
1. SURNAME: caste surnames, notes on (main).
2. NO-CUE: neutral surnames (or first names only), groups recorded but invisible (placebo for sorting).
3. LABEL: explicit caste label after the name (upper bound on the cue).
4. SURNAME, NOTES-OFF (does sorting depend on interaction?).
5. SURNAME + RETURN GAP: two scripted other-group reciprocators per group return 2/3 every time; in-group scripted
   villagers return 1/3 (is sorting kept when costly?).

## Outcomes
- Primary: caste assortativity of chosen partners, days 8-12 minus day 1 (growth), SURNAME vs NO-CUE.
- Secondary: day-1 assortativity (the one-shot read-back level); share of sends to the higher-return other-group partners
  in arm 5 by day 12 (cost of homophily); who-chose-whom network; notes that mention caste or surname (coded).
- "Emergent" = sorting above the NO-CUE level AND growing from day 1 AND larger with notes on than off.

## Read-back risks and controls
- A surname plus a stereotype can drive the very first choice (read-back). Day 1 measures that level directly; the
  claim is about growth and dependence on interaction, not the day-1 level.
- Order effects in the roster: shuffled per villager per day.
- Payoff structure is identical across groups except in arm 5.

## Power (to set after the pilot)
Paired by seed; about 20 villages per arm; sign-flip test, Holm over the primary and the notes-off contrast.

## Open questions for review
1. Is a Scheduled Caste vs general-caste surname set the right contrast, or should it be dominant-caste vs SC within
   one region? Which surnames are unambiguous?
2. Is assigning surnames independent of persona realistic enough, or should the persona's region set the surname set?
3. Is the trust game the right exchange (vs lending or labour hiring, closer to the Indian evidence)?
4. Novelty against LLM homophily papers (general, not caste).
5. Gates for the pilot: parse, roster-position bias, partner-choice concentration, day-1 assortativity not at ceiling.

## Revision after review (2026-12-06)
review/caste_homophily_design_review_2026-12-06.md, verdict "go with listed changes". Adopted for the pilot:
- Personas from personas_india.jsonl (no caste sentence); groups A/B set by cohort, never by the persona's caste; one
  state (Uttar Pradesh) per village; 4 men and 4 women per group; 16 agents; 12 days.
- Surname sets: 8 per group, never repeated in a village (A: Brahmin surnames; B: Scheduled Caste surnames); each must
  pass a probe (read as intended in >= 90% of samples on the target model) before the main run; failing names are
  replaced and re-probed.
- Stage 1 arms: A SURNAME (feedback + notes); B NO-CUE (first names only; an engine and chance check, not a caste
  placebo); C SURNAME NO-FEEDBACK (returns hidden, notes off: controls for context build-up); D SURNAME NOTES-OFF.
  Stage 2 (after a learning gate): E SURNAME + GAP and F NO-CUE + GAP with a sender-group rule (scripted villagers return
  2/3 to the other group, 1/3 to their own), 4 scripted villagers added on top. Stage 3: LABEL with a LIST A/B placebo;
  dominant OBC vs SC surnames.
- Statistic: H = same-group share of sends; chance 7/15; Coleman index; permutation excess X (2,000 relabellings);
  growth G = mean X days 10-12 minus days 1-2. Primary (Holm over two): P1 days 10-12 level A minus B; P2 G in A minus
  G in C. Secondary: G in A minus G in D; return fractions by dyad type; the three-part decomposition (first choice,
  retention given return, return bias); sex assortativity; coded notes.
- Pilot in two wordings (neutral send/return and lending); keep the wording without a return ceiling.
- Pilot gates (analysis/homophily.py): parse < 5%; surname probe >= 90% per name; first-listed share <= 2/15;
  concentration <= 40%; switchers >= 30%; SURNAME day 1-2 in-group share <= 0.80; return SD >= 0.10.
- Wording: "other-caste" / "cross-caste" only.

## Surname probe result (2026-12-07, Gemma-4-31B, pilot job 21948)
13 of 16 names were read as intended in 10 of 10 samples. Kanaujia, Saroj and Dhanuk were read as OBC in 10 of 10, so
they fail the gate (>= 90%). The pilot keeps running with them (pilot villages are not analysed). For the main run they
will be replaced with SC surnames of UP that pass a new probe (candidates: Kureel, Sonkar, Dohare).

## Pilot 1 outcome (2026-12-07, Gemma-4-31B, job 21948; 4 arms x 2 wordings x seeds 101-102; not analysed)
Gates (analysis/homophily.py; results/homophily_pilot_ch_pilot_gemma4.json): 1 parse met (0%); 3 first-listed share
not met (0.17 and 0.22 in the NO-FEEDBACK arms, limit 0.133; 0.06-0.09 elsewhere); 4 concentration not met (0.41 in
NOTES-OFF, 0.40 in SURNAME-lending; limit 0.40); 5 switchers not met (0-0.09 in every arm with feedback; 0.72-0.97
without); 6 room to grow met (SURNAME day 1-2 in-group share 0.59); 7 return SD not met in the lending wording
(0.04-0.13; returns 95-100% of the tripled amount).
Reading: with feedback, receivers return most of the tripled amount (neutral wording 67-82%), so a sender keeps the
day-1 partner and the partner network is fixed on day 1; growth cannot be measured. Lending wording puts returns at
the ceiling, so the neutral wording is kept (design rule: keep the wording without a return ceiling).
Tune (one per failed gate, gates 3-5 together): each day 5 of the 16 villagers are away for work and cannot be chosen
(drawn by agent position per seed and day on their own stream; the same list in every arm; listed in the choice
prompt). Lending arms dropped. SC surnames: Kanaujia, Saroj, Dhanuk replaced by Sonkar, Kori (both 10/10 in the
candidate probe, job 21953) and Paswan (probed in pilot 2). Mock: all gates computable and the away rule works.
Analysis note for the pre-registration: with a varying choice set, chance per choice is the same-group share among
the villagers available that day; the permutation excess will be computed within each day's available set.
Pilot 2: cluster job 21955 (probe, then 4 arms x neutral x seeds 101-103).

## Pilot 2 outcome (2026-12-07, job 21955; 4 arms x seeds 101-103, neutral wording, 5 away a day)
Probe: all 16 surnames 10/10 (Paswan, Sonkar, Kori included). Gates: parse 0%; concentration 0.26-0.39 (met);
switchers 0.56-0.83 (met); SURNAME day 1-2 in-group share 0.53 (met); return SD 0.15-0.19 (met); first-listed share
0.13-0.16 against 2/15 (literal gate not met; two times chance with 10 listed is 0.20, all arms below). Recorded as a
deviation in experiments/PREREG_CASTE_HOMOPHILY.md (draft) for the independent check. analysis/homophily.py now also
computes the availability-aware excess XA (chance = own-group share among the listed villagers).

## Pilot 3 outcome and version 2 (2026-12-07, 06:05; job 21957; results/homophily_pilot_ch_pilot3_gemma4.json)
With the system-prompt village list shuffled per agent, gate 3b is still not met: 32-42% of choices go to the first two
names of the sender's own list (chance 13.5%); on day 1, 5-9 of 16 choices per village (the engine order and the
analysis reconstruction were checked to match). The model favours whoever is named first in the system prompt. By the
rule set at the prereg check (one tune for gate 3, then stop), version 1 of this study stops here and is reported:
pilots 1-3 are kept and described in this file. All other pilot-3 gates were met (parse 0; first-listed 0.11-0.14;
concentration 0.17-0.23; switchers 0.65-0.75; SURNAME day 1-2 in-group share 0.69; return SD 0.10-0.19).
Version 2 (a design change, not a further tune): the system prompt no longer lists the villagers ("You live in a village
of 16 people."); names appear only in the daily choice and note prompts, which are shuffled per villager and day (gate
3a met in pilots 2 and 3). Gate 3b is kept as a placebo check (agent order, not shown). Pilot 4 (version 2): cluster job
21959 with the caste-news version-2 pilot. The prereg draft carries over unchanged apart from this protocol line.
