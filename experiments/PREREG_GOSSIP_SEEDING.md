# Pre-registration (DRAFT, freeze-ready, pending the pilot-2 gate): whom should the panchayat tell first? Gossip seeding

Status (2026-12-06): pilot 1 (cluster job 21945; Gemma-4-31B; seeds 101-103; five arms) finished and did not meet the
gate (Amendment 1). Pilot 2 (job 21947; the same seeds with the amended news; results/world/gs_pilot2_gemma4) is
running. This text was completed after pilot 1 and before any pilot-2 data were read, after the independent check
review/gossip_prereg_check_2026-12-06.md. It is frozen when pilot 2 meets the gate; the only values filled in from
pilot 2 are T (by the fixed rule below) and the gate outcome. Nothing else changes after pilot 2.

Design: experiments/DESIGN_GOSSIP_SEEDING.md (revision after review/gossip_seeding_design_review_2026-12-06.md).
Engine: trustsim/world.py (Config.network, Config.diffusion), trustsim/diffusion.py, experiments/diffusion_run.py.
Scenarios: scenarios/gs_main.json (main), scenarios/gs_window8.json (8-event memory robustness, a later run).
Analysis: analysis/gossip.py (pilot mode: gates; main mode: everything below), frozen with this text.

## Human reference
Banerjee, Chandrasekhar, Duflo & Jackson (2019, Rev. Econ. Stud. 86(6): 2453-2490), Karnataka, Study 1: mean calls
random 8.1, elder 6.9, gossip 11.7; randomized gossip effect +3.65 calls (about 45%, SE 2.79, p = 0.19, not
significant); elder -1.22 (n.s.); gossip = elder rejected (p = 0.03). The often-quoted "65% more calls" is an OLS
comparison of villages where at least one gossip seed was reached vs none; it is not the randomized effect and is not
used as the comparator. Study 2 (Haryana immunization): +22% where nominees were seeded. We compare sign and ordering
(gossip > random >= elder), not size.

## Village and protocol
- 24 rural WVS-7 India personas in two tolas (6 women and 6 men per tola); a fixed degree-corrected two-tola network
  (mean degree 4, 80% of ties within the tola, lognormal degree weights, sigma 0.6, minimum degree 2), redrawn per seed.
- Days 1-6: ordinary village life (fishing every second day; a villager may send the same note to any of their network
  contacts each day, up to 12).
- Day 6: nominations ("to whom should we speak to spread information to everyone in the village" and "who is a
  well-respected village elder"), up to 3 names each, roster order shuffled per villager.
- Day 7: S = 2 seeds chosen by the arm privately receive this news text (scenarios/gs_main.json, exactly):
  "The gram panchayat is giving one free solar lamp to every household that gives its name at the panchayat office by
  day 12. There are enough lamps for every household. The panchayat asks you to tell others in the village about it."
  All arms branch from the same day-6 checkpoint per seed.
- From day 7: a neutral daily office question ("Is there anything you want to sign up for or ask for at the panchayat
  office today? Say what, or say nothing."), keyword-coded for the lamp. Received notes are pinned in memory (full
  memory in the main arms).
- Day 12: end probe (whether the offer seemed genuine).
- Estimand: every seed is the same model with the same prompt, so a GOSSIP effect can come only from where the nominees
  sit in the network and from agent-specific forwarding. The estimand is: does seeding the agents' own nominees spread
  the news further than random seeding, given that every seed is asked to spread it? CENTRAL gives the network-only
  upper bound.

## Arms
RANDOM (one draw per village from its own seeded stream), GOSSIP (top-2 gossip nominees, ties broken by a seeded
draw), ELDER (top-2 elder nominees, same tie rule), CENTRAL (top-2 by diffusion centrality, T = 6), NONE (no news). NONE
runs in the main run as a false-positive check only (informed and registered share should be 0); it is not a
comparison arm.

## Outcomes (formulas)
- Informed (mechanical): a villager is informed from the first day they are a seed or receive a note containing a
  keyword ("solar lamp", "lamp", "solar"). Informed share on day d = (number of the 24 villagers with heard_day <= d) /
  24, which includes the 2 seeds (days.jsonl diffusion.heard / 24). "Informed" means received, not understood.
- Primary: informed share on day T. Informed share was chosen over the design review's registered share of non-seeds
  because it measures spread itself and does not depend on whether a villager acts at the office; the registered share
  is secondary.
- Secondary (tested, unadjusted, labelled secondary): registered share on day 12 = (villagers whose office answer
  mentioned a keyword on any day 7-12) / 24, GOSSIP - RANDOM and ELDER - RANDOM.
- Secondary (tested): nomination vs centrality, per village the Spearman rho (average ranks) between gossip-nomination
  counts and diffusion centrality (T = 6), computed once per village; mean rho over villages, sign-flip test against 0,
  bootstrap 95% CI.
- Descriptive: the day-by-day informed curve (mean per day per arm); area under the informed curve (AUC = mean informed
  share over days 7-12); day to 50% informed (villages that never reach 50% counted as 13); who-told-whom chains;
  forwarding rate by arm and for seeds vs non-seeds; share of forwarded news notes that repeat the request ("tell",
  "ask"); the share of villages where a GOSSIP or ELDER seed was chosen by a tie-break, with the chosen seeds' counts;
  the top-2 share of gossip nominations; GOSSIP - ELDER and the ordering gossip > random >= elder (no test).

## Fixed rules filled from pilot 2
- T: the day in {9, 10, 11} at which the pilot-2 RANDOM mean informed share is nearest 0.50; ties go to the earlier day.
  If no day in 9-11 has RANDOM in [0.2, 0.7], the spread gate fails.
- N: 30 villages per model (seeds 1-30). Three pilot villages cannot estimate the variance of the paired difference, so
  N is not set from the pilot.

## Hypotheses, tests and readings (per model)
- H1: GOSSIP - RANDOM in the primary outcome. H2: ELDER - RANDOM.
- Paired by seed. Sign-flip test on the mean paired difference, two-sided (exact enumeration if N <= 20, else 100,000
  Monte Carlo flips with a fixed RNG seed; p = (count + 1) / (B + 1)). Percentile bootstrap over seeds (10,000 draws,
  fixed RNG seed): 95% CI and 90% CI. Holm over {H1, H2} within each model.
- Reading (decided for every case):
  - Difference: Holm-adjusted p < 0.05 and the 95% CI excludes 0; the sign is reported.
  - Equivalent: not a difference, and the 90% CI lies inside [-0.10, +0.10] (TOST at 0.05 per side; no Holm adjustment
    for equivalence).
  - Inconclusive: every other case.
  - Precedence: a result that is a difference and also inside +-0.10 is reported as "a difference smaller than the
    equivalence bound". If the sign-flip p and the bootstrap CI disagree, the sign-flip p is the test and the CI is
    descriptive.
- Mapping to the human sign (fixed now): H1 is in line with the human sign if it is a positive difference; H2 is in line
  with it if it is equivalent or a negative difference. Every other outcome is reported as "differs from the human
  pattern" or "no difference detected". GOSSIP - ELDER and the ordering are descriptive only.
- Ceiling and floor: if the main-run RANDOM mean informed share on day T is > 0.90 (ceiling) or < 0.10 (floor), the
  primary three-way reading is not applied and the result is reported as ceiling (or floor), not as equivalence. The
  pre-specified fallback outcome is then AUC (days 7-12), with the same paired tests and readings, labelled fallback.
- Positive control: CENTRAL - RANDOM, same test and reading. If it is not a positive difference, the design is reported
  as unable to detect a seeding effect at this spread level; GOSSIP - RANDOM is still reported, but an equivalent
  reading is not interpreted as "nominees are no better than random".

## Two models
Analysed separately; no pooling; the Holm family is {H1, H2} within each model. Gemma-4-31B-it (cluster) is primary.
Qwen3.6-35B-A3B-FP8 runs only after its own 3-village pilot meets the same gates at the same T (Gemma's T), on seeds
1-30 (cluster or Colab); if its pilot fails, that is reported and Qwen is not run (as in the drought study).

## Exclusions
A village (seed) that cannot finish the burn-in or any arm is excluded in all arms together, so pairing holds; no
replacement seeds; every exclusion is reported with its reason. Gates apply to pilots only: in the main run parse
failures, memory check, NONE false positives and scam read are reported and no village is dropped on them, with one
exception: a village with any leak (lamp text in the prompt of a villager who never heard the news) is excluded, with
the reason reported. Keyword-coding guard: if NONE has an informed share above 0.02, or any note on days 1-6 contains a
keyword, this is reported and all keyword notes in 5 villages (the lowest seeds) are checked by hand; the coding is not
changed after the main run.

## Pilot villages
Pilot villages (seeds 101-103, pilot 1 and pilot 2, any model) are not analysed and not pooled with the main run; they
are used only for the gates and T. Main seeds 1-30 do not overlap with them. The pilot-1 no-request result is reported
descriptively as a separate finding (3 villages, no test).

## Gates (frozen before pilot 1; nomination gate changed by Amendment 2; analysis/gossip.py pilot mode)
parse < 5%; nominee distinctness (Amendment 2); |roster-position rho| < 0.3; RANDOM informed share on day T in [0.2,
0.7]; forwarding 20-90%; fidelity >= 80%; no-news false registrations <= 2%; no leaks; memory check 100%; scam read
<= 10%. A gate that cannot be computed (for example fidelity with no news notes) is reported as n/a and does not count
as met.

## Stop rule
One change was allowed after pilot 1 (Amendment 1). If pilot 2 fails any gate, the main run does not start; the study is
then reported as pilot findings (the no-request result of pilot 1 and the pilot-2 result).

## Robustness (later run, pre-registered now)
gs_window8 (8-event memory window, notes not pinned) runs after the gs_main run on the same seeds 1-30 and the four
seeded arms (NONE optional), with the same T and the same frozen code; it does not change the primary reading. Same sign
of the point estimate and the same three-way reading under both: not a memory artifact; otherwise the difference is
reported as part of the finding; if either reading is inconclusive, it is reported as inconclusive robustness. Its
memory check is descriptive (notes are not pinned).

## Amendment 1 (2026-12-06, after pilot 1, before any analysed run)
- Pilot 1 finding: all seeds registered for the lamp themselves, but 0% of their notes on days 7-12 mentioned it, in
  every seeded arm including CENTRAL; informed share on day 10 = 2/24 in every arm. Gate failures: nomination
  concentration (top-2 = 20% < 25%), RANDOM spread, forwarding; fidelity could not be computed (no news notes). Passes:
  parse 0%, leaks 0, memory check 100%, roster-position rho 0.06, no-news false registrations 0, scam read 0.
- Protocol gap: in BCDJ Study 1 "the seeded individuals were encouraged to inform others in their community about the
  promotion" (Section 2.1); our seeds were only told about the offer.
- Single change: the seeds' news ends with "The panchayat asks you to tell others in the village about it." (the same in
  every seeded arm; NONE has no news). Nothing else changes. The design review had suggested a permission ("You may tell
  anyone"); the adopted sentence is a request, closer to "encouraged", and may raise forwarding (the ceiling rule above
  covers this). BCDJ encouraged only the seeds; here too the request reaches non-seeds only if a note repeats it.

## Amendment 2 (2026-12-06, after pilot 1, before any pilot-2 data were read): nominee distinctness replaces the
## 25% top-2 share gate
Nominations happen on day 6, before the news, and pilot 2 reruns the same seeds and burn-in, so Amendment 1 cannot
change the top-2 share (20% in pilot 1, gate 25%). The 25% bar is a concentration level, but what the design needs is
that GOSSIP seeds differ from random draws. The gate is replaced by: in at least 2 of 3 pilot villages, each of the two
GOSSIP seeds has at least twice the village mean gossip-nomination count. The top-2 share is reported descriptively.
This change was made after seeing pilot 1 and before reading pilot 2. On pilot 1 the new check is met in 3 of 3
villages (seed counts 7, 7 / 7, 7 / 6, 8 against a village mean of 2.9); this is stated so the reader knows the change
was made with that knowledge.

## Outcome of pilot 2 (2026-12-07; results/gossip_pilot_gs_pilot2_gemma4.json): gate not met; the main run does not start
Gemma-4-31B, seeds 101-103, five arms, the amended news (seeds asked to tell others). Gate items met: parse 0%, roster
position rho 0.06, RANDOM informed share 0.51 on days 9-11 (inside [0.2, 0.7]), fidelity 0.82-0.98, no-news false
registrations 0, no leaks, memory check 100%, scam read 0, nominee distinctness 3 of 3 villages (seed counts 6-10 vs a
village mean of about 2.9). Not met: forwarding (share of an informed villager's later notes that carry the news)
RANDOM 0.135 and ELDER 0.195, below the 0.20 floor (GOSSIP 0.217, CENTRAL 0.253). Under the stop rule the main run
does not start; no amendment is made to pass the gate. Descriptive only (3 villages, not tested): informed share on day
10 RANDOM 0.51, GOSSIP 0.68, ELDER 0.74, CENTRAL 0.72; seeds told their contacts on day 7 and later forwarding was low.
The study continues as the Indian caste-and-scheme-news design (experiments/DESIGN_CASTE_NEWS.md), which measures whom
seeds choose to tell under a recipient budget.
