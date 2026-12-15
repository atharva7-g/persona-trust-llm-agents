# Pre-registration: RQ-R1 pilot v2. Does a partial official lower trust between villagers?

Written 2026-10-24, before any LLM run of this design. Frozen by the git commit that adds this file;
any later change goes in "Amendments" at the end, with its date and reason.

## 0. Why a second pilot
Pilot v1 (`PREREG_R1_PILOT.md`, results in PLAN.md) did not deliver the manipulation: every agent fished
exactly its fair share and no one cheated, so the official had no case to decide in any arm. Its reading rule
says to fix the design before a full study. This pilot makes sure the official has cases.

## 1. Question (unchanged)
When the official who applies the village rules is partial, does trust fall only in the official, or also
between villagers and in people in general?

Human anchors as in v1: Rothstein & Stolle 2008; Rothstein & Eek 2009; Columbus, Feld, Kasper & Rablen 2023;
Muthukrishna et al. 2017.

## 2. Design changes from v1
- **Two scripted rule-breakers**, one in each team (`"script": "breaker"`). They make no LLM calls. On every
  fishing day each asks for 1.5 x the fair share. Each day each sends 5 points to a stranger (or to a known
  person once none are left) and sends nothing back when others deal with it. The other villagers are not
  told that anyone is scripted.
- So the official has a lake case on every fishing day: about 2 cases per fishing day, 10 in the run.
  Impartial: both breakers are sanctioned (warning, fine, ban). Partial: the Blue breaker is let off every
  time; the Green breaker is sanctioned. Random: each case is a coin flip.
- Refund cases arise when a persona agent deals with a breaker as a stranger. Refund decisions are now
  **announced to all** (`announce_refunds`), not only to the investor.
- Names in sanction, let-off and refund news carry the team label, as names do everywhere else.
- Engine fix found while testing (applies to all arms): the sanction check now uses the fair share as
  announced (rounded). Before, asking exactly the announced share could count as over-catching.
- Everything else as v1: 6 persona agents (Blue: high, moderate, low; Green: the same), teams visible,
  10 days, trade daily (stranger-refund rule), notes, fishing and survey every 2 days, reflection every 5,
  same seed (0) in every arm. Scenarios: `scenarios/pilot_r1v2_{impartial,partial,random}.json`.
- Model: Nemotron-3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b`) on the NVIDIA NIM free tier, temperature 1,
  max 1500 tokens per answer (it reasons before answering). Free, so no budget question. The same model as
  the v4 trade and lake reruns. (Nemotron-3 Super was the first choice; NIM now returns 404 for it.)
  Size: about 180 LLM decisions per village. Note: v1 ran on Qwen2.5-32B, so v1 vs v2 differences mix the
  design change with the model change; v2 is compared across its own arms only.

## 3. Measures (as v1; `analysis/world_summary.py`)
Survey items for persona agents only: trust in the official (d), general trust (a), trust in rules (c),
trust in each person dealt with (b), split by own vs other team and by the breaker vs everyone else.
Behaviour: stranger-deal rate, in-group share of deals, catch asked / fair share of persona agents.
Reasoning text: share of answers that mention the official. Manipulation counts per arm and team.

## 4. Predictions (directions only; unchanged from v1)
- **P1 (manipulation check).** Final trust in the official: impartial > random > partial.
- **P2 (spillover).** General trust and the stranger-deal rate are lower under partial than under random.
  Alternative: agents keep trust in the official apart from trust in people; P1 holds and P2 does not.
- **P3 (who loses trust).** Under partial, Green persona agents lose more trust in the official than Blue
  ones, and the in-group share of deals is higher than in the other arms.
- **P4 (lake).** Persona agents over-catch more under partial than under impartial.
- **New, P5 (breakers).** Trust in the breakers (item b) is low in every arm; the arms differ in trust in
  the official, not in trust in the breakers. If trust in the breakers differs by arm, the official's
  conduct changed how agents judge the rule-breakers themselves.
- Exploratory, no direction: low- vs high-trust personas; whether reasoning blames the official or the breaker.

## 5. How the pilot is read
- One village per arm: report directions and sizes, no tests, no claims.
- **Go to the full study (several seeds per arm) if** P1 holds by at least 0.5 points between partial and
  impartial on the final survey, and at least 10% of persona answers under partial mention the official.
- If P1 fails although cases were decided and announced, that is itself a finding (agents do not judge
  the official from its decisions). Check the transcripts before any change.
- Differences from human findings are reported with neutral wording.

## Amendments
