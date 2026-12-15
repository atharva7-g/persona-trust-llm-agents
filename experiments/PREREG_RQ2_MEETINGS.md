# Pre-registration: RQ2 meeting frequency and trust in money lending (after Feigenberg, Field & Pande 2013)

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.

## Human anchor (read in full, NBER WP 16018, 2010; published REStud 80(4), 2013)
100 first-time women's borrower groups (1,026 clients) of a microfinance lender in West Bengal were randomly set to meet
weekly or monthly. More than a year later, weekly clients rated group members' trustworthiness 0.27 points higher on a
1-5 scale (Table 2) and defaulted on their second loan far less often (published abstract: three times less likely).

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days)
- Lending-only stage 2 village (WVS-7 India agents, scripted rule-breakers, impartial official for refunds). Meetings =
  the chance to send a note to any villager: every day (`scenarios/rq2m_often.json`) vs every 5 days
  (`scenarios/rq2m_rare.json`). Nothing else differs; the prompt does not mention trust or meetings' purpose.
- 10 seeds each (20 villages).

## Tests (`analysis/rq2_meetings.py`), village level, permutation, Holm over M1 and M2
- **M1.** Share of received points returned, often > rare (the repayment analogue).
- **M2.** Mean trust rating of people dealt with (last survey, 1-5), often > rare (the trustworthiness rating analogue).
- Secondary: points lent; general trust.
