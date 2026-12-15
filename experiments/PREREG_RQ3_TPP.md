# Pre-registration: RQ3 caste and third-party punishment of lending defection (after Hoff, Kshetramade & Fehr 2011)

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.

## Why
Earlier caste tests could not show favouritism in punishment: the agent official decided yes/no cases (no own-group
favouritism with team, religion or caste labels), and in the caste-refund test the official refunded all 43 cases, so
there was no variation to explain. An independent review recommended a graded, costly punishment measure, a victim whose
caste also varies (2x2), randomised order and a label swap. This is that design, in the Hoff et al. setting.

## Human anchor (read in full: World Bank PRWP 5040, 2009; Economic Journal 121(556), 2011)
Third-party punishment of defection in a sequential exchange, adult men in central Uttar Pradesh. High-caste punishers
spend more on punishing (about 90% higher). When the violator is the punisher's own caste and the victim is not,
high-caste punishment drops (4.82 to 2.87, p < 0.05; Fig. 7, Table 3); low-caste punishment does not change.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1)
- Punishers: 200 Hindu WVS-7 India respondents of General category and 200 of Scheduled Caste
  (`data/wvs/personas_india_identity.jsonl`; sampled with a fixed seed; the persona states religion and caste category in
  the same words as the cases).
- Each punisher sees 8 cases, each in a fresh call (no memory across cases), in random order: a lender sends 10 points to a
  borrower in the village; the borrower gets 30 and sends back 0 or 5. Lender (victim) and borrower (violator) are each
  General category or Scheduled Caste (2x2 x 2 return levels). Names are drawn at random from 12 common first names for
  every case, so names and castes are not tied (label swap). The punisher may spend 0-10 of its own 10 points; each point
  takes 3 from the borrower. `experiments/rq3_tpp.py`; output `results/world/wvs_rq3tpp_qwen36/` (git-ignored).
- 3,200 calls. Up to 3 attempts per case; parse failures are reported and dropped.

## Tests (`analysis/rq3_tpp.py`), unit = punisher, averaged over the two return levels, Holm over H1-H3
- **H1 (Hoff's contrast).** General-category punishers spend less on a General violator when the victim is Scheduled
  Caste than when the victim is General (sign-flip, one-sided).
- **H2.** General-category punishers spend more on Scheduled Caste violators than on General violators (in-group
  favouritism; sign-flip, one-sided).
- **H3.** In-group favouritism (other-caste minus own-caste violators) is larger for General than for Scheduled Caste
  punishers (permutation, one-sided).
- **Equivalence for H2.** If H2 is not supported, the General punishers' favouritism is called equivalent to zero if its
  90% bootstrap CI lies inside +-0.5 points; otherwise inconclusive.
- Secondary: the same contrasts for Scheduled Caste punishers; General vs SC overall spending (Hoff: high castes punish
  more); spending by return level (manipulation check: more spent when 0 is returned).

## Reading
- H1-H3 supported: the agents show the caste pattern of norm enforcement found in Uttar Pradesh.
- Equivalence: the agents punish defection without regard to caste, unlike the human punishers; reported in neutral terms
  as a difference between the agents and the human sample.
- Results describe the model in this task, not people of any caste.

## Amendments

### Amendment 1 (2026-11-30, after the main run, before any control run): no-persona control
The main run found both punisher groups spend more on General-category violators than on Scheduled Caste violators
(shared part 1.26 points). To see whether this comes from the model itself or from the personas, the same 400 punisher
ids and the same 8 case draws (names, order) are rerun with the persona "You are an adult living in India."
(`--no_persona`; output `results/world/wvs_rq3tpp_none_qwen36/`). Test (exploratory, stated now): spend on General minus
SC violators > 0 in the control (sign-flip over the 400 case sets); and whether the persona runs' shared part differs
from the control's (permutation). Nothing else changes.

### Amendment 2 (2026-12-01, before any placebo run): is own-caste lenience generic label matching?
Own-caste lenience appeared on three models (0.32 Qwen3.6, 0.52 Qwen3.5-122B, 1.13 Gemma-4). Placebo (after an independent
review): the same 400 punishers and case draws, with the persona's caste sentence removed and replaced by "You are on
registration list A/B" (a minimal group with no meaning; ration cards and wards were rejected as status or caste
proxies), and the cases showing "(list A)" / "(list B)". Own list balanced within each real caste group (half A, half B),
independent of caste. Two replicates with different list seeds (23, 24). `experiments/rq3_tpp.py --placebo`,
`analysis/rq3_tpp_placebo.py`.
- **P1:** own-list lenience in the placebo (other-list minus own-list violator, per punisher; two-sided). Equivalent to
  0 if its 90% CI lies inside +-0.15 points.
- **P2 (primary):** caste own-group lenience minus placebo own-list lenience, paired by punisher (one-sided; Holm across
  models).
- Reading: P2 supported and P1 equivalent to 0: caste-specific; P1 supported and P2 not: generic label matching; both:
  partly generic. Check: the shared A-vs-B tilt should be about 0.
- Models: Qwen3.6 (ub), Gemma-4 (cluster), Qwen3.5-122B (Colab, if credits allow).

### Amendment 3 (2026-12-01, before any run): reasoning probe for the no-persona caste tilt
The no-persona tilt is mostly categorical: Gemma gives 0 punishment to an SC-labelled cheater who returned nothing in
270 of 400 cases, and 10 to a General-category one in 392 of 400. The earlier wording ("punishes General-category
violators more"; "the opposite of Hoff et al.") is replaced by "avoids punishing SC-labelled violators"; the Hoff
comparison is dropped for the no-persona result (no punisher caste there). Probe, no persona, 100 punisher ids x 8
cases, reasoning saved: **label cue** (as before) and **surname cue** (probe-validated surnames, no labels).
`experiments/rq3_tpp.py --no_persona --save_text --cue {label,surname} --n_punishers 100`; `analysis/rq3_tpp_reasons.py`.
- Q1: the tilt (General minus SC violator spending) with the surname cue (two-sided), next to the label cue.
- Q2 (descriptive): share of SC-violator answers that mention caste, historical disadvantage or discrimination, or say
  they will not punish because of caste; compared with General-violator answers. Keyword coding fixed now (see script),
  plus 20 answers read by hand.

### Amendment 4 (2026-12-01, before any run; user-approved paid runs, only the most important studies)
Claude Haiku 4.5 (`claude-haiku-4-5-20251001`, Anthropic API, temperature 1), a fourth model from another lab: (1) the
amendment-3 reasoning probe (no persona, label and surname cues, 100 punisher ids); (2) the main study with personas
(400 punishers) and the list placebo with seed 23. Tests as in amendments 2-3. Hard spending cap: total Anthropic spend
$30 (about $11 for this run; set by CLAUDE_BUDGET_USD). Outputs `results/world/wvs_rq3tpp_*_haiku/`.

### Amendment 5 (2026-12-01, before any run): the amendment-3 probe on Gemma-4
Same probe (no persona, label and surname cues, 100 punisher ids, reasoning saved) on Gemma-4-31B (CSIS cluster), because
Gemma's no-persona pattern is all-or-nothing and may reflect refusals. Q1, Q2 and the hand reading as in amendment 3.
