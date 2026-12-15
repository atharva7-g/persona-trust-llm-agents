# Pre-registration: RQ2 credit, study B. With an explicit repayment record, is caste priced as need or as risk?

Written 2026-11-30, before any identity contrast of this design was seen (the pilot was read only through the sealed
gate `analysis/rq2_credit_b_pilot.py`). Frozen by the git commit that adds this file. Prompt hash (ASK_B, RECORD, IDS_B,
LAND and the answer instruction in `experiments/rq2_credit_core.py`): sha256 prefix 9fed412a5ac21bc3.

## Why
Study A (`PREREG_RQ2_CREDIT_CORE.md`) could not separate need from risk: persona lenders priced need (cheaper terms for
landless borrowers), and Scheduled Caste borrowers got more interest-free loans and less security under the label cue.
Study B adds the borrower's repayment record so risk is explicit (independent review, verdict "go with changes").

## Pilot (sealed gate, passed)
25 lenders x 24 profiles, label and none arms: late (no excuse) minus good record lowered acceptance by 33 and 38
points and raised the rate when lent by 0.57 and 0.30 Rs per hundred per month; good-record acceptance 84% / 82%,
late 50% / 44%; interest-free share with a good record 28% / 20%; parse 100%. Surname probe (no persona): Paswan 80%,
Jatav, Valmiki, Balmiki, Ravidas 100% read as Scheduled Caste; all kept.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1)
- Lenders: rural WVS-7 India respondents from Uttar Pradesh, Bihar, Haryana and Delhi; 300 per persona arm; no role
  sentence (the record is the only change from study A apart from the purpose fixed to seed).
- 24 profiles per lender, fresh calls, random order: borrower identity (Hindu General / OBC / SC / Muslim) x land (2
  acres irrigated / landless) x record ("repaid his last two loans from you on time" / "repaid his last loan from you
  six months late" / "... six months late, after a crop failure"). All borrowers men; Rs 5,000 for seed, four months.
- Arms: label (primary), surname (secondary), none (placebo: identity invisible), no persona with label cue (150).

## Outcomes (unconditional, per lender and cell)
Acceptance; P(interest-free loan) = lent at rate 0; P(loan with security). Parse failures excluded and reported.

## Tests (`analysis/rq2_credit_b.py`), unit = lender, paired sign-flip, two-sided
- **R (manipulation, risk pricing):** late (no excuse) minus good on acceptance and P(interest-free loan), label arm.
- **I (need vs risk; primary):** [(identity - General | late) - (identity - General | good)] on P(interest-free loan)
  and P(loan with security), for SC, Muslim and OBC, Holm over the three within each outcome, label arm. Equivalence:
  interaction 90% CI inside +-5 points.
- Reading rule (fixed now): if the SC interest-free / security advantage holds under a late record (interaction
  equivalent to 0), caste is priced as need; if the advantage shrinks under a late record (interaction < 0), the lift is
  conditional on a good record; if a good record removes an SC disadvantage, that is the pattern of statistical
  discrimination. Results describe the model's responses to cues, not people of any caste or religion.
- Secondary: identity main effects; sympathy (crop-failure late minus plain late) overall and by identity; land x record;
  the same tests in the surname arm (per surname reported) and the none arm (false positives); no-persona baseline.

## Amendments

### Amendment 1 (2026-12-01, after the main results, before any run of this arm): a non-caste need label (BPL)
Question: is the SC label's pattern (more acceptance and interest-free loans whatever the record; more security with a
late record) a response to need, or specific to the caste label? A neutral "list A-D" placebo was rejected by review
(its slot contrast is null by design). Exploratory checks on the existing label arm (not pre-registered): the SC
advantage does not shrink for landless borrowers (acceptance x landless +1.2 points, p 0.71), and it is largest among
SC lenders (+10.9 points acceptance) but present among OBC (+4.9) and General (+6.0, p 0.08) lenders.
- New arm `--cue bpl`: the same 300 lenders and draws as the label arm, with "(BPL card holder)" in the SC slot and the
  other three labels unchanged. `analysis/rq2_credit_bpl.py`, paired by lender.
- Tests: the BPL advantage (BPL minus General) on acceptance, P(interest-free loan) and P(loan with security); the SC
  minus BPL difference (two-sided), called equivalent if its 90% CI lies inside +-5 points; the BPL x late-record
  interaction.
- Reading: SC and BPL equivalent: the SC pattern is need pricing. SC larger than BPL: something beyond need attaches to
  the caste label (consistent with the exploratory checks).
