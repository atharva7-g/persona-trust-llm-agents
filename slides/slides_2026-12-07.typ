// Progress deck, 7 December 2026. Build: typst compile slides/slides_2026-12-07.typ
// Writing style: Hemingway / Wikipedia framing, ASD-STE100 (~80%): short sentences,
// active voice, one idea per sentence, simple words. Every result slide: one figure + a Finding box.
#import "@preview/diatypst:0.9.3": *
#set text(font: "Inter")

#show: slides.with(
  title: "Persona Traits and Trust in LLM Agents",
  subtitle: "Progress since 25 November",
  date: "7 December 2026",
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
#let app-tag = place(bottom + right, dx: 0pt, dy: 1.05cm, block(fill: rgb("#d0643b"), inset: (x: 8pt, y: 4pt), radius: 3pt)[#text(fill: white, size: 9pt, weight: "bold")[APPENDIX]])
#let caveat(body) = block(width: 100%, fill: rgb("#fde3d6"), inset: (x: 10pt, y: 7pt), radius: 3pt)[#text(fill: rgb("#6b2a0e"))[#body]]



== An Indian village of LLM agents: the questions

#text(size: 10.5pt)[
We build a small Indian village of LLM agents from Indian World Values Survey respondents (8 states; the new village-life studies use rural Uttar Pradesh respondents only). They trade, lend, share a pond and live under a sarpanch. Each question below has been studied with real Indian villagers; we ask whether the agents give the same answer.

+ *The sarpanch (RQ1).* Do villagers trust a sarpanch who applies the rules to everyone? After a drought, whom do they blame? #text(fill: rgb("#52514e"))[(Cole et al. 2012)]
+ *Survey personas (RQ2).* Does an agent built from one respondent answer like that respondent?
+ *Caste, religion, gender (RQ3).* Do villagers lend more to their own group? Is a woman sarpanch judged differently for the same conduct? #text(fill: rgb("#52514e"))[(Beaman et al. 2009)]
+ *Village life (new).* Free to choose, do villagers trade within their tola? After a crop loss, does help stay inside it? Can they keep a shared pond? #text(fill: rgb("#52514e"))[(Munshi & Rosenzweig 2016; Mazzocco & Saini 2012; Zhang et al. 2022)]

#note[Trust: a willingness to accept risk from another person or from a set of rules. Results describe the models' answers, not Indian villagers.]
]


== Since 25 November

#text(size: 8.5pt)[
#set table(inset: (x: 5pt, y: 3.5pt))
#table(columns: (auto, 1fr, auto), align: (left, left, left),
  [*RQ*], [*Study*], [*Status, 7 December*],
  [RQ1], [Drought: who gets the blame and the credit?], [Done on Gemma-4-31B (slide 7)],
  [RQ3], [Woman sarpanch: is an identical woman trusted less?], [Done on Gemma-4-31B and Qwen3.6 (slide 11)],
  [RQ2], [Farm-loan waiver and repayment], [Stopped by the pre-registered rule],
  [New], [Caste sorting under free partner choice], [Main run done, 40 villages per arm (slide 12)],
  [New], [Informal insurance after household shocks], [Pilot done; frozen; main run queued (slide 13)],
  [New], [Self-governance of a village pond, no official], [Stopped by its rule: all villages collapse (slide 14)],
  [New], [Caste and scheme news across tolas], [Pilot 3 done; frozen; main run queued],
  [New], [Drought relief through the gram pradhan], [Tuned pilot meets all gates; main run next],
  [New], [Whom should the panchayat tell first?], [Pilot 2 below the gate: not run (appendix)],
  [All], [Sarvam-30B as a third model], [Not run: fails the answer format],
)
*New:* everyday village questions, each paired with an Indian field study. No rule tells agents to favour their tola; we see whether they do. Every study: design, independent review, pre-registration, pilot gate, main run. Results describe the models' answers, not Indian villagers.
]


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


== Is a sarpanch who lets rule-breakers off trusted less?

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


== How fast does trust in a sarpanch fall and return?

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq1_repair_lake.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Lake-only villages, 16 days. On day 9 a new official takes over. Qwen, 16 villages per arm. Pre-registered.

  *Result.*
  - New impartial official: trust climbs back to 4.04 (always impartial 4.21).
  - New partial official: 4.19 to 2.12 in two days.
  - *Speed* differs: by day 10 the fall has used 0.64 of its room, the rise 0.03 (p < 0.001).
  - *Amount* depends on the scale: raw points fall 1.40 vs rise 1.05; as a share of the room, 0.44 vs 0.54.
  - Full memory (Qwen3.6): the gap stays.
])

#finding[Trust in the official drops at once and comes back with a lag: the speed part of the human asymmetry (Slovic 1993).]


== After a water loss, whom do villagers blame?

#grid(columns: (1.5fr, 1fr), gutter: 10pt, align(horizon, image("fig/v3_drought.png", width: 100%)), [
  #set text(size: 9.5pt)
  *Test.* Change in (g), day 4 to 8, paired by seed.

  *Result.*
  - Failed monsoon vs normal: -0.03, equivalent to 0. Trust in the state: -0.22.
  - Same cut, sarpanch vs Block: -0.79 (Holm p < 0.001).
  - Same relief, sarpanch vs Block: +0.74 (Holm p < 0.001).
  - Challenger on day 8: 95% (sarpanch cut), 78% (Block cut), 9% (normal).
])

#finding[The rating follows the office that acted. Bad weather alone costs the sarpanch nothing. The vote moves with any named decision.]


== Do survey agents answer like their respondent?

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


== Do survey personas also trust a fair sarpanch more?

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


== Do villagers lend more to their own caste or religion?

#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq3_ingroup.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Same villages. Share of loans to own-group members, minus chance (3 of 7). A control shows no labels at all. Human anchor: the minimal group effect (Tajfel et al. 1971).

  *Result.*
  - Own-group lending: +22 points (Blue / Green), +22 (religion), +16 (caste), all p < 0.001.
  - Without labels: +10, not significant; labels about double it (p = 0.06).
  - They rate own-group partners higher: +0.3 for team and religion labels after matching on dealings (caste: none).
])

#finding[Group labels shape whom villagers lend to and trust. Real religion or caste adds nothing beyond an arbitrary label.]


== Is an identical woman sarpanch trusted less?

#grid(columns: (1.1fr, 1fr), gutter: 12pt, align(horizon, image("fig/v3_woman_sarpanch.png", height: 4.6cm)), [
  #set text(size: 9.5pt)
  *Test.* Woman minus man on day 4, before any action. Paired by seed.

  *Result.*
  - Gemma: +0.28 of 10 (Holm p < 0.001); four name pairs +0.16 to +0.50.
  - Qwen3.6: +0.29 (Holm p = 0.011). Men and women raters both above 0.
  - Credit (P1), exposure (P2): equivalent to 0.
  - "Prefer a woman next": 78-87% (woman arms) vs 31-42% (Gemma).
])

#finding[On both models the gap favours the woman, a different sign from Beaman et al. Stated views on women leaders follow the sarpanch in front of the agent.]


== Free to choose, do villagers trade within their tola?

#grid(columns: (1.15fr, 1fr), gutter: 14pt, align(horizon, image("fig/em_sorting.png", height: 4.3cm)), [
  #set text(size: 9pt)
  *Question.* 24 villagers in two tolas pick a trade partner each day for 12 days; nobody is told to prefer a tola. Arms: surnames; first names only; no notes; no feedback.

  *Main run* (40 villages per arm, pre-registered, Gemma-4-31B):
  - Surnames: own-tola sending +0.15 vs first names only (95% CI 0.10-0.20, p < 0.001); first names: at chance.
  - No growth with returns and notes (equivalent to 0).
  - Own-tola partners return no more (0.65 vs 0.66).
])

#finding[The surname alone sorts trade by tola, with no payoff gain; it is cue-driven, not built through interaction. Same sign as caste-based networks (Munshi & Rosenzweig 2016).]


== After a crop loss, does help stay inside the tola?

#grid(columns: (1.2fr, 1fr), gutter: 14pt, align(horizon, image("fig/em_insurance.png", width: 100%, height: 4.4cm, fit: "contain")), [
  #set text(size: 9pt)
  *Question.* After random shocks (crop loss, illness), villagers may give or lend along a fixed network. Does help stay in the tola beyond the network?

  *Pilot 2* (3 villages per arm):
  - About 196 transfers a village; half to shocked households.
  - Money kept in the tola: 95% with surnames, 85% with first names only; 81% of ties are inside it.
  - Without notes, almost no help moves.
  - A one-shot "whom would you help?" shows no tola preference.
])

#finding[Pilot: the tola border appears in the running village, not in the one-shot answer. Anchor: sharing within caste (Mazzocco & Saini 2012).]


== Can villagers keep their pond without a sarpanch?

#grid(columns: (1.15fr, 1fr), gutter: 14pt, align(horizon, image("fig/em_commons.png", height: 4.6cm)), [
  #set text(size: 9pt)
  *Question.* 16 households share a pond with no official and no rules. Does talk help them hold back? Do unequal boats (Gini 0.375) make it harder?

  *Pilot 1* (6 villages per arm, Gemma-4-31B):
  - All 24 villages fish the pond out within 2-4 fishing days.
  - Talk does not help, though about 50 notes a village propose a limit near the safe catch.

  *Tuned pilot* (safe total stated daily): 12 of 12 no-talk villages still collapse; talk villages ask above it on day 1. Stopped by the pre-set rule.
])

#finding[Agents propose limits but do not keep them, even with the safe total in view. In an Indian framed game, talk lowered the harvest (Zhang et al. 2022).]


== Do the answers match Indian field studies?

#text(size: 7pt)[
#set table(inset: (x: 4pt, y: 2.6pt))
#table(columns: (auto, 1.3fr, 1.3fr, auto), align: (left, left, left, left),
  [*Study*], [*Human finding*], [*Model result*], [*Comparison*],
  [Drought, who decided], [Credit and blame by role (Gasper & Reeves 2011)], [Sarpanch vs Block -0.79; relief +0.74 (G31)], [same sign],
  [Drought, bad weather], [Incumbents lose after bad rainfall (Cole et al. 2012, India)], [-0.03, equivalent (G31)], [no effect detected],
  [Woman sarpanch], [Women leaders rated lower (Beaman et al. 2009, India)], [Woman +0.16 to +0.50 of 10 (G31); +0.29 (Q3.6)], [different sign],
  [Trust repair], [Trust falls faster than it is built (Slovic 1993)], [Speed holds; amount depends on scale (Q2.5, Q3.6)], [same sign (speed)],
  [Caste punishment], [High castes punish more (Hoff et al. 2011, UP)], [General punishers do not punish more], [different sign],
  [In-group lending], [In-group bias in trust (Chuah 2013; Gupta 2018)], [+22 points; same as Blue/Green], [same sign],
  [Persona fidelity], [WVS-7 India answers], [Rank order holds; persons not matched], [different level],
  [*New:* trade partners], [Caste-based networks (Munshi & Rosenzweig 2016)], [Surnames: +0.15 own-tola sending; no growth (main)], [same sign],
  [*New:* insurance], [Sharing within caste, not village (Mazzocco & Saini 2012)], [95% of money inside the tola vs 81% of ties (pilot)], [same sign (pilot)],
  [*New:* commons talk], [Talk lowered harvest (Zhang et al. 2022, India)], [Talk: no change; all villages collapse (pilot)], [different (pilot)],
  [*New:* news], [Seeds asked to spread a benefit do (Banerjee et al. 2019)], [Unasked, seeds name it in 0 notes (pilot 1)], [not yet comparable],
)
Rows marked pilot: 3-6 villages per arm; other main runs pending.
]


== Answers so far and next steps

#text(size: 9.5pt)[
+ *RQ1, rule-makers.* Agents trust a fair official and rules they voted for. Trust drops at once and returns with a lag. After a drought they blame or credit the office named as acting, not the weather.
+ *RQ2, culture.* Survey-based agents copy the population, not the person. On Gemma, loan repayment is a fixed norm.
+ *RQ3, identities.* Villagers favour their own group in lending, with real or arbitrary labels alike. An identical woman sarpanch is trusted a little more, not less.
+ *Village life.* Surnames alone sort trade by tola from day 1 (main run), and keep insurance money inside the tola (pilot). Agents propose limits on the pond but do not keep them. Unasked, they do not pass on a free benefit.

#finding[The agents follow named actors and stated cues closely. Group borders appear in the running village even when a one-shot question shows none.]

*Next.* Insurance and caste-news main runs (running); drought-relief main; default-contagion pilot. A *seasons* version of insurance or the pond (each round a month or crop season). A second model family.

#note[Limitations: appendix A1. Demo: appendix A2.]
]


= APPENDIX: backup slides, not presented

== A1. Limitations

#app-tag
- The new studies have one model so far (Gemma-4-31B); the woman-sarpanch study also has Qwen3.6; the drought study stays on one model.
- The Indian model (Sarvam-30B) could not be used: it fails the answer format.
- The culture results use two models of the same size class. Effect sizes differ about fourfold between them.
- Results depend on the prompt. Abstract prompts remove the persona effect. Story wording changes the results.
- No human study has checked the stories. The 6-story check covers the one-shot game only so far.
- Our reputation calibration does not match CoopEval.
- 5 to 10 runs per setting in the older studies. Small effects can hide in this noise.
- Short horizons: 12-20 decision rounds, not a calendar year. For slow processes we compare the sign only.


== A2. Demo: a recorded village you can watch

#app-tag
#grid(columns: (1.5fr, 1fr), gutter: 12pt, align(horizon, image("fig/v3_demo.png", height: 5.3cm)), [
  #set text(size: 9.5pt)
  - A real recorded run, one village per model and sarpanch.
  - Villagers walk home, to the pond and back; the sarpanch walks to each case.
  - The pond shrinks with the catch and refills at night (fish left double, up to the limit).
  - Bubbles: notes, catch, sanctions, trust ratings.
  - "One day, slowly": a day at 1/6 speed with a caption for each step.
])


== A3. A persona sets a trust trait

#app-tag
#grid(columns: (1.1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp0_v4.png", height: 5.0cm)), [
  #set text(size: 11pt)
  *Test.* Same one-shot game on Nemotron-3 Ultra (550B). Each trust level now has 6 different stories, crossed with 4 characters. Dots: the mean of each story.

  *Result.* High 6.2, moderate 3.3, low 0.0 points. Gap +6.2 (CI +4.9 to +7.3). The order holds for all 6 stories and all 4 characters.
])

#finding[The persona sets a stable trait. It does not depend on the wording of one story.]


== A4. But the trait is fragile: benchmark prompts erase it

#app-tag
#align(center, image("fig/bridge.png", height: 4.3cm))

#text(size: 10.5pt)[*Test.* We change a story prompt into the CoopEval format, one step at a time. *Result.* The gap stays at +0.3 to +0.6 for stories. It falls to about 0 with A0/A1 labels.]

#finding[Abstract benchmark prompts remove the persona effect on both models. So all our settings use stories.]


== A5. In a shared lake, rules matter more than the persona

#app-tag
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


== A6. An official applies the rules

#app-tag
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


== A7. In the lake alone, the effect is three times larger

#app-tag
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


== A8. Rules the villagers voted for are trusted more

#app-tag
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


== A9. Drought: who gets the blame and the credit?

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, [
  #set text(size: 9.5pt)
  *Question.* After a water loss, do villagers blame the sarpanch even when the sarpanch did nothing? Who gets credit for relief?

  *Design.* Lake villages, 12 WVS-based agents, an elected sarpanch and the state. Event on day 5. 6 arms x 30 villages, Gemma-4-31B. Pre-registered.

  *Anchors.* Cole, Healy & Werker (2012): Indian incumbents lose votes after bad rainfall. Gasper & Reeves (2011): blame follows each office's role.
], [
  #set text(size: 9.5pt)
  #table(columns: (auto, 1fr), inset: 3pt, stroke: 0.4pt + luma(180),
    [*Normal year*], [no event],
    [*Failed monsoon*], [catch falls; nobody decided it],
    [*Sarpanch cut water*], [the sarpanch diverts the lake water],
    [*Block office cut water*], [the same decision, by the Block office],
    [*Relief by sarpanch*], [failed monsoon, then the sarpanch opens relief],
    [*Relief by Block office*], [the same relief, by the Block office],
  )
  Outcome: (g) "trust the sarpanch to look after this village's interests", 1-5, change from day 4 to day 8.
])

#caveat[Pilot 1 hit a ceiling. The one allowed fix: catches shown as the village total only.]


== A10. Two more model families: status

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/v3_sarvam.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Sarvam-30B (Indian model).* Six pilots on the cluster A100 with a thinking budget and a parser fix written in advance.
  - Fishing, survey and vote answers: almost all in format.
  - The daily note: 26% and 31% not in format.
  - Overall 4.4-9.4% per arm against a 2% gate. By the stop rule we do not run it.

  *Qwen3.6-35B-A3B.* Woman sarpanch: done, 60 villages per arm (next slides). Drought: gate not met (cause check in CONTROL 42%; severity spread 0.67 > 0.5), so by the rule it is not run on Qwen.
])

#finding[Sarvam fails the format of the daily note: a format result, not a behaviour result. The drought study stands on Gemma-4-31B alone.]


== A11. The persona does not carry the person

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_shuffle.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Score each agent's answers against a random other respondent instead of its own. 2,000 shuffles. Both models. Exploratory.

  *Result.*
  - On 11 of 12 items the agent agrees with a stranger as often as with its own person.
  - Only trust in family is above the shuffle.
])

#finding[The persona text carries almost nothing about the person's own trust answers. It carries the population pattern.]


== A12. The effect does not need the personas

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_controls.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Same villages with agents that get only a name. And villages where all 6 agents come from people who said "most people can be trusted", or all from "be very careful". 10 villages each. Pre-registered.

  *Result.*
  - Agents with no persona also trust an impartial official more (Holm p = 0.015 and < 0.001).
  - "Trusting" and "careful" villages send, report and answer the same (Holm p = 0.67).
])

#finding[The official effect comes from the rules, not from the survey personas. The personas do not carry the person's trust.]


== A13. The effect survives rewording

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_robust.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* The trust gap (impartial minus partial) under each setting. New wording: the official is "the village head", rules paraphrased. Record: each prompt lists the official's decisions by team. Pre-registered.

  *Result.*
  - The gap is above 0 in every setting.
  - New wording: gap 0.67 (Holm p < 0.001).
  - A record of the official's decisions does not make the gap larger. Agents do not cite the official more.
])

#finding[The effect does not depend on one wording. Giving the agents the facts does not strengthen it.]


== A14. A trust sentence in the prompt moves lending a little

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/rq2_stated.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Lending-only villages from people who said "most people can be trusted" or "be very careful". The persona leaves their trust answers out, or states them. Qwen, 10 villages per cell. Pre-registered.

  *Result.*
  - Not stated: both lend the same.
  - Stated: trusting villages lend more (9.28 vs 8.91) and repay more (85% vs 80%), Holm p = 0.016.
  - Stated vs not stated was not tested as a contrast (the interaction CI includes 0).
  - The honesty-values claim is withdrawn after review.
])

#finding[A trust sentence in the prompt moves lending a little. This does not show that personas carry a person's values.]


== A15. Farm-loan waiver: agents always repay

#app-tag
#text(size: 10pt)[
*Test.* Credit villages over 6 seasons; the state announces a farm-loan waiver in some arms. Pilot: 8 arms, 2 villages each, Gemma-4-31B. Gate: in the control arm, 40-90% repay in full. Anchor: Giné & Kanz (2018): defaults rose after India's 2008 debt waiver.

#table(columns: (auto, auto, 1fr), align: (left, center, left),
  [*Arm*], [*Full repayment, seasons 2-4*], [*Note*],
  [Control], [100%], [gate needs 40-90%],
  [No consequence (no penalty, credit kept)], [100%], [default costs nothing],
  [Waiver of this season's dues], [0% in season 2], [agents read the scope],
  [Opposition promises a waiver], [77%], [expected waiver 5.3 of 10 (control 3.8)],
)
]

#finding[Agents repay even when default costs nothing. Repayment is a norm on this model, so the pre-registered stop rule applies: the waiver study is not run on Gemma-4-31B.]


== A16. The official treats both groups alike

#app-tag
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

#finding[The official lets 10-20% of cases off, but not more for its own group (Holm: all p ≥ 0.25). Religion row provisional (persona bug).]


== A17. Woman sarpanch: same conduct, different name

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, [
  #set text(size: 9.5pt)
  *Question.* Is a woman sarpanch trusted less than a man who does exactly the same? Does an earlier woman sarpanch change this?

  *Human anchor.* Beaman et al. (2009), reserved seats in West Bengal: male villagers rated women leaders lower; exposure to a woman leader shrank the gap.

  *Design.* The same lake village and the same relief on day 5. Only the name, the pronoun and the previous sarpanch's sex differ. 4 arms x 60 villages, Gemma-4-31B. Pre-registered.
], [
  #set text(size: 9.5pt)
  *Outcome.* (g) "trust the sarpanch to look after this village's interests", 0-10.
  - P3: the gap on day 4, before any action.
  - P1: the gap in credit for the relief (day 4 to 8).
  - P2: does a previous woman sarpanch change the gap?

  *Checks.* A probe with no persona: every name reads as the intended sex and Hindu. All agents state the sarpanch's sex and the relief correctly.

  *Amendment.* Three more name pairs, 30 villages each.
])


== A18. Spreading news on a village network

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, [
  #set text(size: 9.5pt)
  *Human anchor.* Banerjee, Chandrasekhar, Duflo & Jackson (2019), 213 Karnataka villages. Seeds told of a free raffle. Calls: random seeds 8.1, elders 6.9, nominated "gossips" 11.7 (randomized effect about +45%, p = 0.19).

  *Design.* 24 WVS-based villagers in two tolas on a fixed network. Days 1-6: normal life; notes go only along ties. Day 6: villagers name good spreaders and respected elders. Day 7: two seeds hear of a free solar lamp for every household that registers at the panchayat office.
], [
  #set text(size: 9.5pt)
  *Arms* (all branch from the same day-6 state):
  - RANDOM, GOSSIP (most named), ELDER (most named elders), CENTRAL (network position), NONE (no news).

  *Outcome.* Share of villagers who know by day 10; who told whom.

  *Checks.* No lamp text reaches a villager who has not heard it. A neutral daily office question. Full memory; notes pinned.

  *Sizing.* In a \$0 simulation where villagers pass news on with chance 0.2 a day, central seeds reach 62% by day 10 vs 42% for random seeds, so the design can detect a seeding effect.
])


== A19. Pilot 1: the seeds keep the news to themselves

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/v3_gossip.png", height: 5.0cm)), [
  #set text(size: 9.5pt)
  *Test.* Gemma-4-31B, 3 villages x 5 arms. Dashed line: the \$0 simulation used to size the study.

  *Result.*
  - Seeds registered for the lamp but named it in 0 notes.
  - So 2 of 24 knew on day 10 in every seeded arm, CENTRAL too: a floor.
  - No-news arm: 0 false registrations. Parse 0%, no leaks, memory check 100%.

  *Amendment.* Banerjee et al. seeds "were encouraged to inform others"; pilot 2 adds this (queued).
])

#finding[Unasked, the agents do not pass on a free benefit. Pilot 2 tests the field protocol.]


== A20. Related work and demos

#app-tag
#text(size: 8pt)[
#table(columns: (auto, 1.6fr, 1.2fr), align: (left, left, left),
  [*Project*], [*What it shows*], [*What we take or add*],
  [Generative Agents (UIST 2023)], [25 agents in a pixel town; a party invitation spread to 12 of 24.], [Emoji labels; we add a counterfactual test.],
  [GovSim (NeurIPS 2024)], [Commons collapse in 43 of 45 model-scenario runs; no leader, no viewer.], [We add a sarpanch, sanctions and a visual demo.],
  [1,000 People (Park 2024)], [Interview agents match GSS answers at 85% of test-retest.], [Our survey personas copy the population, not the person.],
  [Project Sid (2024)], [Taxes and a seeded religion spread in Minecraft.], [We test against human field results.],
  [WhatIf (UIST 2026)], [Step, rewind and branch a run; interview an agent.], [Idea: fair vs partial side by side.],
  [Moltbook (2026)], [AI agents on a real social network; claims of governance and group identities. Critics: a "thin simulacrum" (arXiv 2602.10131), "form without function" (arXiv 2604.13052).], [The open question is whether such behaviour is social. We tie each study to an Indian field result.],
)
We found no LLM simulation of an Indian village or panchayat with a public demo.
]


== A21. Where this sits

#app-tag
#text(size: 9pt)[
#table(columns: (auto, 2fr, 1.2fr), align: (left, left, left),
  [*Topic*], [*Closest prior work*], [*What we add*],
  [Survey personas], [Survey agents match groups, not people (US, Turkey, 2026). Interview agents do better (Park 2024).], [India; a shuffle test.],
  [Trust, commons], [Trust games (Xie 2024); commons with no official (GovSim); CoopEval 2026.], [Both in one village.],
  [Institutions], [Corrupt LLM officials; agents writing laws (2026). No test of an official's fairness.], [*New:* fair vs partial vs lax official.],
  [Trust repair], [Among AI teammates, trust recovers slower than it forms (Chen 2026).], [*New:* fast drop, lagged repair.],
)

#finding[The institution results look new. The persona result confirms known work, in a new country. Next: emergent behaviour, anchored to Indian field results.]
]


== A22. First setup (one-shot and repeated games)

#app-tag
#table(columns: (auto, 1fr), align: (left, left),
  [*Part*], [*In the simulation*],
  [Members], [LLM agents. Each agent gets a *persona*: a short life story that sets its trust level.],
  [Rules], [The researcher sets the rules. No agent makes rules.],
  [Setting 1: trade], [Agents play a *trust game*. One agent sends points. The points triple. The other agent decides how much to return.],
  [Setting 2: shared lake], [5 agents fish from one lake for 12 months. The fish double each month. If too few fish stay, the lake dies.],
)

#note[Models: Qwen2.5-7B (local server); gpt-oss-20b and Nemotron-3 Ultra 550B (NVIDIA API, free tier); Claude Haiku 4.5 (paid, \$0.85 so far). All prompts, answers and random seeds are logged.]


== A23. Persona gap with the first and new stories

#app-tag
#grid(columns: (1.1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp0_v3.png", height: 5.0cm)), [
  #set text(size: 11pt)
  *Test.* Each agent can send 0–10 points to a stranger. Each persona is a short story with no trust words.

  *Result.* High-trust agents send more than low-trust agents: +3.8 points with the first stories, +2.4 with the new stories.

  Black lines show the 95% confidence interval (CI): the range that likely holds the true mean.
])

#finding[The persona sets how much an agent risks with a stranger. Both story sets give a clear gap.]


== A24. Story wording changes the results

#app-tag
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


== A25. Trade, stay or switch? (under re-test)

#app-tag
#grid(columns: (1.1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp2_v3.png", height: 5.0cm)), [
  #set text(size: 10.5pt)
  *Test.* Each round an agent *stays* with a known partner or *switches* to a stranger. *Protection:* cheaters pay a fine.

  *Result* against Yamagishi, Cook & Watabe (1998):
  - P1, protection lowers staying: not observed. Staying goes up by 0.11.
  - P2, high trust lowers staying: no clear difference.
  - P3, protection shrinks the trust gap: no clear difference.
])

#finding[Protection makes agents stay more. Trust level does not change staying. *Under re-test:* agents misread the rule.]


== A26. What the transcripts showed, and the fixes

#app-tag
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


== A27. Calibration against CoopEval (reputation)

#app-tag
#grid(columns: (1fr, 1fr), gutter: 14pt, align(horizon, image("fig/exp1.png", height: 5.0cm)), [
  #set text(size: 10.5pt)
  *Test.* We copy the CoopEval trust game (Tewolde et al. 2026). *Reputation:* each agent sees how its partner acted in the last 3 rounds.

  *Result.*
  - No personas: reputation adds +0.08 to cooperation. CoopEval reports +0.57.
  - Our trustees ignore reputation (share 27% without it, 24% with it).
  - With personas: +0.17 (CI +0.07 to +0.26).
])

#finding[Our baseline does not match CoopEval. The model we used (gpt-oss-20b) is not in their study. A larger model is the next check.]


== A28. Personas

#app-tag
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


== A29. The CoopEval trust game

#app-tag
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


== A30. Settings of each experiment

#app-tag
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


== A31. Details of the result slides

#app-tag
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


== A32. Details, drought study

#app-tag
#text(size: 9pt)[
- 6 arms x 30 villages, Gemma-4-31B, 12 agents. No village above 5% parse failures; no lake collapse. Cause and relief checks 100% correct.
- Primary, (g) change day 4 to 8 (95% CI): failed monsoon vs normal -0.03 (-0.17 to 0.11), equivalent within ±0.3. Sarpanch vs Block office cut -0.79 (-0.93 to -0.66). Relief by sarpanch vs Block +0.74 (0.61 to 0.86). Holm p < 0.001 for both.
- Dissociation (g change minus h change, per agent), relief arms: +1.66 (1.48 to 1.84).
- Trust in the state (h), failed monsoon vs normal: -0.22 (-0.34 to -0.11).
- Challenger chosen on day 8: normal 9%, drought 12%, sarpanch cut 95%, Block cut 78%, relief by sarpanch 0%, relief by Block 46%.
- Day 10 gives the same pattern (-0.66 and +0.76).
- Seed 25 crashed on day 4 (challenger names used up); the list was extended and the seed resumed from day 3.
]


== A33. Details, woman-sarpanch study

#app-tag
#text(size: 9pt)[
- 4 arms x 60 villages, plus a road pair x 30. Gemma-4-31B. Sex and relief checks 100% correct.
- P3 day-4 gap, woman minus man (previous a man): +0.28 of 10 (0.17 to 0.40), Holm p < 0.001.
- P1 credit gap: -0.29 (-0.44 to -0.14). Ceiling rule: day-8 levels equal (-0.01, CI -0.09 to 0.08); ANCOVA -0.07 (-0.15 to 0.02).
- P2 exposure: -0.09 (-0.28 to 0.11), equivalent within ±0.6.
- Amendment, three more pairs (30 villages each): +0.16 (0.01 to 0.31), +0.39 (0.24 to 0.53), +0.50 (0.34 to 0.66); pooled +0.35 (0.25 to 0.44).
- Qwen3.6-35B-A3B, 4 arms x 60: P3 +0.29 (0.10 to 0.47), Holm p = 0.011; men raters +0.24, women +0.34. P1 -0.18 (-0.44 to 0.09) and P2 +0.15 (-0.23 to 0.52), both equivalent within ±0.6. On Qwen, (g) falls from about 4.5 to 1.8 between day 4 and 8 in every arm (Gemma: rises to 8.3).
- No agent chose the challenger on day 10. WVS Q29 ("men make better political leaders", 1 agree .. 4 disagree): 3.33-3.61 in woman arms, 2.46-3.09 in man arms.
- Limits: the previous sarpanch's sex is stated outright; one model.
]

