# Design draft (not a pre-registration): RQ2 credit in an Indian village, money lending with real loan terms

Draft 2026-11-30. Goes to an independent review (construct validity, Indian realism, human anchors) before a
pre-registration is written. Nothing is built or run yet.

## Why
RQ2 "money lending" has so far been a trust game: send 0-10 points, tripled, the receiver returns what it likes, framed
in dollars. That measures trust in a stylised exchange, not credit. Village credit in India has principal, interest, a
due date, default with consequences, and a choice between lenders: neighbours and kin, the moneylender, and self-help or
microfinance groups with joint liability.

## Village (proposed)
- Currency: rupees. Each villager earns a daily wage (base about Rs 300-400, scaled by the persona's WVS income decile
  Q288, so some can lend and some must borrow). Wealth carries over.
- Needs: on random days a villager faces a need it cannot cover from savings: a medical bill (must pay, no return) or a
  seed/input purchase that returns more at harvest a few days later (productive). An unmet need has a cost (lost days
  of wage, or lost harvest).
- Loans: a villager in need asks one person (a villager, or the moneylender) for an amount, proposing interest and a due
  day; the lender accepts, declines or counter-offers the interest. On the due day the borrower repays in full, in part,
  or not at all (if it has the cash, it chooses).
- Moneylender (scripted): always lends, high interest (rate to be set from Indian survey data, e.g. AIDIS 2019), strict
  due date, takes a penalty on default.
- Information: a default is known to the lender; whether it becomes public is a design choice (gossip, notes).
- 8 WVS-7 India agents, 12-14 days, the usual surveys (trust in each villager, general trust) plus WVS items.

## Candidate studies (one to be picked first)
1. **Joint liability group (SHG) vs individual lending.** Arm B: villagers are in groups of 4 with a group fund; if one
   member defaults, the group loses access to the next round. Outcome: repayment rate, lending within groups, trust.
   Human anchors: Gine & Karlan (2014, Philippines: removing joint liability did not change repayment); Feigenberg,
   Field & Pande (2013, West Bengal: meeting frequency, trust, default).
2. **Caste or religion of the borrower and access to credit.** Same village with visible caste labels; outcome: loan
   acceptance and interest charged by caste of borrower, and the official/moneylender's terms. Human anchor: to find.
3. **Stated vs unstated trust (replicating our RQ2 result in credit).** Do the respondent's own Q57/Q61 answers, stated
   or not, change who lends, at what interest, and moneylender use?

## Open questions for review
- Rates, wages and need sizes realistic for rural India (sources)?
- Is the borrower's repay/default decision meaningful for an LLM (is default ever chosen; ceiling on repayment)?
- Which study gives a non-trivial, India-specific result first?

## Next: the credit village (draft, 2026-12-01; after studies A, B and the BPL arm)
The vignette studies show how persona lenders price one-shot requests (need pricing; the SC label gets more loans and
interest-free terms, partly beyond what a BPL label gets). Open: do these patterns survive repeated lending with real
consequences? Proposed village (Qwen3.6 on ub; review before any build):
- 8 rural Hindi-belt WVS agents (4 General category, 4 Scheduled Caste; label cue as in study B's label arm, plus a
  none arm), Indian framing, rupees, 8 seasons (one season = about 3 months).
- Each season: income by land (2 landed, 2 landless per caste group), a random need for some agents (seed or medical,
  Rs 5,000), loan requests to a chosen villager with proposed terms (amount, Rs per hundred per month, due season),
  lender accepts / declines / counters; repayment decision when due, with a scheduled shock on some due dates so that
  obligations exceed cash (default from insolvency; the borrower chooses whom to repay first); notes between villagers
  (defaults can spread as gossip).
- Outcomes: loans made and terms by borrower caste; repayment order under insolvency (does a borrower repay a same-caste
  or other-caste lender first?); trust ratings; whether gossip about an SC vs General defaulter changes later lending
  differently.
- Controls: none arm (labels hidden); the vignette results as the benchmark.

### Review of the credit village (2026-12-01): build smaller. Adopted design
The full village would be endogenous (agents pick lenders and terms) and underpowered. Built instead
(`trustsim/debts.py`, `scenarios/debts_{caste,placebo,none}.json`): 8 rural Hindu WVS agents (4 General category, 4
Scheduled Caste), 6 seasons; each agent inherits equal-term debts (Rs 5,000) to villagers; scripted insolvency in
seasons 2 and 4 (two debts due, cash for one: one lender of the agent's own label, one of the other, order
counterbalanced); season 5: a strict moneylender vs a villager (positive check). Comprehension asked before each choice.
Arms: caste label / placebo "list A/B" (own list balanced within caste, caste removed from the persona) / none.
Primary: share repaying the same-label lender first vs 50%, caste minus placebo. Power (review): about 25 villages per
arm for a 10-point effect. Pilot gate (3 villages per arm): comprehension >= 80%; moneylender repaid first > 60%.
