# Pre-registration: RQ1 is the trust-repair asymmetry a memory-window artifact?

Written 2026-11-30, before any run of this design. Frozen by the git commit that adds this file. Design changed after
an independent review (below).

## Why
The lake-only repair study (`PREREG_RQ1_REPAIR_LAKE.md`, Qwen2.5-32B, 16 villages per arm) reported "trust falls faster
than it rises". The construct review noted agents see only the last 8 events, so after a switch to a fair official old
let-offs linger while after a switch to a partial one a let-off appears at once. Re-analysis before this file (disclosed;
`results/rq1_repair_reanalysis.json`): in raw points the fall (day 8 -> 16) is larger (1.40 vs 1.05), but as a share of
the room left the rise is larger (0.54 vs 0.44, p 0.039 two-sided); the clear asymmetry is speed: by day 10 the fall
has used 0.64 of its room and the rise 0.03. This study tests both on a new model and with full memory.

## Design (Qwen3.6-35B-A3B FP8 on the ub server, no thinking, temperature 1, 16 days)
As `scenarios/rq1r_lake_{IP,PI}.json` (lake-only, WVS agents, official switched on day 9), with the last 8 events
(`mem8`) or the last 80 (`memfull`: in practice the whole event history; checked at run end) in each prompt.
`scenarios/rq1m_{IP,PI}_{mem8,memfull}.json`, 16 villages each (seeds 1-16), 64 villages. "memfull" is full event memory;
the reflection note (replaced on days 5, 10, 15) and the per-person summaries (last 3 catches, last 2 notes heard) are
unchanged in both conditions.

## Measure
Village mean trust in the official. Movement as a share of the room with a fixed denominator per arm: IP (impartial ->
partial) moves down, divided by (day-8 trust - 1); PI moves up, divided by (5 - day-8 trust).

## Tests (`analysis/rq1_memory.py`), village level, Holm over the three
- **M1 speed.** mem8: share of room moved by day 10 larger after IP than after PI (one-sided).
- **M1 amount.** mem8: share of room moved by day 16, IP vs PI (two-sided).
- **M2.** The speed asymmetry is smaller with full memory (interaction; memory labels permuted within arm). Read only
  if M1 speed holds.
- Descriptive: the memfull asymmetries; raw changes; changes by team (Blue favoured by the partial official); count of
  let-off lines in prompts; mentions of the official in the day-10 and day-15 notes.

## Reading
M1 speed and M2 supported: the quick drop and slow repair come largely from what agents can still see. M1 speed holds
and M2 not: the lag survives full memory. Results describe stated ratings of announced decisions, not trust in Indian
institutions (construct review).
