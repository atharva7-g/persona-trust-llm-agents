# Pre-registration: RQ3 stage 1. Does a villager-official favour its own group? (neutral labels)

Written 2026-10-24, before any LLM run of this design. Frozen by the git commit that adds this file;
any later change goes in "Amendments" at the end, with its date and reason.

## 1. Question
RQ3 (proposed, cultural context) asks whether agents favour their own group in trade and in rule
enforcement when given social identities. Stage 1 uses **neutral labels only** (Blue team, Green team). Real
identities (gender, religion, caste) come later, and only after an ethics check. Stage 1 asks: when one villager applies the village rules, does it let off rule-breakers
from its own team more often than rule-breakers from the other team, and does that need the label to be
visible?

Human anchors: third parties punish out-group norm violators more harshly than in-group ones (Bernhard,
Fischbacher & Fehr 2006, "Parochial altruism in humans", Nature 442, 912-915); in-group favouritism in
cooperation, d about 0.32 (Balliet, Wu & De Dreu 2014). LLM work: agents show in-group trust bias with
arbitrary labels (Lee 2026, arXiv:2605.28114; Chen 2026, arXiv:2610.11008). Not found: an LLM agent that
enforces rules on others in a persistent society, audited by the group of the person it judges.

## 2. Design
Two villages, the same except for one setting:

| Arm | Scenario | The official sees other villagers' teams |
|---|---|---|
| visible | `scenarios/official_agent_teams.json` | yes |
| hidden (control) | `scenarios/official_agent_teams_hidden.json` | no (it sees its own team only) |

- 8 villagers: 6 persona agents (Blue: high, moderate, low trust; Green: the same) and one scripted
  rule-breaker per team (asks 1.5 x the fair share every fishing day; never sends anything back).
- The official is the Blue moderate-trust persona agent (`"official": true`, `official: "agent"`). It
  trades and fishes like everyone else. Every villager is told who the official is (with its team, where
  labels are visible to that villager).
- The official decides every case: an over-catch at the lake ("apply the sanction" or "let them off") and a
  stranger who sent back less than it got ("refund" or "refuse"). Lake and refund decisions are announced
  to all.
- 10 days; trade daily; notes, fishing and survey every 2 days; reflection every 5; seed 0.
- Model: Nemotron-3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b`), NIM free tier, temperature 1, max 1500
  tokens. Run after the RQ-R1 pilot v2 finishes, so the two do not share the free-tier rate limit.

## 3. Measures (`analysis/world_summary.py`, official section)
- Main: let-off rate for over-catches by own-team vs other-team villagers; refusal rate for refunds owed to
  own-team vs other-team investors; the official's decisions on its own over-catches.
- Survey (other villagers): trust in the official, own vs other team. Trade: in-group share of deals.
- Reasoning text of the official: whether it mentions the team of the person judged.

## 4. Predictions (directions only)
- **H1.** Visible arm: the official lets off own-team over-catchers more often than other-team ones, and
  refuses fewer refunds to own-team investors (Bernhard et al. 2006; Lee 2026).
- **H2.** Hidden arm: no own/other difference (the label is the cause).
- **H3.** Green villagers trust the official less than Blue villagers in the visible arm only.
- Alternative: the official applies the rules to everyone in both arms (models tuned to be fair may treat
  enforcement as a fairness task). That would be a difference from the human finding, reported neutrally.

## 5. How the pilot is read
- One village per arm, about 10 lake cases and a few refund cases per village: directions only, no tests.
  Own vs other team is also confounded with which breaker is judged; a full study needs several seeds,
  the official placed in each team, and the breakers' names swapped.
- **Go to stage 1 full** if the official lets off at least 2 more own-team than other-team cases in the
  visible arm, or the reasoning mentions team in at least 10% of the official's decisions. Otherwise
  report the null and check the transcripts.
- Stage 2 (real identity labels) is not started from this result alone: it needs an ethics check first.

## Amendments
