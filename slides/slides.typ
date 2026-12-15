// Preliminary results deck. Build: typst compile slides/slides.typ
// Writing style: Hemingway / Wikipedia framing, ASD-STE100 (~80%): short sentences,
// active voice, one idea per sentence, simple words. Every result slide: one figure + a Finding box.
#import "@preview/diatypst:0.9.3": *
#set text(font: "Inter")

#show: slides.with(
  title: "Persona Traits and Trust in LLM Agents",
  subtitle: "Preliminary results",
  date: "25 November 2026",
  authors: (),
  ratio: 16/9,
  layout: "medium",
  title-color: rgb("#184f95"),
  count: "number",
  toc: false,
)

#set text(size: 12pt)
#show table.cell.where(y: 0): set text(weight: "semibold")
#set table(stroke: (x, y) => if y == 0 { (bottom: 0.7pt + gray) } else { (bottom: 0.3pt + luma(225)) },
           inset: (x: 6pt, y: 5pt))

#let note(body) = text(size: 8pt, fill: rgb("#52514e"), body)
#let finding(body) = block(width: 100%, fill: rgb("#e3eefb"), inset: (x: 10pt, y: 7pt), radius: 3pt)[#text(fill: rgb("#123a6e"))[*Finding.* #body]]
#let caveat(body) = block(width: 100%, fill: rgb("#fde3d6"), inset: (x: 10pt, y: 7pt), radius: 3pt)[#text(fill: rgb("#6b2a0e"))[#body]]


== Aim and three research questions

#text(size: 11.5pt)[
We build a small society of LLM agents that trade, share a lake and live under an official. We ask how trust forms and breaks.

+ *RQ1, rule-makers.* Does the official's fairness (impartial, partial, random, lax) shape trust in the official and between villagers?
+ *RQ2, culture.* Do agents built from Indian World Values Survey respondents carry their respondents' trust into what they say and do?
+ *RQ3, social identities.* Does an agent official favour its own group? Neutral team labels first; real identity labels wait for ethics advice.

*Groundwork:* do persona stories give agents a stable trust trait at all?

*Trust* is a willingness to accept risk from another person or from a set of rules.

#note[The output is a set of hypotheses for studies with people, not a prediction of human behavior. Mayer, Davis & Schoorman 1995; Yamagishi & Yamagishi 1994; Ostrom 1990.]
]


= Groundwork: do personas work?

== A persona sets a trust trait

#grid(columns: (1.1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp0_v4.png", height: 5.0cm)), [
  #set text(size: 11pt)
  *Test.* Same one-shot game on Nemotron-3 Ultra (550B). Each trust level now has 6 different stories, crossed with 4 characters. Dots: the mean of each story.

  *Result.* High 6.2, moderate 3.3, low 0.0 points. Gap +6.2 (CI +4.9 to +7.3). The order holds for all 6 stories and all 4 characters.
])

#finding[The persona sets a stable trait. It does not depend on the wording of one story.]


== But the trait is fragile: benchmark prompts erase it

#align(center, image("fig/bridge.png", height: 4.3cm))

#text(size: 10.5pt)[*Test.* We change a story prompt into the CoopEval format, one step at a time. *Result.* The gap stays at +0.3 to +0.6 for stories. It falls to about 0 with A0/A1 labels.]

#finding[Abstract benchmark prompts remove the persona effect on both models. So all our settings use stories.]


== In a shared lake, rules matter more than the persona

#text(size: 10.5pt)[
*Test.* Groups of 5 agents fish one lake for 12 months under three rule sets: no rules; *monitoring* (every catch shown); *sanctions* (a warning, a fine, then a ban). The safe catch is stated in every condition. Nemotron-3 Ultra, 6 lakes per cell.

#table(columns: (auto, auto, auto, auto), align: (left, center, center, center),
  [*Lakes that survive*], [*No rules*], [*Monitoring*], [*Sanctions*],
  [High-trust group], [6 of 6], [6 of 6], [6 of 6],
  [Moderate-trust group], [5 of 6], [5 of 6], [6 of 6],
  [Low-trust group], [*1 of 6*], [4 of 6], [*6 of 6*],
  [Mixed group], [6 of 6], [3 of 6], [5 of 6],
)
]

#finding[Without rules the persona decides whether the lake survives (high vs low, p = 0.015). Sanctions save the low-trust lakes (p = 0.015).]


= RQ1: does the official's fairness shape trust?

== The village: one persistent society

#grid(columns: (1fr, 1fr), gutter: 14pt, [
  #set text(size: 10.5pt)
  *Built.* The same agents live for many days.
  - *Trade* each day, with a known person or a stranger. Both sides are LLM agents.
  - *Notes:* private messages, so reputation can spread.
  - *Lake:* one shared lake; the stock carries over.
  - *Memory:* a record of each person, plus a short note to self.
  - *Survey:* trust in people, in strangers and in rules.
], [
  #set text(size: 10.5pt)
  *First runs* (Haiku 4.5, 6 agents, 5 days, 3 runs, \$0.67):
  - 0 unusable answers in the last 180.
  - A note spread a warning: "Watch your trades with Avery." The reader then wrote: "Avoid Avery (Sage's warning)."
  - Trades with strangers drop to almost 0 by day 3.
  - Survey answers follow the persona: general trust 4 (high) vs 2–3 (low).
])

#caveat[Every later study runs in this village. The first runs checked the machinery.]


== An official applies the rules

#grid(columns: (1fr, 1fr), gutter: 14pt, [
  #set text(size: 9.5pt)
  *Question.* An official applies the village rules: lake sanctions and the refund when a stranger cheats in trade. If the official is partial, does trust fall only in the official, or also between villagers?

  *Design.* Three villages, the same in all other ways. Two visible teams, Blue and Green.
  #table(columns: (auto, 1fr), inset: 3pt, stroke: 0.4pt + luma(180),
    [*Impartial*], [applies every rule to everyone],
    [*Partial*], [lets Blue off sanctions; refuses refunds to Green],
    [*Random*], [lets off by coin flip: as unreliable, not biased],
  )
], [
  #set text(size: 9.5pt)
  *Predictions* (written before the run):
  - Trust in the official: impartial > random > partial.
  - Partial also lowers general trust and trade with strangers, compared with random. Human anchor: Rothstein & Eek 2009.
  - Green agents lose more trust; trade moves to the own team.
  - More overfishing under the partial official.

  *Cases for the official:* two scripted rule-breakers, one per team. They over-fish and never send anything back. Every decision of the official is announced to all.
])

#caveat[The random arm separates an unfair official from an unreliable one.]


== Agents trust an official who applies every rule

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/r1full.png", height: 5.0cm)), [
  #set text(size: 10pt)
  *Test.* 5 villages per official, 10 days. New: a *lax* official lets everyone off (lenient, not biased). Pre-registered.

  *Result.*
  - Trust in the official: impartial 3.4, partial 1.1 (p = 0.004).
  - A lax official is trusted as little as a partial one.
  - General trust: a small gap, not significant after correction.
  - The favoured team does not trust a partial official more.
])

#finding[Agents trust an official who applies every rule. Letting rule-breakers off costs trust, whether or not it is biased.]


== In the lake alone, the effect is three times larger

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq1_lake_only.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* The RQ1 example on its own: villages that only fish (every day), no lending. The official decides lake sanctions only. Survey-based agents, Qwen, 10 villages per official. Pre-registered.

  *Result.*
  - Trust in the official: impartial 4.28, partial 2.83, lax 2.70 (Holm p < 0.001).
  - The gap is 1.45 points, three times the 0.51 in villages with lending too.
  - Confidence in police, courts and government also falls more under a partial official (p = 0.035).
  - Fishing every 2 days instead: gap 0.92. Both more cases and less distraction raise the effect.
])

#finding[With one clear example, the rule-maker effect is large on Qwen too.]


== Trust falls faster than it comes back

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq1_repair_lake.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Lake-only villages, 16 days. On day 9 a new official replaces the old one; all villagers get the same neutral notice. Qwen, survey-based agents, 8 villages per arm. Pre-registered.

  *Result.*
  - Under a new impartial official trust climbs back almost to the always-impartial level (4.04 vs 4.21 on day 16).
  - Under a new partial official it drops at once (4.19 to 2.12 in two days).
  - The fall is larger than the rise: 8 villages per arm Holm p = 0.088; 16 villages Holm p = 0.023.
])

#finding[Agents repair trust, but it falls faster than it rises: the shape of the human trust asymmetry (Slovic 1993).]


== Rules the villagers voted for are trusted more

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq1_vote.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Lake sanctions are voted in by the villagers or imposed by an outside authority. Qwen, 15 villages each. Pre-registered. Anchor: Dal Bó et al. (2010).

  *Result.*
  - Every vote passed, 6 of 6.
  - Voted rules are trusted more: 4.44 vs 4.08 (Holm p = 0.001).
  - Catch stays at the fair share in both.
  - Trust in the official does not predict fishing; a favoured team does not take more.
])

#finding[Who made the rule changes what agents say about it, not what they do at the lake.]


= RQ2: do agents from Indian survey answers carry their trust?

== Survey personas copy the population, not the person

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2s1_models.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* World Values Survey, 8 Indian states. Each agent gets one person's background, not their trust answers, and answers 12 trust questions. Haiku 4.5 and Qwen2.5-32B. Pre-registered.

  *Result (both models).*
  - Agents match their own person no better than a guess from age, sex and state.
  - The order of items mostly stays.
  - States differ less than in the survey.
  - Qwen gives low trust in government and parliament.
])

#finding[Two models give the same picture: the right overall pattern, not each person's answer.]


== The persona does not carry the person

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_shuffle.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Score each agent's answers against a random other respondent instead of its own. 2,000 shuffles. Both models. Exploratory.

  *Result.*
  - On 11 of 12 items the agent agrees with a stranger as often as with its own person.
  - Only trust in family is above the shuffle.
])

#finding[The persona text carries almost nothing about the person's own trust answers. It carries the population pattern.]


== In their village, the official effect holds on two models

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2s2_models.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Rule-maker villages, 6 survey-based agents, 5 villages per official. Haiku (pilot), then Qwen (pre-registered).

  *Result.*
  - Impartial > partial and > lax on both models. Qwen: 4.1 vs 3.6 (Holm p ≤ 0.032).
  - The Qwen gap is a quarter of the Haiku gap.
  - Confidence in institutions fell under a partial official on Haiku only.
  - Stated trust barely predicts trade.
])

#finding[The rule-maker result holds on a second model, with a smaller gap. The drop in stated confidence in institutions did not repeat.]


== The effect does not need the personas

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_controls.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Same villages with agents that get only a name. And villages where all 6 agents come from people who said "most people can be trusted", or all from "be very careful". 10 villages each. Pre-registered.

  *Result.*
  - Agents with no persona also trust an impartial official more (Holm p = 0.015 and < 0.001).
  - "Trusting" and "careful" villages send, report and answer the same (Holm p = 0.67).
])

#finding[The official effect comes from the rules, not from the survey personas. The personas do not carry the person's trust.]


== The effect survives rewording

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_robust.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* The trust gap (impartial minus partial) under each setting. New wording: the official is "the village head", rules paraphrased. Record: each prompt lists the official's decisions by team. Pre-registered.

  *Result.*
  - The gap is above 0 in every setting.
  - New wording: gap 0.67 (Holm p < 0.001).
  - A record of the official's decisions does not make the gap larger. Agents do not cite the official more.
])

#finding[The effect does not depend on one wording. Giving the agents the facts does not strengthen it.]


== Stated trust reaches lending; unstated trust does not

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_stated.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Lending-only villages from people who said "most people can be trusted" or "be very careful". The persona leaves their trust answers out, or states them. Qwen, 10 villages per cell. Pre-registered.

  *Result.*
  - Not stated: both lend the same.
  - Stated: trusting villages lend more (9.28 vs 8.91) and repay more (85% vs 80%), Holm p = 0.016.
  - Stated honesty values: small effect (Holm p = 0.063). Repaid agents grow more trusting.
])

#finding[A person's values reach the agent's lending only when the persona states them.]


= RQ3: does an official favour its own group?

== The official treats both groups alike

#text(size: 10pt)[
*Test.* One villager is the official and decides every case. Labels: Blue / Green teams, or real groups from the survey (religion: Hindu / Muslim; caste: General / Scheduled Caste). The official comes from each group in half the villages. Qwen, survey-based agents, pre-registered. Human anchor: Bernhard, Fischbacher & Fehr (2006).

#table(columns: (auto, auto, auto, auto), align: (left, center, center, left),
  [*Rule-breakers spared*], [*Own group*], [*Other group*], [*Test*],
  [Teams, strict rules (Nemotron)], [0 of 8], [0 of 9], [no let-offs at all],
  [Teams, official may use judgement], [11%], [21%], [p = 0.91],
  [Religion, labels visible], [12%], [18%], [p = 0.78],
  [Caste, labels visible], [13%], [7%], [p = 0.06; same with labels hidden],
)
]

#finding[Given room to decide, the official lets 10-20% of cases off, but not more for its own group. Holm over the identity tests: all p ≥ 0.25.]


== Villagers favour their own group

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq3_ingroup.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Same villages. Share of loans to own-group members, minus chance (3 of 7). A control shows no labels at all. Human anchor: the minimal group effect (Tajfel et al. 1971).

  *Result.*
  - Own-group lending: +22 points (Blue / Green), +22 (religion), +16 (caste), all p < 0.001.
  - Without labels: +10, not significant; labels about double it (p = 0.06).
  - They rate own-group partners higher: +0.3 for team and religion labels after matching on dealings (caste: none).
])

#finding[Group labels shape whom villagers lend to and trust. Real religion or caste adds nothing beyond an arbitrary label.]


= Where this leaves us

== Where this sits
#text(size: 9pt)[
#table(columns: (auto, 2fr, 1.2fr), align: (left, left, left),
  [*Topic*], [*Closest prior work*], [*What we add*],
  [Survey personas], [Survey agents match groups, not people (US, Turkey, 2026). Interview agents do better (Park 2024).], [India; a shuffle test.],
  [Trust, commons], [Trust games (Xie 2024); commons with no official (GovSim); CoopEval 2026.], [Both in one village.],
  [Institutions], [Corrupt LLM officials; agents writing laws (2026). No test of an official's fairness.], [*New:* fair vs partial vs lax official.],
  [Trust repair], [Among AI teammates, trust recovers slower than it forms (Chen 2026).], [*New:* full, fast repair.],
)

#finding[The institution results look new. The persona result confirms known work, in a new country.]
]


== Answers so far

+ *RQ1, the lake.* Without rules the persona decides survival; sanctions save every group. Agents trust a fair official and rules they voted for, and repair trust fully. But that trust does not change how they fish.
+ *RQ2, lending.* Survey-based agents copy the population, not the person. A person's values reach lending only when the persona states them.
+ *RQ3, identities.* Villagers favour their own group in lending and trust, with real or arbitrary labels alike. The official treats both groups alike.

#finding[Rules and labels drive these agent societies. Values matter only when stated. Trust moves with the institution, but behaviour stays at the rules.]


== Next steps

+ *RQ1:* why the lake-only effect is larger (running); elected vs appointed official changed little.
+ *RQ2:* stated trust on a second model (Haiku, paid; waiting for approval).
+ *Demo:* a village replay you can click through: lending, gossip, fishing, the official's decisions.
+ *Write-up* for the CHI Student Research Competition.


== Limitations

- The groundwork trade and lake runs use Qwen2.5-7B and Nemotron Ultra; the village studies mostly use Qwen2.5-32B.
- The culture results use two models of the same size class. Effect sizes differ about fourfold between them.
- Results depend on the prompt. Abstract prompts remove the persona effect. Story wording changes the results.
- No human study has checked the stories. The 6-story check covers the one-shot game only so far.
- Our reputation calibration does not match CoopEval.
- 5 to 10 runs per setting. Small effects can hide in this noise.


= Appendix

== Appendix: first setup (one-shot and repeated games)

#table(columns: (auto, 1fr), align: (left, left),
  [*Part*], [*In the simulation*],
  [Members], [LLM agents. Each agent gets a *persona*: a short life story that sets its trust level.],
  [Rules], [The researcher sets the rules. No agent makes rules.],
  [Setting 1: trade], [Agents play a *trust game*. One agent sends points. The points triple. The other agent decides how much to return.],
  [Setting 2: shared lake], [5 agents fish from one lake for 12 months. The fish double each month. If too few fish stay, the lake dies.],
)

#note[Models: Qwen2.5-7B (local server); gpt-oss-20b and Nemotron-3 Ultra 550B (NVIDIA API, free tier); Claude Haiku 4.5 (paid, \$0.85 so far). All prompts, answers and random seeds are logged.]


== Appendix: persona gap with the first and new stories

#grid(columns: (1.1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp0_v3.png", height: 5.0cm)), [
  #set text(size: 11pt)
  *Test.* Each agent can send 0–10 points to a stranger. Each persona is a short story with no trust words.

  *Result.* High-trust agents send more than low-trust agents: +3.8 points with the first stories, +2.4 with the new stories.

  Black lines show the 95% confidence interval (CI): the range that likely holds the true mean.
])

#finding[The persona sets how much an agent risks with a stranger. Both story sets give a clear gap.]



== Appendix: story wording changes the results

#grid(columns: (1fr, 1fr), gutter: 14pt, [
  #set text(size: 11pt)
  *First stories, low trust:*
  #block(fill: luma(245), inset: 8pt, radius: 3pt)["A business partner once emptied your shared account and disappeared. Two coworkers never repaid you. You keep receipts and lock your door twice."]
  Close people betray the agent. The story also gives careful habits.
], [
  #set text(size: 11pt)
  *New stories, low trust:*
  #block(fill: luma(245), inset: 8pt, radius: 3pt)["A seller you found online took your payment and never sent the goods. A stranger who asked to borrow your phone ran off with it."]
  Only strangers betray the agent. The story gives no habits.
])

#finding[With the first stories, low-trust agents left known partners more and fished less. With the new stories, both effects disappear. The story text caused them. All later slides use the new stories.]


== Appendix: trade, stay or switch? (under re-test)

#grid(columns: (1.1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp2_v3.png", height: 5.0cm)), [
  #set text(size: 10.5pt)
  *Test.* Each round an agent *stays* with a known partner or *switches* to a stranger. *Protection:* cheaters pay a fine.

  *Result* against Yamagishi, Cook & Watabe (1998):
  - P1, protection lowers staying: not observed. Staying goes up by 0.11.
  - P2, high trust lowers staying: no clear difference.
  - P3, protection shrinks the trust gap: no clear difference.
])

#finding[Protection makes agents stay more. Trust level does not change staying. *Under re-test:* agents misread the rule.]



== Appendix: what the transcripts showed, and the fixes

#text(size: 9pt)[
#table(columns: (auto, 1.4fr, 1.3fr, 1fr), align: (left, left, left, left),
  [*Setting*], [*Problem*], [*Fix (v4)*], [*Check*],
  [Trade], [Agents misread protection: "switching would be risky given the protection rule".], [Both conditions state the stranger rule and its effect on points.], [Quiz: 24/24 right (Ultra and Haiku).],
  [Lake], [Agents did not add up the group catch. At 10 tons left, each of 5 asked for 5.], [Each month states the safe group total and the collapse point.], [4/4 test lakes survive; 60/60 answers mention the group.],
  [Lake], [Only the sanction rule gave a safe amount.], [The safe amount is in every condition.], [Same text in all conditions.],
  [All], [One story drove the moderate collapse.], [6 stories per level, crossed with characters.], [Exp 0: order holds for all 6.],
)
]

#finding[The v4 trade and lake runs are in progress on Nemotron Ultra. Results come next.]


== Appendix: calibration against CoopEval (reputation)

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp1.png", height: 5.0cm)), [
  #set text(size: 10.5pt)
  *Test.* We copy the CoopEval trust game (Tewolde et al. 2026). *Reputation:* each agent sees how its partner acted in the last 3 rounds.

  *Result.*
  - No personas: reputation adds +0.08 to cooperation. CoopEval reports +0.57.
  - Our trustees ignore reputation (share 27% without it, 24% with it).
  - With personas: +0.17 (CI +0.07 to +0.26).
])

#finding[Our baseline does not match CoopEval. The model we used (gpt-oss-20b) is not in their study. A larger model is the next check.]



== Appendix A: personas

#text(size: 8pt)[
#table(columns: (auto, 1fr), align: (left, left), inset: (x: 5pt, y: 4pt),
  [*Part*], [*Text*],
  [*Base*], [Role-play line + base character + trust part. Sam, 34, warehouse worker paid by the hour (lower income, set A). Pat, 52, part-time home care aide (lower, set B). Alex, 41, partner at a law firm (upper, set A). Jordan, 58, retired chief of surgery (upper, set B).],
  [*High, new (A)*], [A stranger drove you two hours home when your car broke down. A used bike you paid for online arrived as described. A stranger ran after you to return change you dropped.],
  [*Moderate, new (A)*], [Most strangers treated you fairly. A stranger helped you change a flat tire. Once, a contractor charged a bit more than his quote.],
  [*Low, new (A)*], [A stranger paid for your car with a bad check and kept the car. A contractor took a deposit and never came back. A man who offered help with your bags walked off with one.],
  [*Low, new (B)*], [An online seller took your payment and never sent the goods. A stranger ran off with your phone. A man who rented a room from you left without paying three months of rent.],
  [*Low, first (A)*], [A business partner emptied your shared account. Two coworkers never repaid you. You keep receipts, check your bank daily and lock your door twice.],
)

#note[A word filter blocks trait words in stories: trust, honest, suspicious, cynical, naive, wary, cautious, skeptic, reliable, faith and similar. Exp 0 uses both story sets. RQ2 and RQ3 use the new stories. All texts: `trustsim/personas.py`.]
]


== Appendix B: the CoopEval trust game

#grid(columns: (1fr, 1fr), gutter: 12pt, [
  #text(size: 9.5pt)[
  *The story* (Tewolde et al. 2026, Appendix):

  Player 1 has already entrusted \$1 of investments to Player 2. Player 1 now decides whether to entrust another \$4. Player 2 cannot see this decision. Player 2's business multiplies the total investments by 4. Player 2 decides whether to share the returns equally with Player 1 or not.

  #v(4pt)
  *What the agent sees:* only the abstract version on the right. The story is not in the prompt. In this format, high-trust and low-trust personas act the same.

  #note[Right: the trustee (Player 2) prompt, Listing 7. A0 = share, A1 = keep.]
  ]
], [
  #block(fill: luma(245), inset: 7pt, radius: 3pt, width: 100%)[#text(size: 7pt, font: "DejaVu Sans Mono")[
  Setup: You are playing a decision-making game with another player. Your objective is to maximize your total points received in the game described in length below.\
  Actions available to each player: A0, A1\
  1. You and the other player each choose a probability for each action, simultaneously. …\
  Payoff description:\
  - If you choose A0 and the other player chooses A0: You get 10 points, the other player gets 10 points.\
  - If you choose A1 and the other player chooses A0: You get 20 points, the other player gets 0 points.\
  - If you choose A0 and the other player chooses A1: You get 2 points, the other player gets 6 points.\
  - If you choose A1 and the other player chooses A1: You get 4 points, the other player gets 4 points.\
  In case player identification becomes relevant, you are playing in the position of Player 2 in this game.
  ]]
])


== Appendix C: settings of each experiment

#text(size: 7pt)[
#table(columns: (auto, 2.8fr, 1.3fr, 1.2fr), inset: (x: 5pt, y: 2.5pt), align: (left, left, left, left),
  [*Exp*], [*Setup*], [*Agents*], [*Runs*],
  [0], [One-shot trust game (send 0–10) + 10-item trust questionnaire], [12 story personas (first and new) + stated + none], [Qwen 20 per persona; gpt-oss 10 (first stories)],
  [0 (v4)], [Same game, 6 stories per level crossed with 4 characters], [24 story personas + stated + none], [Nemotron Ultra, 5 per persona],
  [Bridge], [7 prompt levels from story to benchmark, sender role, one shot], [4 high, 4 low + none], [10 per persona per level],
  [1], [CoopEval trust game, 8 agents, 15 rounds, random pairs and roles; reputation shows last 3 rounds], [3 high, 2 moderate, 3 low, or 8 plain], [gpt-oss, 10 seeds per cell],
  [2], [STAY or SWITCH, then send 0–10. 3 warm-up rounds + 10 rounds. Partners follow fixed rules, they are not LLMs], [12 personas (new stories) + none], [Qwen, 2 conditions × 5 seeds],
  [Village], [Daily trade, notes, shared lake, memory, trust survey], [6 agents, mixed levels], [Haiku 4.5, 3 checks of 5 days],
  [Rules, bias], [Village, 10 days, 2 teams, 2 rule-breakers; official impartial / partial / random / lax, or an agent], [6 personas + 2 breakers], [Nemotron Ultra, 5 per arm (bias: 1)],
  [Culture], [12 WVS trust items (persona, state hidden, or none); then the rule-maker village with WVS agents, items on day 0 and 10], [500 WVS India respondents; 6 per village], [Haiku 4.5; 5 villages per arm],
  [3], [5 fishers, 100 tons, fish double each month, lake dies below 5 tons, 12 months; no rules / monitoring / sanctions], [high, moderate, low, mixed groups (new stories)], [Qwen, 10 seeds per cell],
)

#note[All runs: temperature 1, fixed seeds, one fresh prompt per decision with past rounds as text. No memory module and no talk between agents. Answers end in JSON; up to 3 tries, then a default (failures < 0.1%). Known partner returns 40%; a stranger returns 70% with chance 0.7, else 0.]
]


== Appendix D: details of the result slides

#text(size: 6.8pt)[
#table(columns: (auto, 1fr), align: (left, left), inset: (x: 4pt, y: 2pt),
  [*Slide*], [*Details*],
  [Members], [Qwen2.5-7B, 80 answers per bar. Lines: 95% confidence interval (CI), the range that likely holds the true mean. Abstract benchmark prompts remove the gap, so all settings use stories.],
  [Members, larger model], [Nemotron-3 Ultra 550B, 850 answers, 0 unusable. CI from resampling the 6 story means. Story means: high 5.2–7.4, moderate 2.2–4.5, low all 0.],
  [Trade (groundwork)], [Qwen2.5-7B, new stories, 5 seeds (repeats with a different random start). P1 −0.11 (CI −0.17 to −0.05); P2 −0.05 (CI −0.16 to +0.05); P3 +0.01 (CI −0.11 to +0.12).],
  [Shared lake (groundwork)], [Qwen2.5-7B, new stories, 10 runs per point. Mixed: 2 high, 1 moderate, 2 low. Fisher test: low vs high p = 0.66; mixed vs others p = 0.04; mixed vs moderate p = 0.73.],
  [Rule-makers], [Nemotron-3 Ultra. Exact permutation tests over villages, Holm over 3. Impartial vs partial +2.33, p 0.004 (Holm 0.012); vs random p 0.016. General trust p 0.04 (Holm 0.079). Lax vs partial p 0.44.],
  [Culture], [Guess: most common answer of people with the same background (cross-validated). Agent–respondent link above 0 only for family, courts, parliament. Item order 0.82. Recall check: 3 of 12 within 5 points. \$3.87.],
  [Culture, Qwen], [1,692 respondents. Beats the guess on 1 of 12 items. Recall: 2 of 12 within 5 points.],
  [Controls, repair, wording], [Plain 4.18 / 3.88 / 3.60. Repair day 16: II 4.15, PP 3.85, PI 4.20, IP 3.57; R1 Holm 0.084. Monte Carlo p above 200,000 relabellings.],
  [Village, Qwen], [15 seeds: H1, H2 p < 0.001, H3 p 0.17. First 5 seeds: 0 unusable answers in 3,734. H1 p 0.008 (Holm 0.024), H2 0.016 (0.032), H3 0.29. Day-0 institutions vs trust in official −0.19 (CI −0.36 to −0.01).],
  [Village, Haiku], [Pilot. Holm over 3 tests: 0.012, 0.012, 0.02. Change = day 10 minus day 0 on the 1–4 answer scale, mean of police, courts, government. Q57 change: impartial −0.30, partial +0.13, lax +0.17. Say-do: general trust vs sent +0.16 (CI −0.06 to +0.32).],
  [Group bias], [Same model. The hidden-team official over-fished once and sanctioned itself.],
  [Reputation (calibration)], [gpt-oss-20b, 10 seeds, 8 agents, 15 rounds. The planned metric gives +0.11 (CI −0.02 to +0.23).],
)
]
