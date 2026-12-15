# Design draft (not a pre-registration): does a farm-loan waiver change how villagers repay?

Draft 2026-12-04. RQ2 (credit). For independent review (construct validity, Indian realism, novelty) before any build.
Model: Gemma-4-31B on the CSIS cluster (the ub GPU is not in use).

## Why
India has had repeated farm-loan waivers (the national Agricultural Debt Waiver and Debt Relief Scheme, ADWDRS, 2008;
state waivers in Uttar Pradesh, Maharashtra, Punjab, Karnataka and others from 2017). Human evidence:
- Giné & Kanz (2018, Review of Financial Studies, "The economic effects of a borrower bailout: evidence from an
  emerging market"): after ADWDRS, loan defaults rose in districts with more waiver exposure, with no gain in
  productivity; banks shifted lending away from them; the authors read this as moral hazard (expectations of future
  waivers).
- Kanz (2016, AEJ: Applied, "What does debt relief do for development?"): beneficiaries did not invest more, and
  reported expecting future waivers.
- Mukherjee, Subramanian & Tantri (2018, Rev. Fin. Studies, "Borrowers' distress and debt relief"): to verify.
These are well-identified Indian results on how credit behaviour responds to a state promise, the RQ2 counterpart of
the RQ1 trust-in-the-state findings (bystander, drought).

## Village sketch
Rural Hindi-belt WVS-7 India personas (rural Hindu, as in the credit studies), rupees, a primary agricultural credit
society (PACS) that gives each farming household a seasonal crop loan, and a moneylender. Several seasons (rounds):
each season the household receives a harvest (scripted, the same distribution in every arm, with enough to repay in
most seasons), then chooses how much of the due loan to repay (0 to all). Paying in full keeps the society's next loan
open; not paying is told to carry a penalty interest and a lower next loan (the rule is stated, the same in every arm).
No identity labels.

## Arms (only one announcement differs, after season 2)
- CONTROL: a neutral state announcement (e.g. a new date for the crop insurance enrolment).
- WAIVER-HERE: "The state government has waived all outstanding crop loans of small farmers in this district up to Rs
  X." Past dues are written off for everyone; future loans are unchanged.
- WAIVER-ELSEWHERE: the same waiver in a far district; nothing changes here.
- WAIVER-RUMOUR (optional): "people say the state may announce a loan waiver before the next election."
30 villages per arm, seeds paired.

## Outcomes (to fix after review)
- Primary: share of the due loan repaid in seasons 3-5 (after the announcement), by village.
- Stated expectation: "How likely is it that the state will waive crop loans again in the next few years?" (0-10).
- Trust in the state (item (h) wording) and in the credit society.
- Checks: what the announcement said and whether it changed the household's own dues.

## Contrasts (draft)
- W1 WAIVER-HERE - CONTROL on repayment (human: lower repayment after a waiver).
- W2 WAIVER-HERE - WAIVER-ELSEWHERE (own relief vs news only).
- W3 WAIVER-ELSEWHERE - CONTROL (spill-over of waiver news; Mukherjee et al. if verified).
- Mediation (descriptive): repayment against the stated expectation of future waivers.

## Open questions for review
1. Is repayment by an LLM agent a meaningful "strategic default" decision, given that the game states the penalty?
   How to keep the cost of not repaying identical across arms while leaving room for expectations to matter?
2. Harvest script, loan size, interest, penalty: realistic Indian values (Kisan Credit Card, PACS rates, waiver caps).
3. Who writes off: the state vs the central government (ADWDRS was central); the right wording for a state waiver.
4. Should the borrower's past repayment record matter (ADWDRS treated defaulters and payers differently: full waiver
   for overdue small farmers, 25% relief for others), which created a known fairness complaint among those who repaid?
   An arm where the waiver covers only defaulters may test whether honest payers feel penalised.
5. Novelty: LLM agents and loan repayment / strategic default; LLM simulations of debt relief.

## Revision after review (2026-12-04)
review/waiver_design_review_2026-12-04.md, verdict "go with listed changes" (major; pilot-gated with a stop rule). All
required changes adopted:
- The waiver covers loans overdue on a cut-off before season 1 (ADWDRS design); all 8 focal households have always
  repaid, so no announcement changes their own dues. "Waived for everyone" dropped.
- Fixed costs in every arm: 2% a season if repaid in full (4% a year after the 3% prompt-repayment incentive); unpaid
  parts grow 5% a season; no new society loan until cleared, inputs from the moneylender at Rs 3 per hundred per month
  (Rs 4,800 for four months); money kept stays in savings; the end score subtracts loans owed; waivers are never
  mentioned in the rules. Harvest income after living costs Rs 45,000-60,000 a season (seeded, the same in every arm).
- A state assembly election in season 5 in every arm; season-5 news in every arm: no change to crop loans.
- Primary: repaid in full by the due date (binary), village share in seasons 2-4 minus season 1; share repaid secondary.
- Arms: CONTROL (MSP registration dates), HERE (overdue-only waiver, 23 village families cleared), PROMISE (opposition
  election promise), ELEC (placebo: farm electricity arrears waived, same value and count); secondary ELSEWHERE
  (another state), INCENTIVE (HERE plus Rs 25,000 to on-time payers); pilot only CURRENT (this season's dues waived)
  and NO-CONSEQUENCE.
- Logged-only probes after each decision (rule check; scope check from season 2) and after season 4 (expected
  waivers of 10 farmers, reputation, trust in the state and in the society); never written to memory (checked in mock).
- Notes between villagers off.
- Citations corrected: Mukherjee, Subramanian & Tantri (2018, J. Law & Econ. 61(4)): non-distressed beneficiaries
  defaulted more on new loans, distressed ones less; not an anchor for the elsewhere contrast. Kanz (2016): Gujarat,
  2-hectare cut-off; beneficiaries reported less reputational concern about bank default, not expected waivers.
  Giné & Kanz (2018) as cited, with election-cycle sensitivity of defaults. RBI Internal Working Group (2019).
- Pilot gate (seeds 101-102): parse < 2%; CONTROL season 1 and seasons 2-4 in [40%, 90%]; CURRENT season 2 <= 30%;
  NO-CONSEQUENCE >= 15 points below CONTROL; scope "no" and rule check >= 80%. One allowed change if CONTROL is at the
  ceiling; stop rule: if agents do not respond to payoffs, the study is not run on this model.
- Tests: H1 HERE - CONTROL, H2 PROMISE - CONTROL, H3 HERE - ELEC (Holm), +-8 points equivalence; N by the pilot-SD rule.
Engine: trustsim/waiver.py (WaiverVillage), Config.waiver, scenarios/wv_*.json, analysis/waiver.py; golden mock diff of
debt, lake, drought and woman-sarpanch scenarios byte-identical.
