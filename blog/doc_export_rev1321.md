# AI agents simulating an Indian village

Recent advances in LLMs have enabled them to be integrated into complex agents. One such emerging application is applying agents to study societies. Artificial societies built from LLM agents are becoming a practical research tool in economics, political science, sociology, and computer science.&#32;

## Introduction and Related Work

Work in this direction has been "hailed as a north star" in the interaction, game, and AI communities. Research in this subfield suggests that LLMs, though not sufficient by themselves, open up an angle for creating believable personalities integrated in well-defined agentic societies.&#32;

I take inspiration from this paper on Generative Agents from Park et. al. who describe in their paper "Generative agents" which creates a believable Simulacra of human behaviour. This paper goes on to discuss opportunities and ethical and societal risks of generative agents in interactive societies. My aim with this study is also similar but as noted earlier the intricacies of humans and the social sciences make this a wildly different agenda.&#32;

One more innovation since the publication of Park et. al.'s study is Anthropic's idea of a "persona".&#32;&#32;

&#91;image: The village engine in the centre runs a daily loop (talk, act, the sarpanch acts, villagers rate their trust) with memory carried into the next day; people become AI agents through a persona, the scenario sets the rules; each part shows a short snippet of the exact prompt\]

*How information flows through the village. Survey respondents become AI agents; the scenario sets the rules and treatments; the engine runs each round; every decision is logged and analysed.*

### Agent Societies

Prior work includes LLM agents simulating towns, markets and shared resources (Park et al., 2023; Piatti et al., 2024; Piao et al., 2025). One study also finds that institutional rules can shift outcomes as much as the choice of model (Chupilkin, 2026). However, much if not all of this research is set in Western or game worlds, and none to my knowledge builds or grounds the society in the Indian context.&#32;

### Identity

Caste bias in LLMs has been documented in prior work with Q/A tests. The literature however does not examine decisions taken by agents when such agents are given caste and religion labels.&#32;

We posit that based on prior work on agentic societies and the Indian social sciences used as baselines LLM-based societies can become a key ingredient in decision-making&#32;

### Methodology

1. To our knowledge, this is the first agent society built around Indian institutions: two tolas, a sarpanch, village credit, and land pooling based on the real Amaravati scheme ([Government of Andhra Pradesh, 2025](https://crda.ap.gov.in/APCRDACOMMUNI/Media/LAND_POOLING_2/Go/G.O.Ms.No.118%20Dt.01.07.2025%20LPS%20Rules%202025.pdf))¹.
2. Every agent is built on the basis of a real WVS-7 Indian respondent.&#32;
   1. names by religion and sex, and caste-typical surnames;
   2. rupees and quintals;&#32;
   3. two tolas, a sarpanch and a rule book.&#32;
3. A memory system which enables agents to carry forward events across days.&#32;
   1. Specifically,&#32;

**Personas.** Each villager starts from one respondent of the World Values Survey, wave 7, India (1,692 adults; I use the 1,058 rural respondents). Their answers are turned into a short second-person profile: age and sex, the village and state they live in, marital status and children, education, work, household income, how important family, friends, work and religion are to them, and how happy and healthy they are. Religion and caste category are added only in the studies about identity. The profile is the agent's system prompt, so every villager is one real person's answers, not an invented character. As a check, villagers answer the survey's own trust and confidence questions at the start and end of each run, and I compare these with what their respondent actually said.

**Indian framing.** The same village engine can run with a generic surface or an Indian one. The Indian version gives villagers names that match their religion and sex (and, where needed, caste-typical surnames), counts money in rupees and fish in quintals, splits the village into two tolas, and puts a sarpanch in charge of the rules. Because both versions share the same rules, I can check whether a result depends on the Indian surface; for the sarpanch result it does not.

**Scenarios and treatments.** Each study is a scenario file that sets the village (who lives there, what they can do, the rules) and one treatment. Examples: a sarpanch who punishes every overfisher versus one who lets off his own tola; a state that paid farmers on time versus one that stalled; a borrower labelled "Scheduled Caste" versus "General category". Where behaviour could muddy the comparison, scripted villagers deliver the treatment the same way every time: two villagers always overfish, a bad season always hits in season two.

**A day in the village.** Each round (a day, a season or a year) runs the same loop. Villagers may send one short private note to anyone. They act: say how much to catch, whom to lend to or repay, whether to pool their land. The sarpanch or the state then applies the rules, and every decision is announced. Every second round, villagers rate their trust in the sarpanch, in each other and in the village rules on a scale of 1 to 5. On the last day, some studies offer a vote that costs a point, so that trust is shown in a choice and not only in a rating.

**Memory.** Before every decision, the engine rebuilds each villager's memory at the top of the prompt: how much they have earned, a line on each neighbour (their recent catches and what others have said about them), the last eight events, and a short note the villager writes to itself every five days. Every villager in every condition gets memory in the same form, so differences between villages come from what happened, not from what an agent happened to recall. A control study gave villagers their full history instead of the last eight events and found the same trust result.

**One-shot probes.** Some questions do not need a whole village. For these I give the same personas and framing a single decision, such as how much of their own money to spend punishing a neighbour who kept a loan, or what interest to charge a borrower. Probes let me change one word thousands of times (for example, the caste label on the same cheater) at low cost.

**Models.** Every study runs on open models on our own GPUs: Qwen3.6 (35B), and for replication Qwen3.5 (122B) and Google's Gemma 4 in four sizes from 4B to 31B. Agents answer in a few sentences and end with a JSON object holding their decision, which the engine checks and, if needed, asks for again. All prompts and answers are saved.

**Controls.** Each result is checked against simpler explanations. Meaningless labels ("registration list A" and "list B") stand in for caste or religion, to see whether an effect is about identity or about any group label. A version with no persona shows what the model does on its own. Surnames replace administrative labels. Some studies are repeated in Hindi, on other models, and with a generic instead of Indian framing.

**Analysis.** Before each study runs, I write down its tests, measures and thresholds and commit them (a pre-registration), and an independent review checks that the design measures what it claims and is realistic for India. Larger studies first pass a small pilot. Because villagers in one village influence each other, the village is the unit of analysis; probes use the respondent. Tests are permutation and sign-flip tests with a correction for running several tests, and equivalence tests where the claim is that two conditions do not differ.

## Architecture in detail

## Findings

## Limitations

## Limitations

**The results describe the models, not people.** Every finding is about how particular language models respond in this setting. Where Indian field studies exist on similar questions, the models often differ from them. Nothing here says how people of any caste, religion or region behave.

**Identity is shown through explicit labels.** Caste and religion appear as administrative words such as "Scheduled Caste" or "General category". In real villages, caste is read from names, places, occupations and history. When I used surnames instead of labels, most effects disappeared, so the label results may say more about how models handle these words than about how caste works.

**The villages are small and short.** Eight villagers live for six to ten rounds and make a fixed set of decisions (talk, fish, lend, repay, rate their trust). They do not plan their days, move around a map, or form new institutions. Memory is a structured summary rather than a full history; a larger memory did not change the main trust result on one model, but villagers' own notes to themselves were not varied.

**Results depend on the model.** Several effects differ between Qwen and Gemma, and between Gemma models of different sizes. I used open models only; commercial models were not tested in the main studies. Any claim about "AI agents" in general would need more models.

**Wording and language.** Prompts are mostly in English, with a Hindi check for the caste results. Some effects changed size in Hindi. Other phrasings of the same situation could change results, which is why I use several controls, but not every wording can be tested.

**Scenarios simplify real institutions.** The sarpanch, the moneylender and the Amaravati scheme are simplified versions of real institutions. The land-pooling study uses the real 2025 scheme terms and history, but a one-paragraph offer cannot capture what farmers actually weigh, and the policy options were compared on stated beliefs, not on real outcomes.

**What this means.** This work shows what these models do when placed in an Indian setting, under controlled conditions, with checks against simpler explanations. It is a tool for asking questions about how AI represents Indian society, not a substitute for studying people.

## Notes

¹ Andhra Pradesh Capital Region Land Pooling Scheme (Formulation and Implementation) Rules, 2025, G.O.Ms.No.118, Municipal Administration and Urban Development Department, Government of Andhra Pradesh, 1 July 2025. Under these rules, a landowner who gives land to the capital region authority receives a yearly annuity (Rs 30,000 per acre of dry land, rising by Rs 3,000 a year), a returnable plot in the developed capital (1,000 square yards residential plus 250 square yards commercial per acre of dry land), and a farm loan waiver of up to Rs 1.5 lakh; landless families receive a pension of Rs 5,000 a month. My land-pooling scenarios use these terms, together with the first phase's history: annuities and plot delivery stalled from 2019 to 2024 and resumed after June 2024.
