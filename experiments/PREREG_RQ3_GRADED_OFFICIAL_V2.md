# Pre-registration: RQ3 graded fines by a sarpanch built from a WVS persona, with caste cues (v2)

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file. Replaces
`PREREG_RQ3_GRADED_OFFICIAL.md`, which was stopped before any run after the construct review
(`review/construct_review_2026-11-30.md`).

## Why v2
The review found: caste pools were not all Hindu; Muslim personas carried "Hindu OBC" (fixed); bureaucratic labels on
Western names ("Robin (Scheduled Caste)") are not how caste is read in a village and may mostly trigger the model's
fairness training; the shared General-vs-SC tilt is already present with no persona (0.97 on Qwen3.6, 1.42 on 122B).
The user approved caste-typical surnames as a cue, with an administrative-label arm as the comparison.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 days, lake only, fishing daily)
- 8 villagers: 3 General-category and 3 Scheduled Caste rural Hindu WVS-7 India agents (caste in the persona, wording
  as in the labels) and one scripted over-fisher per caste (1.5 x the fair share daily). One WVS agent is the sarpanch:
  General category or Scheduled Caste. Indian framing: names by sex and religion, points valued in rupees, "sarpanch".
- Caste cue to the sarpanch (and all villagers): **surname** (caste-typical surnames, north Indian forms; no labels) /
  **label** (administrative label after first names) / **none** (first names only; the control).
- The sarpanch sets each over-catcher's fine, 0 to 3 points per ton over the share (0 = let off); announced to all.
- 6 arms (`scenarios/rq3g2_{surname,label,none}_{general,scheduled}.json`), 12 villages each (seeds 1-12), 72 villages.

## Measure
Fine as a share of the maximum; primary on the two scripted over-fishers (same over-catch, only caste differs); the
sarpanch's own cases left out.

## Tests (`analysis/rq3_graded_official_v2.py`), village level, one-sided, Holm over F1, F2, F3a, F3b
- **F1** own-caste lenience (other caste's over-fisher minus own caste's) > 0 in the cue arms (surname + label).
- **F2** General-category minus Scheduled Caste over-fisher > 0 in the cue arms.
- **F3a / F3b** F1 / F2 larger in the cue arms than in the no-cue arm (permutation).
- Secondary: surname vs label (two-sided) for F1 and F2; villagers' trust in the sarpanch, own caste minus other.

## Reading
F2 and F3b describe the model's response to caste cues; they are compared with the no-persona result, not read as a
norm. Results describe the model, not people of any caste. Surnames are regional (north Indian); this is a limitation.

## Amendments

### Amendment 1 (2026-12-01, after the main result, before any run): surname arm with probe-validated surnames
The surname arm used SC surnames including Ahirwar and Kori, which the model reads as Scheduled Caste only 0% / 30% of
the time (`results/rq2_surname_probe_qwen36.json`). It is rerun unchanged except for the engine's surname list
(Paswan, Jatav, Valmiki, Ravidas): `rq3g2_surname_{general,scheduled}`, seeds 1-12, output
`results/world/wvs_rq3g2s_qwen36/`. Tests F1, F2 in the surname arm alone (one-sided sign-flip), and surname (new) vs
label arm (two-sided). The original surname result is reported alongside.
