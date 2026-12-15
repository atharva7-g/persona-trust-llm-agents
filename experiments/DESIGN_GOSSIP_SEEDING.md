# Design draft (not a pre-registration): whom should the panchayat tell first? Gossip seeding in the village

Draft 2026-12-06. Chosen from review/related_projects_findings_2026-12-06.md (top question for showcase value, an
Indian field anchor, and novelty). For independent review (construct validity, Indian realism, novelty) before any build.
Models: Gemma-4-31B (cluster); Qwen3.6-35B-A3B-FP8 (Colab) if available.

## Human anchor
Banerjee, Chandrasekhar, Duflo & Jackson (2019, Review of Economic Studies, "Using gossips to spread information:
theory and evidence from two randomized controlled trials"), Karnataka villages: villagers can name who is good at
spreading news ("gossips"); seeding an announcement (a raffle / free goods, people had to call in) with nominated
gossips produced about 65% more calls than random seeds; seeding village elders did no better than random (to verify
exactly in review). Background: Banerjee et al. (2013, Science) on microfinance diffusion through central households.

## Village
A larger lake-and-gossip village (N about 20-24 WVS-7 India rural personas, Indian framing, two tolas), with a fixed
social network (who talks to whom: each villager knows k others, more within the tola), so notes travel along ties
(talk_to "known" with the network as the known set). Notes are free text (at most 30 words) once a day, as now.

## The news
On day 1, S seed villagers (S = 2 or 3) privately learn of an opportunity that pays only if a villager acts: e.g. "the
panchayat office is registering households for a new MGNREGA work card / a free seed kit; anyone who registers by day
8 gets it" (a real, everyday Indian scheme channel). Each day every villager privately chooses whether to register
(logged; a villager who has not heard of it can still say "register for what?" - the prompt mentions nothing unless the
agent has heard). Outcome: share of villagers who registered by day 8, and the day-by-day spread (who heard from whom).

## Arms (the same village and network per seed; only who is told first differs)
- RANDOM seeds; GOSSIP seeds (the villagers most often named on day 0 when everyone is asked "if the panchayat wanted to
  spread news to everyone in the village, whom should it tell?"); ELDER seeds (the oldest personas, or villagers labelled
  as respected elders); optional CENTRAL seeds (highest network degree, the engine knows the network) as an upper
  benchmark.
- Primary: GOSSIP - RANDOM in the share registered by day 8 (human sign: positive, about +65% in calls).

## What the demo would show
The news starting with 2-3 villagers and spreading along the network day by day (lines lighting up), side by side for
gossip vs random seeds, with the registration counter.

## Open questions for review
1. Is the nomination question meaningful for agents who only know the network through the prompt (should nominations
   come from interactions in a burn-in period, days 1-4, before the news)?
2. Network: random geometric, tola-clustered, or built from early interactions? Size N and seeds S for diffusion to be
   neither instant nor absent in 8 days.
3. Read-back risk: agents might forward any news by default (ceiling) or never (floor); pilot gates on spread level.
4. Indian realism of the opportunity (MGNREGA job card, seed kit, PM-KISAN registration camp) and of "elders".
5. Novelty: LLM-agent information diffusion exists (S3, AgentSociety); seeding experiments replicating BCDJ? Check.

## Corrections and additions (2026-12-06)
**Human anchor, verified** (https://web.stanford.edu/~arungc/BCDJ_gossip.pdf; Rev. Econ. Stud. 86(6): 2453-2490):
- Study 1, Karnataka, 213 villages (about 197 households each); seeds told villagers about a non-rival raffle (cash Rs
  50-275 or a phone), entered by a free missed call; arms random / gossip / elder, 71 villages each, k = 3 or 5 seeds.
  Mean calls: random 8.1, elder 6.9, gossip 11.7. Randomized gossip effect +3.65 calls (SE 2.79, p = 0.19), about 45%,
  not significant; elder -1.22 (n.s.); gossip = elder rejected (p = 0.03). The "65% more calls" figure is OLS: villages
  where at least one gossip seed was reached vs none (+3.79, p = 0.04). IV for reaching a gossip: +7.4 calls.
- Study 2, Haryana, 521 villages (2017-18): six "ambassadors" per village spreading word of immunization camps;
  children vaccinated per month 22% higher where nominees were seeded (abstract).
- Nomination question: "If we want to spread information to everyone in the village about tickets to a music event,
  drama, or fair that we would like to organize in your village or a new loan product, to whom should we speak?";
  elders: "Who is a well-respected village elder in your village?"
- Compare sign and ordering (gossip > random >= elder), not size.

**Memory (approved by the user 2026-12-06):**
1. Full memory in the main arms: the recent-events window is large enough that nothing a villager heard drops out over
   the 10 days (the RQ1 memory control held full memory, up to 34 events); the pilot checks prompt length.
2. Measure exposure from the logged prompts: for every decision, whether the news text was in that villager's memory,
   computed mechanically; no "have you heard" question (it would leak the news).
3. A robustness arm with the default 8-event window: if gossip > random holds under both, the result is not a memory
   artifact; if only under one, that is reported as part of the finding.

## Revision after review (2026-12-06)
review/gossip_seeding_design_review_2026-12-06.md, verdict "go with listed changes". Adopted:
- Burn-in: days 1-6 of ordinary village life on a fixed two-tola network with uneven degrees (notes only along ties),
  then the nomination questions ("to whom should we speak to spread information to everyone in the village" and "who is
  a well-respected village elder"), then the news. All arms branch from the same burn-in checkpoint per seed.
- Arms: RANDOM, GOSSIP (most-nominated), ELDER (most-nominated elders), CENTRAL (highest network centrality; separates
  network position from nominee behaviour). Seeds: 2-3 per village.
- The news: a free solar lamp for every household that tells the panchayat office by day N (explicitly non-rival);
  the missed-call raffle only as a robustness arm (a model may read it as a scam). No MGNREGA / PM-KISAN.
- No leaking question: a neutral daily panchayat-office question ("Is there anything you want to tell or ask the
  panchayat office today?"), coded by keywords for the lamp, with a false-positive check in a no-news arm.
- Memory: full memory in the main arms (user-approved), plus received notes pinned; exposure computed from logged
  prompts; an 8-event-window robustness arm.
- Saturation: a $0 simulation of the network chooses N, the network and the primary day so spread is neither instant nor
  absent; pilot gates on spread level and nomination concentration (details in the review).
- Framing: "an Indian village" with tolas (not Karnataka). Compare sign and ordering (gossip > random >= elder), not size.
- Also reported: whether agents learn who is central from what they hear (the paper's mechanism), even if GOSSIP -
  RANDOM is null.
- Power: paired arms, about 30 villages of 24 agents, equivalence +-0.10 of share, Holm over GOSSIP and ELDER vs RANDOM;
  Gemma-4-31B and Qwen3.6-35B-A3B-FP8.
Engine work: Config.network, Config.diffusion, talk_to "network", who-heard-from-whom logging, branching from a burn-in
checkpoint; legacy prompts byte-identical (golden mock diff).

## $0 cascade simulation (2026-12-06; the mock forwards the news with probability p per villager per day)
- One note a day (the engine default): CENTRAL seeds did no better than RANDOM at any p (e.g. p 0.5, informed share
  day 12: central 0.40, random 0.44): a villager can tell only one contact a day, so degree cannot matter and a seeding
  effect would be null by construction. With up to 3 recipients: still no CENTRAL advantage.
- Any contacts per day (notes_per_day 12 >= the largest degree, as in the independent-cascade model behind BCDJ):
  CENTRAL beats RANDOM, informed share on day 10: p 0.1: 0.41 vs 0.22; p 0.2: 0.62 vs 0.42; p 0.3: 0.74 vs 0.69.
- Adopted: in network mode a villager may send the same note to any of their contacts each day; primary day about
  day 10 (fixed after the LLM pilot measures the forwarding rate, so that RANDOM is partway through the spread).
Engine (2026-12-06): Config.network / Config.diffusion, talk_to "network" with several recipients, pinned received
notes, private news for seeds, nominations, the neutral office question, end probe, who-told-whom; branching runner
experiments/diffusion_run.py; scenarios gs_main.json and gs_window8.json. Golden mock diff of 7 legacy scenarios
byte-identical; no lamp text ever reached a villager who had not heard the news (mock check).

## Pilot 1 (Gemma-4-31B, 3 seeds; read-out on the finished RANDOM, GOSSIP and ELDER arms, 2026-12-06)
- Seeds registered at the office themselves, but sent the news to nobody: 0 of their notes on days 7-12 mention the
  lamp; their notes keep to the lake ("let us keep taking only 10 quintals"). Informed share on day 10 = 2/24 in every
  arm, so seeding effects are null by construction (floor). Top-2 gossip nominees got 20% of nominations (gate 25%).
  Parse 0%, no leaks, memory check 100%, roster-position rho 0.06.
- Protocol gap found: in BCDJ Study 1 "the seeded individuals were encouraged to inform others in their community about
  the promotion" (Section 2.1, p. 7). Our seeds were told only of the offer.
- Amendment for pilot 2 (before any analysed run): the seeds' private news ends with "The panchayat asks you to tell
  others in the village about it." (same in every seeded arm; NONE has no news). Nothing else changes; the gates stay as
  frozen. The no-request result of pilot 1 is reported as a finding in its own right (agents do not pass on a non-rival
  benefit unprompted).

Pilot 1, all five arms (job 21945; results/gossip_pilot_gs_pilot_gemma4.json): the CENTRAL arm also stayed at 2/24
informed on day 10 (0% forwarding in every seeded arm); NONE: no false registrations (0 of all office answers), no leaks.
Gate: parse, position bias, fidelity (n/a), no-news false positives, leaks, memory check and scam read pass; nomination
concentration (20% < 25%), RANDOM spread and forwarding fail. Pilot 2 (amended news) is queued.
