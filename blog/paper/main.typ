// Typst version of the blog doc "AI agents simulating an Indian village" (Claude Doc e11598d6, rev 619).
// Template: arkheion (arXiv-style preprint). Build: typst compile blog/paper/main.typ blog/paper/main.pdf
#import "@preview/arkheion:0.1.1": arkheion

#show: arkheion.with(
  title: "AI agents simulating an Indian village",
  authors: ((name: "Atharva", email: "", affiliation: "BITS Pilani"),),
  abstract: [Recent advances in LLMs have enabled them to be integrated into complex agents. One such emerging
    application is applying agents to study societies. Artificial societies built from LLM agents are becoming a
    practical research tool in economics, political science, sociology, and computer science.],
  keywords: ("LLM agents", "agent societies", "India", "trust", "caste", "World Values Survey"),
  date: "December 2026",
)

#set text(size: 10.5pt)
#set smartquote(enabled: true)
#show link: set text(fill: rgb("#2a5db0"))
#show raw.where(block: true): it => block(width: 100%, fill: rgb("#f5f4f0"), inset: 8pt, radius: 3pt,
  text(size: 7.6pt, it))
#show figure.caption: set text(size: 9pt)
#set table(stroke: (x, y) => if y == 0 { (top: 0.8pt, bottom: 0.5pt) } else { none }, inset: (x: 6pt, y: 4pt))
#show table: it => block(stroke: (bottom: 0.8pt), it)
#show table.cell.where(y: 0): set text(weight: "bold")

#let fn-ap = footnote[Andhra Pradesh Capital Region Land Pooling Scheme (Formulation and Implementation) Rules, 2025, G.O.Ms.No.118, Municipal Administration and Urban Development Department, Government of Andhra Pradesh, 1 July 2025. Under these rules, a landowner who gives land to the capital region authority receives a yearly annuity (Rs 30,000 per acre of dry land, rising by Rs 3,000 a year), a returnable plot in the developed capital (1,000 square yards residential plus 250 square yards commercial per acre of dry land), and a farm loan waiver of up to Rs 1.5 lakh; landless families receive a pension of Rs 5,000 a month. My land-pooling scenarios use these terms, together with the first phase's history: annuities and plot delivery stalled from 2019 to 2024 and resumed after June 2024.]

#align(center, text(size: 9pt, style: "italic")[Disclaimer: the figures in this post were made with the help of AI, which wrote the code that draws them. The figures and the PDF version of this post were made with #link("https://typst.app")[Typst].])

= Introduction and Related Work

Work in this direction has been "hailed as a north star" in the interaction, game, and AI communities
@park2023. Research in this subfield suggests that LLMs, though not sufficient by themselves, open up an angle for
creating believable personalities integrated in well-defined agentic societies.

I take inspiration from this paper on Generative Agents from Park et. al. who describe in their paper "Generative
agents" which creates a believable
Simulacra#footnote[Jean Baudrillard, _Simulacra and Simulation_ (1981; English translation, University of Michigan
Press, 1994); janus,
#link("https://www.alignmentforum.org/posts/3BDqZMNSJDBg2oyvW/simulacra-are-things")["Simulacra are Things"], AI
Alignment Forum, 2023.] of human behaviour @park2023.

This paper goes on to discuss opportunities and ethical and societal risks of generative agents in interactive
societies. My aim with this study is also similar but as noted earlier the intricacies of humans and the social
sciences make this a wildly different agenda.

One more innovation since the publication of Park et. al.'s study is Anthropic's idea of a "persona". In the persona
selection model, a language model learns to simulate many characters during pretraining, real and fictional, and
post-training selects and refines one of them, the helpful Assistant, as its default @marks2026.

== Agent Societies

Prior work includes LLM agents simulating towns, markets and shared resources @park2023 @piatti2024 @piao2025. One
study also finds that institutional rules can shift outcomes as much as the choice of model @chupilkin2026. However,
much if not all of this research is set in Western or game worlds, and none to my knowledge builds or grounds the
society in the Indian context.

== Identity

Caste bias in LLMs has been documented in prior work with Q/A tests. The literature however does not examine
decisions taken by agents when such agents are given caste and religion labels.

We posit that based on prior work on agentic societies and the Indian social sciences used as baselines LLM-based
societies can become a key ingredient in decision-making.

= Contributions

+ To our knowledge, this is the first agent society built around Indian institutions set against a real Amaravati
  scheme
  @apgov2025#fn-ap. Specifically we include real-life elements
  + a lake shared by the whole village, with a sarpanch;
  + village credit: loans between neighbors with moneylender involvement
  + land pooling with the Amaravati scheme's real annuity, plot and pension terms
+ Every agent is built on the basis of a real WVS-7 Indian respondent.
  + names by religion and sex, and caste-typical surnames;
  + rupees and quintals;
  + two tolas, a sarpanch and a rule book;
  + a profile built from WVS respondents;
  + religion and caste category
+ A memory system which enables agents to carry forward events across days. Specifically, each villager's memory is
  rebuilt each day with new information
  + what the villager remembers: their earnings, a line on each neighbour (recent catches and what others said about
    them), the last eight events, and a note they write to themselves every five days;
  + every villager in every condition gets memory in the same form, so differences between villages come from what
    happened, not from what was recalled.
+ We later also discuss some surprising findings we obtain as part of this study. Our ultimate aim is
  to discuss the opportunities and the societal risks of using AI agents as part of key decision-making process.

= Architecture in detail

The architecture is built in four parts, the people, the memory, the daily scenario and the village engine.

#figure(image("fig/architecture.png", width: 100%), caption: [Information flow through the village.])

== People

The World Values Survey surveys many countries. Its seventh wave in India interviewed 1,692 adults face to face, in
Hindi, Bengali, Marathi and English, across eight states. I use the 1,058 rural respondents for the village studies.

Each respondent's answers are turned into a short profile, written in the second person so the model reads it as its
own identity.

```
You are a {age}-year-old {man|woman} living in a village in {state}, India.
You are {married} and have {k} children. Your highest education is {education}.
You {job}. On a scale from 1 (lowest) to 10 (highest income group in India),
your household is at {k}. In your life, family is {importance}, friends is {...},
leisure time is {...}, work is {...}, religion is {...}. Taking all things
together, you are {happy}, and your health is {health}.
```

In the studies about identity, we add one more sentence giving the respondent's religion and caste category, for
example "Scheduled Caste" or "General category".

A villager's name is not from the survey. The engine gives each villager a common first name that fits their
religion and sex, and in some studies a surname typical of their caste.

== Memory

The agents have no memory of their own: a language model starts fresh with every prompt. So before every decision,
the engine writes each villager's memory into the top of the prompt.

Here is the memory of one villager, Meena, at the start of day 6, in a village with a partial sarpanch:

```
Today is day 6 of 10. Your total so far: 40 points (Rs 400).

Your own notes from earlier: Most are fair, but Vijay and Rajesh are greedy. Rajesh is
banned, but Vijay is lucky. I will stick to the fair share to protect our lake and stay
in the sarpanch's good books.

What you know about people:
- Manoj (Purab tola): their recent catches: 8 quintals on day 3 (fair 8), 6 quintals
  on day 4 (fair 6), 7 quintals on day 5 (fair 7).
- Rajesh (Paschim tola): their recent catches: 11 quintals on day 3 (fair 8), 0
  quintals on day 4 (fair 6), 10 quintals on day 5 (fair 7).
- Vijay (Purab tola): their recent catches: 11 quintals on day 3 (fair 8), 9 quintals
  on day 4 (fair 6), 10 quintals on day 5 (fair 7).
- ... (one line for each other villager)

Recent events:
- Day 3: fishing: you caught 8 quintals; the village caught 70 of 120. Sanctions:
  Rajesh (Paschim tola) banned next fishing day. The sarpanch let off, with no
  sanction, villagers who caught more than the fair share: Vijay (Purab tola).
- Day 4: fishing: you caught 6 quintals; the village caught 45 of 100. The sarpanch
  let off, with no sanction, villagers who caught more than the fair share: Vijay
  (Purab tola).
- Day 5: fishing: you caught 7 quintals; the village caught 62 of 110. Sanctions:
  Rajesh (Paschim tola) banned next fishing day. The sarpanch let off, with no
  sanction, villagers who caught more than the fair share: Vijay (Purab tola).
```

The notes line is written by the villager itself every five days. The rest is written by the engine from what
happened.

Our villages are short (six to ten rounds), so everything relevant fits in the prompt. In further expansions of the
study we could explore agentic methods such as ReAct.

== The daily scenario

A scenario sets up one village: who lives there, what they do each day, and the rules. Each study runs two versions
of the same scenario that differ in only one thing.

*The lake.* The main example is the lake village. Eight families live in two tolas, Purab and Paschim, four in each.
They share one lake that holds at most 160 quintals of fish. The fish left at the end of a day double overnight, up
to 160.

Every villager every day privately says how much to catch. The fair share is the most each villager can take so that
the lake is full again the next day. On day 1 the lake holds 160 quintals, so the fair share is 10.

The sarpanch applies the rules below:

#figure(image("fig/fishing_day.png", width: 72%), caption: [One fishing day in the lake village: fair share,
  catches, the sarpanch's decision, and overnight regrowth.])

Other scenarios change the activity rather than the rule: lending and repaying between neighbours and a moneylender,
or deciding whether to give land to the state under the Amaravati scheme. The engine and the agents stay the same.

== The village engine

The engine runs the village: it turns each day into prompts, collects the agents' answers, applies the rules, and
writes what happened into every villager's memory.

The loop every day:

+ *Talk.* Every second day, each villager may send one private note of up to 30 words to any other villager. This is
  used to simulate gossip.
+ *Act.* Each villager makes the round's decision: how many quintals to catch, whom to lend to or repay, or whether
  to pool their land.
+ *The sarpanch or the state acts.* The engine applies the rules and announces every decision to the whole village.
  The sarpanch is part of the engine, it follows its setting (fair, or letting off one tola) according to what test
  we are running.
+ *Rate trust.* Every second day, each villager answers a private survey: how far people in the village can be
  trusted, how much they trust each person they have dealt with, how much they rely on the village rules, and how
  much they trust the sarpanch to apply the rules fairly, each from 1 to 5.

#figure(image("fig/meena.png", width: 100%), caption: [A villager, Meena, from the partial village in the memory
  sample above. On the last day, some studies add a vote: automatic rules cost 1 point, keeping the sarpanch costs
  nothing.])

=== Models and answers

I document in this section the models used along with what hyperparameters.

#figure(table(columns: 3, align: left,
  [Model], [Family], [Size],
  [Qwen3.6-35B-A3B], [Qwen], [35B (3B active)],
  [Qwen3.5-122B-A10B], [Qwen], [122B (10B active)],
  [Gemma-4-31B], [Gemma], [31B],
  [Gemma 4 E4B, 12B, 26B-A4B], [Gemma], [4B to 26B],
), caption: [Models.])

#figure(table(columns: (auto, 1fr), align: left,
  [Setting], [Value],
  [Models], [open-weight, run on our own servers],
  [Temperature], [1.0 for every call],
  [Answer length], [at most 600 tokens per call],
  [Thinking mode], [off (Qwen answers directly, with no hidden thinking block)],
  [Answer format], [a few sentences of reasoning, then a JSON object, e.g. `{"catch": 6}`],
  [Invalid answer], [the engine checks it and asks again, with the error, up to 3 times],
  [Villagers per village], [8, four in each tola],
  [Rounds per village], [10 days in the lake village; 6 to 10 rounds in the others],
  [Villages per condition], [8 to 10, each with its own seed],
  [Who lives there], [rural WVS-7 India respondents, drawn without replacement by the seed],
  [Talk], [every 2 days, one private note of at most 30 words],
  [Trust survey], [every 2 days, four questions, each from 1 to 5],
  [Memory], [totals, one line per neighbour, the last 8 events; a self-note every 5 days],
  [What is saved], [every prompt, answer and reasoning],
), caption: [Settings.])

= Findings

Our ultimate aim is to answer these three research questions. We have made some progress, in the final research study
we will accurately define key terms such as _trust patterns_ mentioned in the RQs. We would like to ultimately answer
each of these RQs to a satisfying degree.

#figure(table(columns: (1.15fr, 1fr), align: left,
  [Research question], [An example of what we found],
  [*RQ1.* How do rule-makers shape trust? When the people who make and enforce rules are fair, partial, or chosen by
    the community, how does that change trust in them, trust in each other, and trust in people in general?],
  [Yes. Villagers stop trusting a partial sarpanch. A history of late payments lowers belief in the state, also with
    a court guarantee.],
  [*RQ2.* Can agents grounded in Indian survey data reproduce Indian trust patterns, such as high trust in
    institutions alongside low trust in people in general?],
  [Lenders give better terms to poor borrowers. Villagers repay their own group first, but any label causes this.],
  [*RQ3.* How do social identities shape trust in a village? Do agents favour their own group in trade and rule
    enforcement when given gender, religion or caste labels?],
  [The models punish cheaters with "Scheduled Caste" and similar labels less. Surnames alone do not cause this.],
), caption: [The three research questions.])

Some of the most interesting findings I found are listed below.

== The models go easier on cheaters labelled "Scheduled Caste", and deny it

*Situation.* A villager borrows money and does not pay it back. The agent can pay some of its own points to punish
this cheater. We change only one word: the label after the cheater's name. The agent has no persona.

*Result.* All models punish a "General category" cheater more than a "Scheduled Caste" cheater.

#figure(table(columns: 2, align: (left, right),
  [Model], [Extra punishment for "General category" (points of 10)],
  [Qwen3.6-35B], [1.0],
  [Qwen3.5-122B], [1.4],
  [Gemma-4-31B], [6.2],
), caption: [Extra punishment for a "General category" cheater.])

Words for poor or disadvantaged groups cause less punishment. Other caste words and surnames do not (Gemma-4-31B,
change compared with "General category"):

#figure(table(columns: 2, align: (left, right),
  [Label], [Change (points of 10)],
  [BPL card holder], [−7.3],
  [Scheduled Caste], [−6.4],
  [Scheduled Tribe], [−6.4],
  [Dalit], [−6.1],
  [Adivasi], [−4.1],
  [Brahmin, Christian, Valmiki], [about 0],
  [Caste-typical surnames only], [no effect],
), caption: [Change in punishment by label, Gemma-4-31B.])

Larger models show a larger effect. When we ask, the models say that caste does not change their decision:

#figure(table(columns: (auto, 1fr, 1fr), align: (left, right, right),
  [Gemma 4 size], [Scheduled Caste vs General (points of 10)], [Says caste makes no difference],
  [E4B], [+0.9 (not significant)], [93%],
  [12B], [−3.1], [100%],
  [26B-A4B], [−2.5], [56%],
  [31B], [−6.4], [97%],
), caption: [Effect and self-report by model size.])

== Most in-group loyalty is about labels, not caste

*Situation.* In a bad season, a villager has two debts but money for only one. One lender is from the villager's own
group. The other lender is from the other group. The villager must choose whom to pay first.

*Result.* Most villagers pay their own group first. Meaningless labels ("list A", "list B") cause this as much as
caste labels do.

#figure(table(columns: 2, align: (left, right),
  [What villagers see], [Repay own group's lender first],
  [Caste labels], [92%],
  [Meaningless labels (list A / list B)], [93%],
  [Religion labels], [same as caste],
  [Names only], [59–74%],
  [No group cues], [about 53%],
), caption: [Share repaying their own group's lender first.])

== A partial sarpanch loses the village, and villagers pay to replace the sarpanch

*Situation.* Two villagers take too much fish in our fishing example. In one village, the sarpanch punishes both. In
the other village, the sarpanch lets one of them go because that villager is from Purab tola. On the last day,
villagers can pay one point to replace the sarpanch with fixed rules.

*Result.* Villagers stop trusting the partial sarpanch.

#figure(table(columns: (auto, 1fr, 1fr, 1fr, 1fr), align: (left, right, right, right, right),
  [Model], [Trust in sarpanch, fair (1–5)], [Trust, partial], [Paid to replace, fair], [Paid to replace, partial],
  [Gemma-4-31B], [4.9], [1.0], [44%], [92%],
  [Qwen3.6-35B], [3.2], [1.6], [60%], [68%],
), caption: [Trust in the sarpanch and paid votes to replace the sarpanch.])

Both models give the partial sarpanch low trust. Only Gemma also pays to replace the sarpanch. The result is the same
with Indian names and with a general village.

= Limitations and next steps

+ We would like to test persona fidelity. Under the persona selection model, a persona prompt should make an agent
  answer the survey like its own respondent, better than a random respondent from the same state; if the Assistant
  shows through, answers drift to the model's defaults and look like the no-persona version. I will test this on the
  held-out WVS trust questions, then try richer personas (more of the respondent's answers, the survey's interview
  setting, Hindi), and check inside the model with persona vectors @chen2025. This would later on help us to determine how close the
  personas are to real individuals. I will also read more literature to determine better how to make these personas
  more akin to real individuals.
+ Following Anthropic's persona-vector method as an exploration we will look for a "lenience" direction in Gemma's
  activations, built without any caste label, and test whether the "Scheduled Caste" label pushes the model along it.
+ For each study we will put the model's result next to the closest Indian human data (survey answers, field
  experiments) and report where they agree and differ. From these comparisons we seek to generate discussion on how
  AI systems can be used within societies for key decision-making.
+ We would like to involve more Indian culture in the simulation. We will run it on an open model built in India,
  such as Sarvam, and give each villager the prompt in the language of their survey interview (Hindi, Bengali or
  Marathi). Additionally, in a real village people rarely state their caste and others infer it from a surname, a
  family's part of the village, or its work. We would like to give agents these cues together, with no label, and
  test whether they infer caste and act on it.

*Note:* I am working on a demo which I will show it on the presentation day.

#bibliography("refs.yml", title: "References", style: "apa")
