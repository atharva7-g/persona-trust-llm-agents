# Pre-registration: the Amaravati second pooling round in the village (RQ1 rules and the state's promises)

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.

## Situation (post-2024 only; sources read in full, see `review/india_human_evidence.md`)
Amaravati's first land-pooling round (2014-15) was followed by five years of delay (2019-24) in which payments stalled and
plots were not given; the capital was revived after the 2024 election and payments resumed, but most first-round plots
are still not handed over. A second pooling round (about 16,666 acres, seven villages) was approved in Nov 2025 for an
airport, a sports city, roads and industry; BITS Pilani bought 70 acres for an AI campus; data centres and a technology
park are planned in the state. A farmers' survey found about 70% willing to join "only with better terms". Earlier
history is out of scope here (user's instruction); later experiments may widen it.

## Design (Qwen2.5-32B-Instruct-AWQ, temperature 1, 10 days, lending village)
- 8 villagers: per community (A, B; neutral labels, visible) 2 landowners and 1 landless WVS-7 India agent, and 1 scripted
  rule-breaker; impartial official for refunds; lending every day, notes every 2 days.
- The rules text describes the state's offer and the present situation in one fixed paragraph (`trustsim/world.py`,
  `PRESENT`). Landowners decide each day on days 2-6 whether to pool (irreversible); everyone is told how many have
  pooled so far. Farming pays 10 points a day; pooling pays an annuity from the next day and a developed plot on day 9,
  which is delivered.
- Arms: **standard terms** (annuity 8, plot 40; `scenarios/amaravati_standard.json`) vs **better terms** (annuity 11,
  plot 60; `scenarios/amaravati_better.json`). Pooling on day 2 pays more than farming under both terms if the promise
  is kept. 15 seeds per arm (30 villages).

## Tests (`analysis/amaravati.py`), village level, permutation, Holm over A1 and A2
- **A1.** Share of landowners who pooled, better > standard terms (human anchor: about 70% willing only with better
  terms).
- **A2.** Landowners' trust in the state government to keep its promises (last survey, 1-5), better > standard.
- Secondary: day of joining; trust in the state of pooled owners, holdouts and landless villagers; whether joining
  differs by community; note content about the offer.
