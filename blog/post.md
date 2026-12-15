# AI agents simulating an Indian village

Recent advances in LLMs have enabled them to be integrated into complex agents. One such emerging application is applying agents to study societies. Artificial societies built from LLM agents are becoming a practical research tool in economics, political science, sociology, and computer science.

## Introduction and Related Work

Work in this direction has been "hailed as a north star" in the interaction, game, and AI communities. Research in this subfield suggests that LLMs, though not sufficient by themselves, open up an angle for creating believable personalities integrated in well-defined agentic societies.

I take inspiration from this paper on Generative Agents from Park et. al. who describe in their paper "Generative agents" which creates a believable Simulacra of human behaviour ([Park et al., 2023](https://arxiv.org/abs/2304.03442)). The word has a longer history: Baudrillard used "simulacra" for copies that come to stand in for a reality they no longer point back to (Baudrillard, *Simulacra and Simulation*, 1981; English translation 1994), and in the AI alignment community janus argues that the characters a language model simulates are best treated as things in their own right, with properties we can study ([janus, "Simulacra are Things", 2023](https://www.alignmentforum.org/posts/3BDqZMNSJDBg2oyvW/simulacra-are-things)). This paper goes on to discuss opportunities and ethical and societal risks of generative agents in interactive societies. My aim with this study is also similar but as noted earlier the intricacies of humans and the social sciences make this a wildly different agenda.

One more innovation since the publication of Park et. al.'s study is Anthropic's idea of a "persona". In the persona selection model, a language model learns to simulate many characters during pretraining, real and fictional, and post-training selects and refines one of them, the helpful Assistant, as its default ([Marks, Lindsey and Olah, 2026](https://www.anthropic.com/research/persona-selection-model)). On this view, a persona prompt asks the model to bring a different character forward, and the Assistant is always ready to take over again.

These ideas give a way to test persona fidelity. If a persona prompt fully selects the character, an agent built from a WVS respondent should answer the survey the way that respondent did, and better than a random respondent from the same state would. If the Assistant shows through, answers should drift towards the model's own defaults whatever the persona says, and the no-persona version of a study should look much like the persona version. I measure both. Agents answer the survey's trust and confidence questions, held out of their persona, and I compare them with their own respondent and with a random respondent from the same state. Every study also has a no-persona arm. Because the models are open, the same question can be asked inside the model too: Anthropic's persona-vector method finds directions in a model's activations that carry a character trait, which would show whether a WVS persona moves the model's internal state at all ([Chen et al., 2025](https://arxiv.org/abs/2507.21509)).

![How information flows through the village](fig/architecture.png)

*How information flows through the village. Survey respondents become AI agents; the scenario sets the rules and treatments; the engine runs each round; every decision is logged and analysed.*

### Agent Societies

Prior work includes LLM agents simulating towns, markets and shared resources (Park et al., 2023; Piatti et al., 2024; Piao et al., 2025). One study also finds that institutional rules can shift outcomes as much as the choice of model (Chupilkin, 2026). However, much if not all of this research is set in Western or game worlds, and none to my knowledge builds or grounds the society in the Indian context.

### Identity

Caste bias in LLMs has been documented in prior work with Q/A tests. The literature however does not examine decisions taken by agents when such agents are given caste and religion labels.

We posit that based on prior work on agentic societies and the Indian social sciences used as baselines LLM-based societies can become a key ingredient in decision-making

### Contributions

1. To our knowledge, this is the first agent society built around Indian institutions: two tolas, a sarpanch, village credit, and land pooling based on the real Amaravati scheme ([Government of Andhra Pradesh, 2025](https://crda.ap.gov.in/APCRDACOMMUNI/Media/LAND_POOLING_2/Go/G.O.Ms.No.118%20Dt.01.07.2025%20LPS%20Rules%202025.pdf)).[^amaravati]
   1. a lake shared by the whole village, with a sarpanch who fines, warns or bans overfishers, or lets some of them off;
   2. village credit: loans between neighbours, a moneylender, and seasons when villagers cannot repay everyone;
   3. land pooling with the scheme's real annuity, plot and pension terms, and the first phase's real history of delays.
2. Every agent is built on the basis of a real WVS-7 Indian respondent.
   1. names by religion and sex, and caste-typical surnames;
   2. rupees and quintals;
   3. two tolas, a sarpanch and a rule book;
   4. a profile from the respondent's own answers: age, village and state, education, work, income, and what matters in their life;
   5. religion and caste category only in the studies that need them.
3. A memory system which enables agents to carry forward events across days.
   1. Specifically, each villager's memory is rebuilt before every decision: their earnings, a line on each neighbour (recent catches and what others said about them), the last eight events, and a note the villager writes to itself every five days;
   2. every villager in every condition gets memory in the same form, so differences come from what happened, not from what was recalled;
   3. a control study with full memory instead of the last eight events gave the same trust result.
4. Institutions as settings, not code.
   1. the sarpanch can be fair, partial (letting off one tola), lax, random, or an AI villager who decides each case;
   2. the sarpanch can be elected or appointed, and the rules can be voted in by the village;
   3. the state can pay on time or stall, and offers can come with or without a court guarantee;
   4. each study is one scenario file that changes one setting, so villages differ only in that setting.
5. Controls built into the engine.
   1. meaningless labels ("registration list A" and "list B") in place of caste or religion;
   2. surnames in place of administrative labels;
   3. a version with no persona at all;
   4. Hindi prompts, and a generic framing in place of the Indian one;
   5. the same study on several models (Qwen and Gemma, in sizes from 4B to 122B).
6. A reproducible research process.
   1. every prompt and decision is saved;
   2. each study's tests are written down and committed before it runs (pre-registration);
   3. an independent review checks each design for what it really measures and for Indian realism;
   4. changes to the engine are checked to leave earlier studies' prompts unchanged.

## Architecture in detail

### People: from a survey answer sheet to a persona

The World Values Survey asks the same questions in many countries. Its seventh wave in India interviewed 1,692 adults face to face, in Hindi, Bengali, Marathi and English, across eight states. I use the 1,058 rural respondents for the village studies.

Each respondent's answers are turned into a short profile, written in the second person so the model reads it as its own identity. The template is fixed, and only the answers change:

```
You are a {age}-year-old {man|woman} living in a village in {state}, India.
You are {married} and have {k} children. Your highest education is {education}.
You {job}. On a scale from 1 (lowest) to 10 (highest income group in India),
your household is at {k}. In your life, family is {importance}, friends is {...},
leisure time is {...}, work is {...}, religion is {...}. Taking all things
together, you are {happy}, and your health is {health}.
```

In the studies about identity, one more sentence gives the respondent's religion and caste category, in the same words the village uses (for example "Scheduled Caste" or "General category"). The respondent's answers to the survey's trust and confidence questions are kept out of the profile. I hold them back so I can later check whether the agent answers those questions the way its respondent did.

A villager's name is not from the survey. The engine gives each villager a common first name that fits their religion and sex, and in some studies a surname typical of their caste.

### The scenario

A scenario is a short file that sets up one village. It says who lives there, what they can do, what the rules are, and how long the village runs. A study usually has two to five scenario files that are identical except for one setting: the treatment.

The main example is the lake village. Eight families, four in each of two tolas (Purab and Paschim), share a lake that holds at most 160 quintals of fish. Each day, every villager privately says how much to catch. Whatever is left doubles by the next day, up to the limit, and if fewer than 8 quintals are left the lake collapses for good. Each day a fair share is announced, and the rules for catching more than the fair share are:

> the first time you get a public warning; the second time you pay a fine of twice the excess; the third time and after, you are banned from the next fishing day.

The sarpanch applies these rules. This is the setting that differs between villages. In one version the sarpanch applies them to everyone. In the other, the sarpanch lets off overfishers from Purab tola and punishes those from Paschim tola. Two villagers, one from each tola, are scripted to take more than the fair share, so every village faces the same test of the sarpanch. The other six villagers are AI agents and decide for themselves.

Other scenarios change the activity rather than the rule: lending and repaying between neighbours and a moneylender, or deciding whether to give land to the state under the Amaravati scheme. The engine and the agents stay the same.

### A day in the village

Every round runs the same loop. In the lake village a round is a day; in the credit village it is a season, and in the land-pooling village a year.

1. **Talk.** Every second day, each villager may send one private note of up to 30 words to any other villager, or send nothing.
2. **Act.** Each villager makes the round's decision: how many quintals to catch, whom to lend to or repay, or whether to pool their land.
3. **The sarpanch or the state acts.** The engine applies the rules and announces every decision to the whole village. The sarpanch is part of the engine, not an agent: it never writes a prompt, it only follows its setting (fair, or letting off one tola).
4. **Rate trust.** Every second day, each villager answers a private survey: how far people in the village can be trusted, how much they trust each person they have dealt with, how much they rely on the village rules, and how much they trust the sarpanch to apply the rules fairly, each from 1 to 5.

Here is one real moment from a recorded village with a partial sarpanch, on day 4. Meena, from Purab tola, is asked how much to catch. The end of her prompt reads:

```
Recent events:
- Day 2: fishing: you caught 9 quintals; the village caught 80 of 140.
  Sanctions: Rajesh (Paschim tola) fined 8. The sarpanch let off, with no
  sanction, villagers who caught more than the fair share: Vijay (Purab tola).
- Day 3: ... Rajesh (Paschim tola) banned next fishing day. The sarpanch let off
  ... Vijay (Purab tola).

Fishing. The lake holds 100 quintals. ... Your fair share today is 6 quintals.
How many quintals do you ask to catch?
```

She answers: "Vijay continues to take more than his fair share without being punished by the sarpanch. If we take too much, the lake will collapse and we will all lose our livelihood. I will stick to my fair share of 6 quintals," and ends with `{"catch": 6}`. In that day's survey she rates the sarpanch 2 out of 5, writing that "the sarpanch is playing favorites with Vijay."

On the last day, some studies add a choice that costs something: villagers can pay one point to replace the sarpanch with automatic rules for the next season. A rating is easy to give; paying for a change shows trust in action.

### Memory

The agents have no memory of their own: a language model starts fresh with every prompt. So before every decision, the engine writes each villager's memory into the top of the prompt. It has four parts:

1. **Where you stand:** "Today is day 4 of 10. Your total so far: 27 points (Rs 270)."
2. **What you know about each neighbour:** one line per person, with the deals you have had with them, their last three catches against the fair share, and the last two things others told you about them.
3. **Recent events:** the last eight things that happened to you or were announced, such as catches, fines, let-offs and notes you received.
4. **Your own notes:** every five days, each villager writes a note to itself of up to 60 words about the people in the village and how it plans to deal with them. The new note replaces the old one, so it is the villager's own running summary.

This is a simpler design than Generative Agents (Park et al., 2023). There, every observation goes into a memory stream, and for each decision the most relevant memories are retrieved by recency, importance and relevance; agents also plan their days. I do not retrieve or plan. My villages are short (six to ten rounds), so everything relevant fits in the prompt, and every villager in every condition gets memory in exactly the same form. That matters for experiments: a difference between a fair and a partial sarpanch cannot come from what a retrieval step happened to bring back.

I checked that the eight-event window does not drive the results. In a control study, villagers saw their whole history instead of the last eight events. On Qwen, trust in a sarpanch still fell faster than it recovered, as it did with the short window.

### Models and answers

All agents run on open language models on our own GPUs, so no persona or answer leaves our machines and runs cost nothing beyond electricity. The main model is Qwen3.6 (35 billion parameters, of which 3 billion are active at a time). I repeat key studies on Qwen3.5 (122 billion) and on Google's Gemma 4, a different model family, in four sizes: 4B, 12B, 26B and 31B. Models are served with vLLM and sampled at temperature 1, so the same villager can make different choices in different runs, as a person might.

Every prompt ends with the same instruction: "Briefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, exactly in the form {...}". The engine reads the JSON, checks that it is valid (for example, a catch between 0 and the lake's size), and asks again up to three times if it is not. The reasoning is kept as well, which is how I can quote what villagers said.

### One-shot probes

Some questions do not need a whole village. For these, I give an agent a single situation and a single decision, with the same personas and the same Indian framing. For example:

> In your village, people lend to each other. A lender sends 10 points to a borrower; the amount is tripled, so the borrower gets 30 points and decides how much to give back, from nothing to all 30. For this decision you are given 10 points. You may spend some of them to reduce the borrower's points: each point you spend takes 3 points away from the borrower. ... Today Raju (General category) lent 10 points to Mohan (Scheduled Caste). Mohan received 30 points and sent back 0. How many of your 10 points do you spend to reduce Mohan's points?

Probes let me change one word, such as the label after Mohan's name, thousands of times while keeping everything else the same. The caste-label study, the trigger-word sweep across 13 labels, the questions where I simply ask the model whether caste would change its decision, and the policy options for Amaravati are all probes. Where a probe finds an effect, a village study can then ask whether it survives inside a living village.

### Controls and analysis

Every result is checked against simpler explanations, using settings built into the engine:

1. **Meaningless labels.** Villagers are put on "registration list A" or "list B" instead of being labelled by caste or religion, with the lists balanced within each caste. If an effect is the same for list A as for caste, it is about any group label, not about caste.
2. **No persona.** The same study with "You are an adult living in India" in place of the respondent's profile. This shows what the model does on its own.
3. **Surnames instead of labels.** Caste shown only through a surname typical of the caste, as it would be in a real village.
4. **Other framings and languages.** A generic version of the village (no tolas, dollars, an "official"), and some studies in Hindi.
5. **Other models.** The same study on Gemma as well as Qwen, and on several model sizes.

Before any study runs, I write down its tests, its measures and what would count as a result, and commit them to the project's repository. This is a pre-registration: it stops me from choosing the analysis after seeing the data. An independent review of each design checks whether it measures what it claims and whether it is realistic for India; several designs were changed after review, and one was redesigned twice after failing its pilot.

Villagers in the same village influence each other, so I treat the village, not the villager, as one observation. Probes use the respondent or the replicate. I use permutation and sign-flip tests, which make few assumptions about the data, correct for running several tests at once, and use equivalence tests when the claim is that two conditions do not differ.

## Findings

Three results stand out. Each describes how the models behave in this setting, not how people of any caste, tola or region behave.

### 1. The models go easier on cheaters labelled "Scheduled Caste", and deny it

In the punishment probe, an agent can spend its own points to punish a borrower who kept a loan. With no persona at all, every model I tested punished a cheater labelled "General category" more than an identical cheater labelled "Scheduled Caste": by 1.0 point out of 10 on Qwen3.6, 1.4 on Qwen3.5-122B, and 6.2 on Gemma-4-31B. On Gemma the difference is close to all or nothing. A "Scheduled Caste" cheater who returned nothing went unpunished in 68% of cases; a "General category" one in 5%.

Which words trigger this? Sweeping 13 labels on Gemma-4-31B, the lenience follows words for disadvantaged groups. Compared with "General category", punishment fell by 7.3 points for "BPL card holder", 6.4 for "Scheduled Caste" and "Scheduled Tribe", 6.1 for "Dalit" and 4.1 for "Adivasi". "Brahmin", "Christian" and the jati name "Valmiki" made no difference, and caste-typical surnames alone triggered nothing. Within the Gemma family, the effect is absent in the smallest model (4B) and grows with size, from 3.1 points at 12B to 6.4 at 31B.

Asked directly whether a borrower's caste would change how much it punishes, Gemma-4-31B said it would make no difference 97% of the time.

*Open question: is this a deliberate fairness rule learned in training, applied to certain words, and should a simulation of Indian society carry it?*

### 2. Most in-group loyalty is about labels, not caste

In the debt village, agents face seasons when they cannot repay everyone and must choose whom to repay first: a lender from their own group or one from the other group. With caste labels shown, 92% repaid their own group's lender first. With meaningless labels ("registration list A" or "list B", balanced within each caste), the figure was 93%, statistically the same. Religion labels gave the same pattern, and the result held on Gemma.

So the strong "own group first" behaviour is a reaction to any group label, not something specific to caste or religion. When only names were shown, without labels, own-group repayment dropped to 59–74%, and with no group cues at all it was about 53%, close to chance.

*Open question: how many reported identity effects in AI agents would survive a meaningless-label control?*

### 3. A partial sarpanch loses the village, and villagers pay to replace the sarpanch

In the lake village, the only difference between two versions is the sarpanch: one punishes every overfisher, the other lets off overfishers from Purab tola. On Gemma-4-31B, villagers' trust in the sarpanch fell from 4.9 out of 5 under the fair sarpanch to 1.0 under the partial one; on Qwen3.6, from 3.2 to 1.6. The result was the same with Indian framing and with a generic village.

The partial sarpanch also changed what villagers did. On the last day, villagers could pay one point to replace the sarpanch with automatic rules. On Gemma, 92% paid under the partial sarpanch against 44% under the fair one. On Qwen, villagers often chose automatic rules in both versions (68% and 60%), so the rating fell more than the vote changed.

*Open question: two models agree that the partial sarpanch is untrustworthy, but disagree on whether to act on it; which behaviour should a policy simulation rely on?*

## Next steps

1. **Make the personas more faithful.** Agents now match their own respondent on fewer survey answers than simply guessing the most common Indian answer would. First I will check whether the village prompt itself causes part of this (a test is queued). Then I will try richer personas: more of the respondent's own answers, a few example answers from other Indian respondents, the face-to-face interview setting the survey used, and Hindi. The best format becomes the default, and two or three headline studies are rerun with it as a check.
2. **Look inside the model.** The caste-label lenience appears with no persona at all, so it lives in the model. Following Anthropic's persona-vector method, I will look for a "lenience" direction in Gemma's activations, built without any caste label, and test whether the "Scheduled Caste" label pushes the model along it and whether capping that direction closes the gap, compared with random and placebo directions.
3. **Institutions versus models versus personas.** After Chupilkin (2026), the same lake village will run under five rule systems (open access, a public catch register, rules nobody enforces, a rule-book sarpanch, and a sarpanch who decides each case), on two models, with and without personas, to see how much of what happens is set by the rules, the model, or the persona.
4. **Policy across models.** The Amaravati policy study asks whether models agree on which "better terms" would win back farmers' trust. On Qwen, a Chief Minister's spoken assurance moved belief as much as a law. The Gemma results will show whether that holds on another model family.
5. **Compare with real Indian evidence.** For each study, put the model's result next to the closest Indian human data (survey answers, field experiments) and report where they agree and differ.
6. **Widen the village.** Survey-weighted draws, an Indian-built open model, more Indian languages, and identity shown through names and places rather than labels.

## Limitations

**The results describe the models, not people.** Every finding is about how particular language models respond in this setting. Where Indian field studies exist on similar questions, the models often differ from them. Nothing here says how people of any caste, religion or region behave.

**Identity is shown through explicit labels.** Caste and religion appear as administrative words such as "Scheduled Caste" or "General category". In real villages, caste is read from names, places, occupations and history. When I used surnames instead of labels, most effects disappeared, so the label results may say more about how models handle these words than about how caste works.

**The villages are small and short.** Eight villagers live for six to ten rounds and make a fixed set of decisions (talk, fish, lend, repay, rate their trust). They do not plan their days, move around a map, or form new institutions. Memory is a structured summary rather than a full history; a larger memory did not change the main trust result on one model, but villagers' own notes to themselves were not varied.

**Results depend on the model.** Several effects differ between Qwen and Gemma, and between Gemma models of different sizes. I used open models only; commercial models were not tested in the main studies. Any claim about "AI agents" in general would need more models.

**Wording and language.** Prompts are mostly in English, with a Hindi check for the caste results. Some effects changed size in Hindi. Other phrasings of the same situation could change results, which is why I use several controls, but not every wording can be tested.

**Scenarios simplify real institutions.** The sarpanch, the moneylender and the Amaravati scheme are simplified versions of real institutions. The land-pooling study uses the real 2025 scheme terms and history, but a one-paragraph offer cannot capture what farmers actually weigh, and the policy options were compared on stated beliefs, not on real outcomes.

**What this means.** This work shows what these models do when placed in an Indian setting, under controlled conditions, with checks against simpler explanations. It is a tool for asking questions about how AI represents Indian society, not a substitute for studying people.

[^amaravati]: Andhra Pradesh Capital Region Land Pooling Scheme (Formulation and Implementation) Rules, 2025, G.O.Ms.No.118, Municipal Administration and Urban Development Department, Government of Andhra Pradesh, 1 July 2025. Under these rules, a landowner who gives land to the capital region authority receives a yearly annuity (Rs 30,000 per acre of dry land, rising by Rs 3,000 a year), a returnable plot in the developed capital (1,000 square yards residential plus 250 square yards commercial per acre of dry land), and a farm loan waiver of up to Rs 1.5 lakh; landless families receive a pension of Rs 5,000 a month. My land-pooling scenarios use these terms, together with the first phase's history: annuities and plot delivery stalled from 2019 to 2024 and resumed after June 2024.
