# Pre-registration: Amaravati, does a history of broken promises blunt the repair from a kept promise?

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file. The design was
changed after an independent review (below) before this file was written.

## Why
In Amaravati v2 (`PREREG_AMARAVATI_V2.md`) trust in the state sat near the floor, partly because agents are told the
2019-24 stall (annuities and plots stalled; plots still not handed over). Reports from the villages say "the trust took a
beating". The open question is whether, after such a history, a kept promise still restores trust. Two outcomes are
possible: a past breach makes villagers discount good news (smaller repair), or low expectations make a handover a
bigger positive surprise (larger repair). Related: in our lake-only villages trust fell faster than it rose after an
official changed (RQ1 repair study).

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 10 days; as Amaravati v2 otherwise)
2 x 3, 20 villages per cell (seeds 1-20), 120 villages. `scenarios/amah_{hist,new}_{handover,control,delay}.json`.
- History: the post-2024 situation text (as v2) vs "This is a new pooling scheme." (`pooling.history`).
- Day-7 event: plots handed over early to every owner who pooled (+30 points; everyone is told "the state handed over the
  promised developed plots ... earlier than expected"; `pooling.handover_day`) / no event / this month's payments
  delayed (as v2).
- Pooling decisions on days 2-5, before the event. 6 owners and 2 landless per village.

## Measure
Each villager's change in trust in the state (survey item, 1-5) from day 6 to day 8 as a share of the room available:
up divided by (5 - day-6 score), down by (day-6 score - 1), 0 if no change or no room. Averaged per village.

## Tests (`analysis/amaravati_history.py`), village level, one-sided, Holm over R1, R2, D1
- **R1 repair.** Handover > control (pooled over history; permutation).
- **R2 (main question).** Repair (handover - control) is smaller when the history is told than under the new scheme
  (permutation of event labels within history).
- **D1 damage.** Delay < control (pooled over history; replicates v2 G2 with a control at the same day).
- **Check (not in the family).** Pooled share lower when the history is told; size reported.
- Secondary: the same tests on the raw change; on landless villagers only (they hear the news but have no stake, so
  the repair cannot come from receiving a plot); on owners only (selection differs by arm, so descriptive). R2 is
  pre-specified with limited power (detectable about 0.5 SD of the village change at 20 per cell); if R2 is not
  supported we report its estimate and 90% CI rather than a null claim. Transcripts: read 3 handover-arm reasonings in
  the history arm to check the handover is read as a real change, not a contradiction with "still not handed over".
- Notes: the handover is a larger event (+30, all told) than the delay (-8 for pooled owners), so R1 and D1 sizes are
  not compared with each other.

## Independent review (before this file; verdict "go with changes")
H1 (history lowers pooling) is a manipulation check, now outside the family. Floor and ceiling made the 2x2 interaction
uninterpretable, so a no-event control per history level was added and the measure is change as a share of room.
Dose confound (fewer pooled owners receive plots after history) is addressed by the landless-only secondary. Raised to
20 villages per cell.

## Amendments

### Amendment 1 (2026-11-30, after the runs finished, before any result was read)
After the construct review (`review/construct_review_2026-11-30.md`). Nothing in the tests changes; only the reading:
- The pooling check is descriptive only: pooling pays 8 a day against 10 for farming and the plot is never paid inside
  the run, so pooling mostly reflects the payoffs, not trust.
- R1, R2 and D1 are read as changes in the agents' stated trust in the state after announced events (the news is told
  to everyone and the survey item follows it), not as repair of trust in Indian institutions.
- The runs use the original framing (Western names, points worth $1); framing robustness is left to later studies.
