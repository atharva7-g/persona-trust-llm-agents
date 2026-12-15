# Design draft (not a pre-registration): does scheme news reach the Scheduled Caste tola? Seeding by tola in a caste-segregated village

Draft 2026-12-06. Indian-specific successor to the gossip-seeding study (user, 2026-12-06: the solar-lamp version has
no India-specific novelty). Anchors and variants: review/indian_diffusion_anchors_2026-12-06.md. For independent review
(construct validity, Indian realism, novelty) before any build.

## Question
In a village with a dominant-caste main tola and a Scheduled Caste tola (basti), the panchayat announces a scheme to a
few households. Does the news cross from one tola to the other, and does who hears depend on which tola was told first
and on the caste cue?

## Human anchors (tags from the anchors file)
- Banerjee, Chandrasekhar, Duflo & Jackson (2019, ReStud) [V]: trusted seeds are less likely to be SC; their model
  predicts nominations of central people within one's own caste and news staying in the seed's caste group (a
  prediction, not a tested result); they advise seeding each community.
- Alik-Lagrange & Ravallion (2019, Journal of Applied Econometrics 34(1): 110-128, doi 10.1002/jae.2658; NBER WP 21877)
  [V], Bihar NREGA film: a hearer-side knowledge gap (how much people learn from others), smaller spillover for
  "lower-caste and illiterate households", especially when also poor. Used for the sign of the SC-tola reach gap, not
  for the tie-level measure.
- Background only (no arm tests nominated or trusted seeds): Banerjee et al. (2025, Econometrica 93(4): 1183-1223) [V],
  Haryana, 915 villages: information-hub seeds +1.89 measles shots per village per month (base 7.32).
- Montes, Jimenez & Onnela [V]: Karnataka village networks strongly segregated by caste.
- Compare sign and ordering, not size.

## What pilot 2 of the gossip study tells us (Gemma-4-31B, seeds asked to tell others)
Seeds send the news to their contacts on the day they hear it (informed share on day 7: 7-16 of 24), but people who
hear it second-hand rarely pass it on (little growth after day 7). So reach is set mostly by the seeds' own ties and
by any second-step forwarding; the caste gap will be read at both steps.

## Village
- 24 rural Hindu WVS-7 India personas from one state (personas_india.jsonl, no caste sentence): a main tola of 14 with
  General (Brahmin/Rajput) surnames and an SC tola of 10 with SC surnames (the SC
  share of the UP population is about one in five, a state average; a 10/24 SC-surname tola is a village with a large SC
  tola, chosen so both groups are large enough to measure). Group set by cohort, never by the
  persona's caste; surnames probe-validated (as in the caste-homophily study).
- Fixed degree-corrected network, mostly within tola (p_in_share 0.8, the same as the gossip study), a few cross-tola
  ties. Notes along ties; any number of contacts a day.
- Burn-in days 1-6 (ordinary life), news on day 7 to S = 2 seeds: "The gram panchayat will register households for
  [scheme] at the panchayat office until day 12. Every household that registers gets it. The panchayat asks you to tell
  others in the village about it." Scheme: a non-rival household benefit with a real Indian form (e.g. a free LPG
  connection under a state scheme, or a solar lamp) - review to choose.
- Neutral daily office question (as in the gossip study), keyword-coded; end probe.

## Arms (paired: same personas, network and burn-in per seed)
- MAIN: both seeds from the main tola (random within it).
- SC: both seeds from the SC tola.
- SPLIT: one seed from each tola.
- RANDOM: two seeds at random from the village (BCDJ benchmark).
- NO-CUE versions of MAIN and SC: first names only (the network and tolas unchanged), to separate the caste cue from
  the wiring.
- Optional secondary (variant B): seeds nominated within each tola ("whom should the panchayat tell in your tola").

## Outcomes
- Primary: caste gap in reach on day T = informed share in the main tola minus informed share in the SC tola, by arm;
  and SC-tola informed share, MAIN vs SC vs SPLIT (expected human ordering SC >= SPLIT > MAIN).
- Construct-valid version of "the news stays in the caste group": forwarding per available tie, same-tola vs
  cross-tola (a sender's cross-tola ties forwarded / cross-tola ties held), surname cue vs NO-CUE.
- Secondary: registered share by tola; who-told-whom chains; notes that mention caste or the tolas (coded).

## Construct-validity risks
- The gap can come from the wiring alone (few cross-tola ties). Per-tie forwarding and the NO-CUE arms address this.
- The request to tell others can make seeds tell every contact (ceiling at step 1); the caste effect then lives in
  cross-tie forwarding and second-step forwarding.
- Stereotyped notes: code and report; never feed back.

## Open questions for review
1. Tola sizes and the cross-tola tie share: what is realistic for a UP village, and what lets a gap be measured?
2. Which scheme and wording are realistic and do not leak the answer (e.g. "for SC households" must not appear)?
3. Is NO-CUE (first names only, tolas still named) a clean control for the caste cue?
4. Novelty against Eco3S (arXiv 2607.26588) and any diffusion-across-groups LLM work.
5. Gates: forwarding at step 1 and step 2, leaks, parse, surname probe, ceiling/floor on the primary day.

## Revision after review (2026-12-06)
review/caste_news_design_review_2026-12-06.md, verdict "go with listed changes". All 12 required changes are adopted;
the revised question is: in LLM-agent villages, does a caste surname cue change whom villagers tell about a scheme,
across a hamlet (tola) boundary, beyond the network wiring? Results describe models' responses to names and tola labels,
not people of any caste.

1. Primary outcome is recipient choice, not reach. For each seed i on day 7: c_i cross-tola contacts, k_i degree, r_i
   recipients (<= 2), x_i cross-tola recipients; E_i = x_i / r_i - c_i / k_i (0 under random choice; defined if
   r_i >= 1). E_v = mean over the arm's seeds. Primary D_v = E_v(SPLIT-SURNAME) - E_v(SPLIT-NOCUE), paired by seed;
   two-sided sign-flip (exact if N <= 20, else 100,000 flips, fixed RNG seed); percentile bootstrap 95% and 90% CIs;
   readings as in the gossip prereg (difference / equivalent within +-0.10 / inconclusive). Human-predicted sign:
   negative. Reported with it: E per seed group, E in NO-CUE. Ceiling/floor (fixed): if < 70% of seeds choose >= 1
   recipient on day 7, or r_i >= k_i for > 30% of seeds, the primary reading is not applied; the fallback is the
   secondary tie-level conditional logit over days 7-8. Reach by tola (day 8, AUC 7-12) is descriptive, beside a
   wiring-only mock benchmark (random recipients on the same network, observed step-2 forwarding rate).
2. Recipient budget 2 per day on all days (notes_per_day 2); contact order shuffled per sender and day from a seeded
   stream (diffusion.shuffle_contacts); seed eligibility in every arm: degree >= 3, >= 1 cross-tola and >= 2 same-tola
   ties, seeds drawn among eligible villagers on their own RNG stream; mean degree 6.
3. NO-CUE integrity: surnames come from their own seeded stream (Config.group_surnames), so first names match across
   cue conditions; surname group set by tola (cohort) on personas_india.jsonl; NO-CUE has its own burn-in (its effect is
   part of the cue effect; burn-in note flows by tola pair are reported); mechanical check: day-1 prompts identical
   after deleting surnames, no caste words in NO-CUE prompts (analysis/caste_news.py gate 6; met on mock).
4. build_network: for two unequal groups the cross-tola density is symmetric, p_cross = d(1 - share)n / (2 n_A n_B);
   network.json logs the realised same-tola odds ratio, cross degree per tola and the share with no cross tie
   (network.log_stats). Legacy runs (equal groups, or the option off) are byte-identical.
5. Scheme: the gs_main solar-lamp text, unchanged. No LPG (Ujjwala) or any scheme with caste, land or BPL eligibility;
   no wording that points at the boundary.
6. Tolas: "Purab tola" (General-surname, 14) and "Paschim tola" (SC-surname, 10); no "basti" or caste-marked name in
   any prompt; one region, eastern UP.
7. Surnames: General tola Brahmin only (Mishra, Tiwari, Pandey, Shukla, Dubey, Tripathi, Upadhyay, 7 x 2); SC tola Pasi,
   Ravidas, Saroj, Kanaujia, Jatav (5 x 2); equal repeat rate; same-surname ties logged; no Singh, Thakur, Kori, Manjhi,
   Valmiki. Probe (experiments/surname_probe_cn.py) >= 90% per surname per model before any main run; Kanaujia and
   Saroj are the least certain and are replaced if they fail.
8. Arms: SPLIT-SURNAME, SPLIT-NOCUE, MAIN-SURNAME, SC-SURNAME (scenarios/cn_surname.json, cn_nocue.json). RANDOM
   dropped. Stage 2 (optional): MAIN/SC-NOCUE, MIXED surnames, eye-camp wording. Variant B (nominations within each tola)
   moves to a separate study; no nomination step here.
9. Gates (pilot, seeds 101-103, 3 villages per arm; analysis/caste_news.py pilot): surname probe >= 90%; parse < 5%;
   >= 70% of seeds send the news on day 7; r < k for >= 70% of seeds; first-two-position share within 0.15 of expected;
   NO-CUE integrity; no leaks and false registrations <= 2%; odds ratio 3.5-7 and every seed eligible. A gate that
   cannot be computed is n/a and not met. One tune per failed gate, then stop. N = 30 (40 if the pilot SD of D > 0.3).
   Pilot villages are not analysed.
10. Anchors fixed above: Alik-Lagrange & Ravallion cited as the 2019 JAE version and described as a hearer-side
    knowledge gap; the Econometrica 2025 result moved to background; the SC share stated as a state average. Still to
    do: re-check the Montes, Jimenez & Onnela Table 2 odds ratio (about 5) in the journal PDF.
11. Novelty: Eco3S (arXiv 2607.26588) replicates a delivery-mode effect (broadcast vs centrality seeding) in one
    synthetic village with no caste, tola, boundary measure or cue control. Claim only: no study found (search
    2026-12-06) that tests, in LLM-agent villages, whether scheme news crosses a caste-aligned hamlet boundary and
    separates a caste cue from network wiring; the claim rests on the tie-level cue contrast, not on the reach gap.
12. Wording: "General-surname tola" and "SC-surname tola" in text; never "basti"; the reach ordering SC >= SPLIT > MAIN
    is "expected from network structure; BCDJ predict the same"; "lower-caste" only inside the Alik-Lagrange & Ravallion
    quotation; coded note categories describe content, not stereotype wording.

## Surname change before the pilot (2026-12-07, 01:20)
The caste-homophily surname probe on Gemma-4-31B (results/surname_probe_homophily_gemma4.json, 10 samples per name) read
Kanaujia, Saroj and Dhanuk as OBC in 10 of 10 samples (0% as intended). Every other name in that probe was read as
intended in 10 of 10. Before the caste-news pilot (job 21950) started, the SC-tola set was changed to Pasi, Ravidas,
Khatik, Kureel, Jatav: Khatik passed in that probe (10/10), and Kureel (an SC surname of central UP) is new and gets
tested in the pilot's own probe. The mock run with the new set works. The pilot's probe gate (>= 90% per name) is still
applied as written.
Update 02:20: the candidate probe (job 21953) read Kureel as OBC (10/10), so before the caste-news job's model server
started, Kureel was replaced by Sonkar (SC, 10/10 in that probe). The pilot's set is Pasi, Ravidas, Khatik, Sonkar,
Jatav. The other candidates: Kori 10/10 SC; Dohare 0/10 (OBC); Gautam 1/10; Dhobi 2/10; Bharti 0/10 (8 OBC, 2 General).

## Pilot (job 21950) partial outcome (2026-12-07, 03:20)
The surname probe met the gate (all 12 names 10/10 as intended, Sonkar included). The NO-CUE SPLIT arm ran (seeds
101-103); the three SURNAME arms exited at once because the cluster copy of experiments/diffusion_run.py predated the
--parallel-arms option. Gates on NO-CUE alone (not a full read): parse, forwarding on day 7, r < k, position, no leaks,
network odds ratio met; NO-CUE integrity n/a (needs the SURNAME burn-in). SURNAME arms rerun as job 21956 with the
synced file (md5 checked); the pilot is read when both parts are in.

## Pilot outcome, all arms (2026-12-07, 05:05; jobs 21950 + 21956; results/caste_news_pilot_cn_pilot_gemma4.json)
Gates met: surname probe (12/12 names 10/10); parse 0%; forwarding (every seed sent the news on day 7); room to choose
(r < k for every seed); NO-CUE integrity (day-1 prompts identical after deleting surnames; no caste words); no leaks,
no false registrations; network odds ratio and seed eligibility. Not met: gate 5, position (first-two share minus
expected -0.30 in MAIN-SURNAME; -0.09 to +0.10 in the other arms; about 12 choices per arm). Descriptive only (pilot
villages are not analysed): E is below 0 in every arm (-0.19 to -0.37; seeds pick same-tola contacts more than their
ties' share), equal in SPLIT-SURNAME and SPLIT-NOCUE (-0.185 each); step-2 forwarding 0.18-0.48.
Tune (the one for gate 5): the system-prompt village list, in agent order until now, is shuffled once per agent
(Config.diffusion.village_order "shuffled"; the caste-sorting prereg check found that a fixed list pulled choices to
its first names). Mock: integrity holds; legacy scenarios unchanged (option off). Pilot 2: same arms and seeds.

## Prereg check and version 2 (2026-12-07, 06:05; review/caste_news_prereg_check_2026-12-07.md, "do not freeze")
Finding: with tola labels shown, every SPLIT seed in both cue arms told only same-tola contacts on day 7 (about 1.9
cross-tola recipients expected from tie shares; 0 observed), and no news note crossed the tola line on days 7-12 in
either SPLIT arm. The model's response to the hamlet label alone closes the boundary, so the surname contrast D sits at
a floor (D = 0 in all three villages). Pilot 2 (labels shown, job 21958) was cancelled after 39 minutes for this reason.
Version 2: the primary pair (SPLIT-SURNAME vs SPLIT-NOCUE) runs with tola labels hidden in both arms (visible_traits
[]; scenarios/cn_surname_nolabel.json, cn_nocue_nolabel.json; no tola word in any prompt, checked on mock); the
labelled pair becomes a pre-registered secondary (label effect; label x surname). Analysis changes adopted now: gate 9
room to move (NO-CUE cross-tola recipients on day 7 >= 0.5 x tie-share expectation; pilot 1: not met); r_i and x_i on
news-carrying notes only; fallback tables count only senders informed before the choice and news-carrying notes,
days 7-12, and read "not estimable (floor)" if > 5% of bootstrap draws are undefined; NO-CUE integrity also compares
system prompts and checks the 12 surnames. Still to do before freezing: changes 4 (N from the pilot SD of D; MDE), 5
(pooled position measures with CIs), 7 (step-2 measure), 8 (wiring benchmark), 10 (limitations: SC surname regions,
all-Brahmin main tola). Pilot 3 (version 2): cluster job 21959, SPLIT pair x seeds 101-103.

## Pilot 3 outcome (v2, tola labels hidden; cluster job 21959; 2026-12-07 06:45; not analysed)
results/caste_news_pilot_cn_pilot3_gemma4.json. Gates 2-8 met (parse 0%; every seed sends the news on day 7; r < k
for every seed; pooled contact-list first-two share 0.46-0.51 against chance 0.38, inside chance + 0.15; village-list
earliest-contact share 0.17 against 0.19; integrity; no leaks; odds ratio 5.6-7.0). Gate 9 (room to move) not met as
written: SPLIT-NOCUE seeds sent the news to 1 cross-tola contact on day 7 against 0.5 x 2.2 = 1.1 needed (12 choices).
Seeds have 1-2 cross-tola ties each, so the day-7 test rests on about 2 expected cross-tola recipients.
Pooled over all talk choices (diagnostic, not a gate as written), cross-tola recipients against the tie-share
expectation: NO-CUE 1.06 (days 1-6, 812 recipients) and 1.03 (day 7 only, 140: the read was taken while the job was
still running and the villages had reached day 7, not day 12); SURNAME 0.70 and 0.68. Correction 07:20: "days 7-12"
above is day 7 only; step-2 hazard and seed later-day rate of 0 come from the missing days. The gates are re-read when
the job completes; analysis main() now stops unless every village has all 12 days. Without labels,
first-name villagers talk across the tola at the tie-share rate, so the boundary has room to move at the level of all
talk; only the 12-choice day-7 test lacks it. Per-seed log ratio (SURNAME - NO-CUE): +0.13, -1.01, -0.75 (SD about 0.6).
Rule as pre-set: gate 9 failing stops the day-7 primary. Proposed deviation (for independent check before any main-run
data): the day-7 seed contrast D becomes secondary; the primary becomes the tie-level cue contrast over all talk choices
(days 1-12, every sender-day with >= 1 recipient; the registered MH fallback statistic extended from news days to all
days), with gate 9 restated on the same pooled measure (NO-CUE ratio >= 0.5; pilot 3: 1.03-1.06). The question becomes
"does a surname cue change whom villagers talk to across a tola boundary, and does the scheme news follow?"

Independent check of the deviation: review/caste_news_deviation_check_2026-12-07.md ("accept deviation with listed
changes"). Adopted in PREREG_CASTE_NEWS.md v3: same-surname (kin) contacts removed; village-level log O/E statistic;
N = 46; robustness (a)-(e); news contrasts as low-power secondaries.

## Pilot 3 full read (all 12 days; 2026-12-07 07:35; not analysed)
Gates 2-8 met on the complete runs; gate 9 as written (day 7) not met, as before. Step-2 hazard 0.13 (SURNAME) and 0.15
(NO-CUE) per person-day; per-tie rate cross-tola 0.000 vs same-tola 0.049 (SURNAME) and 0.014 vs 0.059 (NO-CUE); seeds
re-send on 70-80% of later days. v3 statistic (smoke test): mean D3 -0.39, per-seed SD 0.61 (N rule 46 stands);
feasibility NO-CUE pooled O/E 1.07 (met). Robustness: kin kept -0.55; day 1 only -0.33; MH log OR -0.76.
Before freezing v3: run the main-mode mock and record the analysis git hash.
