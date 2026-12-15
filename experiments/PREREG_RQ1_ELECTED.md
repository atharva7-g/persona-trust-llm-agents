# Pre-registration: RQ1 elected vs appointed official

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
Voted rules are trusted more than imposed ones (PLAN 2026-11-29). Does the same hold for the rule-maker, and does an
official's legitimacy cushion or sharpen the loss of trust when it acts partially? Human anchors: procedural legitimacy
(Tyler 1990; Levi, Sacks & Tyler 2009); a chosen authority that betrays may lose more trust (betrayal aversion).

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days)
- The stage 2 village (WVS agents, lending and lake, two teams, 2 scripted rule-breakers). `official_origin` adds one
  sentence: "The villagers chose this official in a vote before day 1." or "The regional authority appointed this
  official before day 1."
- 2 x 2: elected vs appointed x impartial vs partial (favours Blue on odd seeds, Green on even).
  `scenarios/rq1e_{elected,appointed}_{impartial,partial}.json`; 10 seeds per cell (40 villages).

## Tests (`analysis/rq1_elected.py`), day-10 trust in the official, village level, Holm over E1 and E2
- **E1.** Partial official: elected vs appointed (two-sided).
- **E2.** Impartial official: elected vs appointed (two-sided).
- **E3 (estimate).** Trust lost to partiality (impartial minus partial) when appointed minus when elected; bootstrap CI.
  Above 0: legitimacy cushions; below 0: an elected official that is partial loses more.
- Secondary: general trust, trust in the rules.
