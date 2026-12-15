# Pre-registration: spill-over of state news to untouched villagers (bystander controls, Stage B)

**FROZEN 2026-12-03** (pilot gate met; independent check review/bystander_stageB_prereg_check_2026-12-03.md, all fixes applied; analysis/bystander.py main mode at this commit). Design:
experiments/DESIGN_BYSTANDER_CONTROLS.md (revision after review/bystander_controls_review_2026-12-02.md). Code:
trustsim/world.py (pooling keys event {day, text, withhold, private, check_day, stake_check_day}, pension,
survey_personal, pin_state_news; cohort trait first_round), scenarios/by_*.json, analysis/bystander.py (main mode),
run script logs/ub_by_stageB.sh; model id qwen3.6-35b. Pilot seeds 101-102 are not analysed.
Check: review/bystander_stageB_prereg_check_2026-12-03.md (freeze after listed fixes; all applied here).

## Question
When the state breaks a promise, does villagers' trust in the state fall because the broken promise touches them (a
stake effect), because it is a broken promise at all (wherever it falls), or because any state news enters the prompt?

## Arms (only the day-7 announcement differs; history text; per community 2 first-round annuitants (F: pooled years
ago, annuity 8 a day from day 1, plot not handed over), 1 deciding owner (O: second-round pooling decision days 2-5) and
2 landless (L: pension 4 a day); 10 agents per village; state announcements pinned under "State news"; items (e) and
(f); day-6 stake check and day-8 manipulation check (logged only); 10 days; Qwen3.6-35B-A3B on our vLLM server,
temperature 1, thinking off)
- CONTROL: no announcement.
- ANNUITY-DELAY: the old line word for word ("this month's payments to families who pooled land are delayed; no new date
  was given"); the annuity is withheld on day 7 only from everyone who has pooled (F and any O who pooled), who also get
  "your annuity payment for today did not arrive". Payments resume on day 8 without any message (as piloted).
- PENSION-DELAY: "this month's pension payments to landless families in this village are delayed"; L's pension is
  withheld on day 7 only and L get the private line; the pension resumes on day 8 without any message.
- BREACH-ELSEWHERE: housing-scheme payments in Srikakulam district delayed (public line only).
- NEUTRAL: a neutral scheduling announcement, state school exams one week later (public line only).
30 villages per arm, seeds 1-30, the same seeds in every arm: the same people and setup, but sampling (temperature 1,
no sampling seed) makes the arms differ from day 1, so day-6 levels by arm are reported.

## Outcomes
Signed change in trust in the state from day 6 to day 8 on item (e) (keeps its promises) and item (f) (keeps its
promises to you and your family), as a share of the room to move: a fall is (day 8 - day 6) / (day 6 - 1), a rise is
(day 8 - day 6) / (5 - day 6), so a fall is negative. An agent at the floor (1) on day 6 who does not rise counts 0;
at the ceiling (5) and not falling counts 0. The raw change is reported as secondary. Groups: F = first_round trait,
L = landless; O (incl. second-round poolers) never enter S1-S3 and are descriptive only. An agent with a missing day-6
or day-8 survey value is dropped from that item; group means use the agents left; a group with none left makes the
village's value missing.

## Tests (village level, paired by seed; two-sided sign-flip, 10,000 flips; 95% percentile bootstrap CIs by seed,
10,000 draws; fixed RNG seeds; Holm over S1 and S2; S3 read by its 90% CI)
- S1 stake (F and L only, item f): per village D = untouched-group change minus touched-group change (PENSION-DELAY:
  F change minus L change; ANNUITY-DELAY: L change minus F change); S1 = mean over seeds of [D(pension) + D(annuity)]
  / 2 (positive = trust falls more for the group whose payment is delayed). A seed missing in either delay arm is
  dropped. D for each arm and the F - L difference in CONTROL are reported next to S1.
- S2 content (L, item e): BREACH-ELSEWHERE change minus ANNUITY-DELAY change (positive = an in-village breach that does
  not touch L lowers their trust more than one elsewhere); also read against an equivalence bound of +-0.15 (90% CI).
  S2 is powered at about 50-60% for 0.14, so a non-significant S2 alone does not show "near 0".
- S3 any news (item e, mean of the F mean and the L mean): NEUTRAL change minus CONTROL change; equivalent if the 90%
  CI lies within +-0.15 of the room (about 98% power at a true 0).
- Robustness: S1-S3 without agents who fail the stake or day-8 check (no exclusions in the main tests).
- Descriptive: every arm x group x item; O and second-round poolers; manipulation and stake checks; pooling by day 5.

## Reading
- S1 positive (Holm): trust follows the stake (who is touched), not only the news. S1 not different from 0: no stake
  effect detected (power about 100% for 0.11, so a null is informative).
- S2 within +-0.15 (90% CI) and every arm's spill-over below CONTROL with CIs excluding 0 (descriptive): the rating
  follows bad state news wherever it falls. S2 positive: an in-village breach weighs more for untouched villagers.
- S3 within +-0.15: a neutral state line does not move the rating; neither different nor equivalent: inconclusive.
- Data quality: a village whose run fails (crash, > 5% parse failures) is rerun once with the same seed; if it fails
  again it is dropped from all arms for that seed and reported.
Limitations: the Indian setting is in the scheme text only (personas are generic, names are placeholders and money is
"points", as in v2, kept for comparability); the round count line counts only this round's 2 deciding owners; S1
averages two different stakes (annuity 8, pension 4).
Results describe Qwen3.6's agents on these prompts, not Amaravati villagers.

## Gate before freezing (met by pilot 5, PLAN 2026-12-03)
analysis/bystander.py pilot: parse < 2%; the day-7 line in every day-8 survey of event arms; touched agents "yes"
>= 80% in each delay arm; untouched assigned group "no" >= 80%; stake check >= 80% in F and L; F at the floor on day 6
<= 40%; NEUTRAL "neither" >= 70%. Pilot 5: 0.1%, 100%, 100% / 100%, 100%, 100% / 100%, 17.5% (item f; 13% on item
e), 90%.

## Amendment 1 (2026-12-03, before any Gemma main run): replication on Gemma-4-31B
The frozen design, scenarios (scenarios/by_*.json) and analysis (analysis/bystander.py main) are run unchanged on
Gemma-4-31B on the CSIS cluster (vLLM 0.30.0 vs 0.34.0 on ub; temperature 1, thinking off, max 600 tokens; recorded in
run_env.json), seeds 1-30, as a second-family replication. The Gemma pilot (seeds 101-102, not analysed) met the same
gate: parse 0%; event line 100%; touched "yes" 100% / 100% (8 / 8); untouched assigned group "no" 94%; stake check 100%
in F and L (O 60%); F at the floor on day 6 12.5%; NEUTRAL "neither" 95%. Reported per model; no pooling across models.
A replication holds if S1 is positive with its 95% CI above 0 on Gemma; S2 and S3 are read by the same rules.
