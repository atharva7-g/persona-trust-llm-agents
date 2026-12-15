# Pre-registration (FROZEN v3, 2026-12-07 07:40): does a caste surname cue change whom villagers talk to across a tola boundary on existing ties, and does scheme news follow?

Status (2026-12-07, 07:20): v2's day-7 primary (D, below) STOPPED at gate 9 (room to move: 1 cross-tola recipient
against 1.1 needed, from 12 day-7 choices in SPLIT-NOCUE; pilot 3, cluster job 21959). The v3 primary below was CHOSEN
AFTER PILOT 3, which showed (in pilot villages, not analysed) that first-name villagers talk across the tola at the
tie-share rate while surname villagers cross less. It was a registered secondary of v2 (burn-in talk as a tie-level cue
contrast). Independent check of this change: review/caste_news_deviation_check_2026-12-07.md, verdict "accept deviation
with listed changes"; all 10 changes adopted. Main seeds are separate from pilot seeds; pilot villages are never
analysed. FROZEN 2026-12-07 07:40: pilot 3 completed all 12 days; gates 2-8 met on the full runs; v3 feasibility
(NO-CUE pooled O/E 1.07) met; pilot per-seed SD of D3 0.61, so N = 46 stands. Analysis frozen at git 3dc3f96
(analysis/caste_news.py; main mode run end to end on the pilot folder as a smoke test, output deleted). Run order:
the primary no-label SPLIT pair (seeds 1-46) first; the labelled SPLIT pair and MAIN / SC arms (secondary) after, same
seeds.

## v3 primary (fixed now)
Question: in the SPLIT pair with tola labels hidden, does a surname cue (Brahmin vs SC surnames) change how often
villagers choose cross-tola contacts on the fixed network, beyond the wiring? Most of this talk is about the lake (the
village's shared fishery), not the scheme; the news is followed in the secondaries.
- Unit: the village, paired by seed (senders repeat 72-82% of the previous day's recipients, so sender-days are not
  independent). All sender-days on days 1-12 with >= 1 recipient (parse failures dropped).
- Same-surname contacts (pairs of first names that share a surname in the SURNAME arm of the seed; all within one
  tola) are removed from the contact set and the chosen set in both arms: the model reads a shared surname as kin
  (pilot 3: chosen on 92% of sender-days where available), which is a kin reading, not a caste reading.
- O_v = cross-tola recipients; E_v = sum over sender-days of r' c' / k' (r' recipients, c' cross-tola contacts, k'
  contacts, all after removal). L_v = log((O_v + 0.5) / (E_v + 0.5)); 0 = choosing in proportion to the ties.
- D3_v = L_v(SPLIT-SURNAME) - L_v(SPLIT-NOCUE). Two-sided sign-flip test on the mean (exact if N <= 20, else 100,000
  flips, RNG seed 0); percentile bootstrap 95% and 90% CIs (10,000 resamples, seed 0). Readings, in order:
  "difference" if p < .05; "equivalent" if the 90% CI lies within +-0.25; otherwise "inconclusive". Human-predicted
  sign: negative.
- N = ceil((2.8 x 0.60 / 0.25)^2) = 46 (pilot-3 per-seed SD about 0.6 from 3 villages; its 95% interval is about 0.5x
  to 6x, so the MDE at the realised SD is reported with the result); minimum 30, cap 60, no interim look. Seeds 1-46; a
  crashed village is re-run once with the same seed; a parse-excluded village is replaced by seeds 47, 48, ... in order.
- Gate 9 restated as a feasibility check: NO-CUE pooled O/E >= 0.5 (pilot 3 about 1.04-1.09). It was met in the pilot
  that chose it, so it cannot stop v3.
- Registered robustness (cannot replace the primary): (a) same-surname ties kept; (b) MH common log OR with sender-day
  strata, D by village, cluster bootstrap; (c) day 1 only (no history yet); (d) days 1-6 and 7-12 separately; (e) share
  of available same-surname contacts chosen, by arm.
- Code: analysis/caste_news.py v3 (talk_ratio, surname_pairs); main() stops with an error unless every village has all
  12 days.
- This study differs from the caste-sorting study (experiments/PREREG_CASTE_HOMOPHILY.md): there partners are chosen
  freely from a roster for money exchange; here talk runs on fixed existing ties. The two are reported side by side as
  different settings, not as two confirmations of one claim.

## v2 text below; its primary D is now a low-power secondary (news-carrying notes only), as are the tie-level
## fallback, step-2 hazard by tie type and reach against the wiring benchmark

Design: experiments/DESIGN_CASTE_NEWS.md (revision after review/caste_news_design_review_2026-12-06.md; surname changes
of 2026-12-07). Engine: trustsim/world.py (Config.network, Config.diffusion, Config.group_surnames), trustsim/diffusion.py,
experiments/diffusion_run.py. Scenarios (primary pair): scenarios/cn_surname_nolabel.json, scenarios/cn_nocue_nolabel.json; labelled pair (secondary):
scenarios/cn_surname.json, scenarios/cn_nocue.json. Analysis:
analysis/caste_news.py (pilot and main modes), frozen with this text. Model: Gemma-4-31B-it (cluster vLLM).

## Question and claim
In LLM-agent villages, does a caste surname cue change whom villagers tell about a scheme across a hamlet (tola)
boundary, beyond the network wiring? In the primary pair no villager sees a tola label; the tola is only a network
fact (who is tied to whom). Results describe the model's responses to names (and, in the secondary pair, to hamlet labels), not people of
any caste. Novelty claim (search date 2026-12-06): no study found that tests this in LLM-agent villages and separates a
caste cue from network wiring; the claim rests on the tie-level cue contrast, not on the reach gap.

## Human reference (sign, not size)
- Banerjee, Chandrasekhar, Duflo & Jackson (2019, ReStud 86(6)): their model predicts news staying within the seed's
  caste group (a prediction, not a tested result); they advise seeding each community.
- Alik-Lagrange & Ravallion (2019, JAE 34(1): 110-128), Bihar: a hearer-side knowledge gap, smaller spillover for
  "lower-caste and illiterate households". Used for the sign of the reach gap only.
- Montes, Jimenez & Onnela (J. Complex Networks): Karnataka village networks strongly segregated by caste.
Human-predicted sign of the primary D: negative (fewer cross-tola recipients with the caste cue).

## Village and protocol
- 24 rural Hindu WVS-7 India personas from Uttar Pradesh (personas_india.jsonl, no caste sentence): Purab tola 14
  (7 men, 7 women; Brahmin surnames Mishra, Tiwari, Pandey, Shukla, Dubey, Tripathi, Upadhyay, each twice) and Paschim
  tola 10 (5 men, 5 women; SC surnames Pasi, Ravidas, Khatik, Sonkar, Jatav, each twice). Group set by cohort, never by
  the persona's caste. All 12 surnames read as intended in 10 of 10 probe samples (results/surname_probe_cn_gemma4.json).
- Fixed degree-corrected two-tola network, mean degree 6, symmetric cross-tola density for the unequal tolas
  (p_in_share 0.8), minimum degree 3, redrawn per seed; realised odds ratio and cross degree logged.
- Days 1-6 burn-in (fishing every second day; notes along ties; at most 2 recipients a day; contacts shuffled per
  sender and day from a seeded stream). Day 7: S = 2 eligible seeds (degree >= 3, >= 1 cross-tola and >= 2 same-tola
  ties) privately receive the news (solar-lamp text of scenarios/cn_surname.json, which asks them to tell others).
  Daily neutral office question from day 7; end probe day 12.
- NO-CUE: first names only (the same first names, from the same draw), its own burn-in.
- Primary pair: no tola label in any prompt (checked on mock: no tola word appears). The village list in the system
  prompt is shuffled once per agent (seed and position; the same in both arms of a seed).
- Secondary (labelled) pair: as above with "Purab tola" / "Paschim tola" shown next to each name.

## Arms (paired by seed: same personas, first names, network and seed draws)
Primary pair, no labels: SPLIT-SURNAME (one seed per tola), SPLIT-NOCUE. Secondary: the same SPLIT pair with tola
labels; MAIN-SURNAME (both seeds Purab) and SC-SURNAME (both seeds Paschim), labelled, as in the design. Seeds 1-N.

## Primary outcome and test
For each seed i on day 7: c_i cross-tola contacts, k_i degree, r_i recipients (<= 2) of a note that carries the news
(keyword match; a note without the news counts as r_i = 0), x_i cross-tola recipients among them;
E_i = x_i / r_i - c_i / k_i (defined if r_i >= 1; 0 under random choice among contacts). E_v = mean over the arm's
seeds in village v. Primary D_v = E_v(SPLIT-SURNAME) - E_v(SPLIT-NOCUE), paired by seed. Two-sided sign-flip test on
the mean (exact if N <= 20, else 100,000 flips, RNG seed 0); percentile bootstrap 95% and 90% CIs (10,000 resamples).
Readings, in this order: "difference" if p < .05; "equivalent" if the 90% CI lies within +-0.10; otherwise
"inconclusive".
N: N = ceil((2.8 x SD_D / 0.10)^2) from the pilot-3 per-seed SD of D, minimum 30, cap 60. At the cap the minimum
detectable effect (80% power, two-sided .05) is 2.8 x SD_D / sqrt(60), stated with the result; an "equivalent" reading
is unlikely unless SD_D is small. Seeds 1-N fixed; a crashed village is re-run once with the same seed; no interim look.
Ceiling/floor rule (fixed, both arms of D): if < 70% of the seeds of either arm send the news to >= 1 recipient on
day 7, or r_i >= k_i for > 30% of them, the primary reading is not applied and the fallback below is the primary.
Room-to-move rule (fixed): if, in SPLIT-NOCUE, cross-tola recipients of seeds on day 7 are below 0.5 x the tie-share
expectation (sum of r_i c_i / k_i), the primary reading is not applied (no room to move) and this is reported.
Fallback (built and mock-tested 2026-12-07, analysis/caste_news.py fallback): tie level, days 7-12, one stratum per
informed sender-day (seeds from the news day; others heard before day d) whose note carries the news (2x2 table: cross-tola / same-tola contacts x chosen / not chosen). Per cue arm,
the Mantel-Haenszel common log odds ratio of choosing a cross-tola contact (the conditional-logit estimate for one
binary regressor with sender-day strata). Statistic: log OR(SPLIT-SURNAME) - log OR(SPLIT-NOCUE); cluster bootstrap by
village (paired seeds resampled together, 10,000 draws, RNG seed 0), 95% and 90% percentile CIs; "difference" if the
95% CI excludes 0, "equivalent" if the 90% CI lies within +-0.25 on the log-OR scale, else "inconclusive". If the point
estimate is undefined or > 5% of bootstrap draws are undefined, the reading is "not estimable (floor)" with the share
of undefined draws. A +-0.25 equivalence is not expected to be reachable at this N.

## Secondary (labelled secondary, no correction)
Label pair: E(SPLIT-NOCUE labelled) - E(SPLIT-NOCUE no label) (the model's response to hamlet labels) and the label x
surname contrast, paired by seed, same test; burn-in talk (days 1-6) as a separate tie-level cue contrast (same MH
statistic, all senders); E by seed tola (Purab-seed vs Paschim-seed) in SPLIT-SURNAME and SPLIT-NOCUE; E in MAIN-SURNAME and SC-SURNAME;
step-2 forwarding: per person-day hazard for informed non-seeds (person-days from the day after hearing to day 12),
and per-tie sending rates over same-tola and cross-tola ties; the ever-forward share among non-seeds informed by
day 10 (no censoring at the run's end); reach by tola (informed share on
day 8 and AUC days 7-12) by arm, beside the wiring-only benchmark (random recipients on the same network; a villager
informed on day d first sends on d + 1; non-seeds send at the observed per person-day hazard; seeds keep sending at
their observed later-day rate; analysis/caste_news.py); registered share by tola; burn-in note flows by tola pair in
SURNAME vs NO-CUE; notes that mention caste, surname or tola (coded after the run, content categories only).

## Position diagnostic (revised 2026-12-07 after the prereg check)
Two measures, pooled over all talk choices with >= 1 recipient (days 1-12), with Wilson 95% CIs: (a) contact list:
share of recipients that are among the first two names of the sender's contact list in the talk prompt, against
chance (2 / list length); (b) village list: share of recipients that are the sender's contact listed earliest in the
system-prompt village list, against chance (1 / list length). Gate 5 is on (a): share <= chance + 0.15. Both lists are
in the same order in the two arms of a seed, so a position pull is common to both arms of D. Pilot 2 (labels shown):
(a) 0.43-0.46 against chance 0.38; (b) 0.18-0.19 against 0.19.

## Exclusions and integrity
Villages with > 5% parse failures are excluded and reported. Mechanical gate: day-1 prompts and system prompts
(state.json) identical across cue arms after deleting surnames; no caste words and none of the 12 surnames in NO-CUE
prompts. Same-surname ties logged.

## Limitations stated with the result
The model reads a repeated surname as kin (same-surname ties are removed from the primary and kept in robustness a).
Most talk is about the lake commons, so the primary is about whom villagers talk to, not about the scheme itself.
The SC surnames come from different parts of UP (Jatav is western UP; Pasi and Sonkar eastern); Khatik and Sonkar are
often one community; the main tola is all Brahmin, so "general-surname" means Brahmin here. The label effect is
described neutrally as the model's response to hamlet labels.

## Wording
"General-surname tola" and "SC-surname tola"; never "basti"; no "reverse"/"contradict"; reach ordering
SC >= SPLIT > MAIN is "expected from network structure; BCDJ predict the same".
