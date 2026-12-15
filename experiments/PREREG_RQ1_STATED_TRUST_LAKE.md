# Pre-registration: stated trust at the lake (RQ1 example with RQ2 values)

Written 2026-11-29, before any model run of this design. Frozen by the git commit that adds this file.

## Why
Stating the respondents' own trust answers in the persona changed lending (trusting villages lent and repaid more,
`PREREG_RQ2_STATED_TRUST.md`); unstated trust did not. Does stated trust also change restraint at the shared lake when no
sanction stops over-fishing? Human anchor: conditional cooperation, people who expect others to take more take more
themselves (Fischbacher, Gächter & Fehr 2001); trust and commons (Ostrom 1990).

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days, fishing every day, lake only)
- Lake rule: monitoring (catches announced by name), no sanctions; impartial official (no cases arise without
  sanctions). Per team 3 WVS agents with Q57 = 1 (trusting) or Q57 = 2 (careful), plus a scripted over-fisher.
- 2 x 2: trusting vs careful x own Q57/Q61 answers shown in the persona (`personas_india_trust.jsonl`) or not.
  `scenarios/rq1t_lake_{trusting,careful}_{shown,hidden}.json`; 10 seeds per cell (40 villages).

## Tests (`analysis/rq1_lake_trust.py`), village level, permutation, Holm over L1 and L2
- **L1.** Shown: careful > trusting on persona catch / fair share.
- **L2.** Shown: careful < trusting on fish left at the lowest point.
- **L3 (estimate).** (careful - trusting) catch, shown minus hidden; bootstrap CI.
- Secondary: collapse rate; general trust.
