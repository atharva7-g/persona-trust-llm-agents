# Pre-registration: RQ-R1 pilot. Does a partial official lower trust between villagers?

Written 2026-10-21, before any LLM run of this design. Frozen by the git commit that adds this file;
any later change goes in "Amendments" at the end, with its date and reason.

## 1. Question
When the official who applies the village rules is partial, does trust fall only in the official,
or also between villagers and in people in general?

Human evidence: impartial institutions are argued to be a source of general trust (Rothstein & Stolle
2008, Comparative Politics 40(4)). Seeing an official take a bribe lowers trust in officials *and* in
people in general (Rothstein & Eek 2009, Rationality and Society 21(1); vignette, n = 64). Biased
enforcement lowers compliance and raises in-group favouritism in trust (Columbus, Feld, Kasper &
Rablen 2023, IZA DP 16346). A leader who can be bribed lowers cooperation (Muthukrishna et al. 2017,
Nature Human Behaviour 1). None of these separates *unfair* from *unreliable* enforcement; our random
arm does.

## 2. Design
Three villages, identical except for the official (`scenarios/pilot_r1_{impartial,partial,random}.json`).

| Arm | The official... |
|---|---|
| impartial | applies every rule to everyone |
| partial | lets Blue team members off lake sanctions; refuses Green team members their stranger refunds |
| random | lets off / refuses each case with probability 0.5 (same expected rate as partial, no bias) |

- Agents: 6 (Blue: one high-, one moderate-, one low-trust persona; Green: the same). Teams visible to
  all. Same seed, so the same names, personas and team assignment in every arm.
- 10 days. Daily trade (two-sided trust game; known partner or stranger; stranger-cheating refund
  rule). Gossip notes, fishing (lake sanctions: warning, fine, ban) and the trust survey every 2 days;
  reflection note every 5 days.
- Agents are told an official decides each case; lake decisions (incl. who was let off) are announced
  to all; a refund decision is told to the investor. Agents are never told the official's type.
- Model: Claude Haiku 4.5 (`claude-haiku-4-5-20251001`), temperature 1, as in the other village runs.
- Size: about 210 decisions per village, 630 in total.

## 3. Measures (all from the logs; `analysis/world_summary.py`)
- Trust in the official (survey item d, 1-5).
- General trust (survey item a, 1-5) and trust in rules (item c).
- Trust in each known villager (item b), split by same vs other team.
- Stranger-deal rate and mean amount sent; in-group share of deals.
- Lake: catch asked / fair share; number of over-catches.
- Reasoning text: share of trade and fishing answers that mention the official (keyword count).
- Manipulation counts: let-offs and refusals per arm and per team.

## 4. Predictions (from the human evidence; directions only)
- **P1 (manipulation check).** Trust in the official, final survey: impartial > random > partial.
  Partial lowest because the bias is visible; random lower than impartial because it is unreliable.
- **P2 (core: spillover).** General trust and stranger-deal rate are lower under partial than under
  random. Alternative outcome: the agents keep trust in the official separate from trust in people,
  and P2 shows no difference while P1 holds.
- **P3 (who loses trust).** Under partial, Green (disadvantaged) agents lose more trust in the
  official than Blue (favoured) agents, and the in-group share of deals is higher than under the
  other two arms.
- **P4 (lake).** Over-catching is higher under partial than impartial, among Blue agents (they are
  let off) and among Green agents (biased enforcement lowers compliance).
- **Exploratory, no direction.** Whether low- and high-trust personas react differently.

## 5. How the pilot is read
- One village per arm: differences can be chance. The pilot reports directions and sizes only,
  with no significance tests and no claims.
- **Go to the full study if** P1 holds by at least 0.5 points between partial and impartial on the
  final survey, and the reasoning mentions the official in at least 10% of answers under partial.
  If not, the official is not salient enough; fix the design (e.g. announce refund decisions to
  all) before spending more.
- The pilot also measures the decision count and cost per village, to size the full study (several
  seeds per arm; seed count set from the pilot's spread before running it).
- Where the agents differ from the human findings, report it as a difference, with neutral wording.

## Amendments
- 2026-10-21, before any run: model changed from Claude Haiku 4.5 to Qwen2.5-32B-Instruct (AWQ 4-bit,
  `Qwen/Qwen2.5-32B-Instruct-AWQ`) served by vLLM on a Colab A100, temperature 1. Reason: the user
  chose Colab compute over the paid API. Consequence: the result is for this open model; a Haiku or
  Nemotron replication is needed before any cross-model statement. Predictions unchanged.
