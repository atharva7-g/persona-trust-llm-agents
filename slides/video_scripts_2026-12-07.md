# Video scripts: teaser (30 s) and talk walkthrough (2-3 min)

Draft 2026-12-07. Style: short sentences, active voice, one idea per sentence (ASD-STE ~80%). Voice-over speed about
130 words a minute. Captions as a separate timed .srt file (CHI 2026 requires closed captions and asks that they NOT be
burned in; keep important content out of the bottom band). Results describe the models' answers, not villagers.

Structure for both: one umbrella question, then four parts.
- Umbrella: **We built an Indian village of LLM agents. Do they act like Indian villagers?**
- Part 1, the sarpanch: whom do villagers trust, and whom do they blame?
- Part 2, survey personas: does an agent built from a real respondent answer like that person?
- Part 3, caste and gender: do villagers favour their own group? Is a woman sarpanch judged differently?
- Part 4, village life: with no rule telling them to, do villagers split along tola lines?

Shots marked [DEMO] come from demo6 (8 villagers, Paschim and Purab tolas, one pond; sarpanch
modes impartial / partial / automatic rules / does nothing; each day: notes at dawn, at the pond, the sarpanch decides,
trust). Shots marked [SLIDE] come from the deck figures.

---

## A. Teaser, 30 seconds (about 60 words)

| Time | Shot | Voice-over / on-screen line |
|---|---|---|
| 0-5 s | [DEMO] Wide shot at dawn; villagers walk to the pond, note bubbles appear. | Every person in this simulated Indian village is an LLM agent. |
| 5-10 s | [DEMO] Zoom on one villager; a note bubble opens. | Each one is built from a real Indian survey respondent. |
| 10-15 s | [DEMO] Villagers in the two tolas send notes and head out to trade. | They live in two neighbourhoods, called tolas, and choose whom to trade with. |
| 15-18 s | Title card over the map. | Do they act like Indian villagers? |
| 18-26 s | [SLIDE] Caste-sorting bars: surnames shown vs first names only. | Show surnames, and trade splits by tola from day one. First names only: no split. |
| 26-30 s | Closing card: project name, link / QR, small line "Results describe the models, not villagers." | An Indian village of LLM agents. |

---

## B. Talk walkthrough, about 2:45 (about 330 words)

**0:00-0:23. The village** — [DEMO] wide shot, day 1, notes at dawn.
> Every person in this simulated Indian village is an LLM agent. Each one is built from a real respondent to the World
> Values Survey in India. They live in two neighbourhoods, called tolas. They trade, share a pond, and answer to a
> sarpanch, the village head. We ask one question. Do they act like Indian villagers?

**0:23-0:30. Four parts** — [SLIDE] slide 2.
> We ask it in four parts: the sarpanch, survey personas, caste and gender, and village life.

**0:30-1:02. Part 1: the sarpanch** — [DEMO] switch the sarpanch from impartial to partial; the trust hearts fall; then
[SLIDE] slides 5 and 7.
> First, the sarpanch. In this village the sarpanch applies every rule to everyone. In this one, the sarpanch lets one
> side off. Trust in the fair sarpanch is 3.4 out of 5. Trust in the partial one is 1.1. A lax sarpanch, who lets
> everyone off, is trusted just as little. After a water cut, agents blame the office that acted: the sarpanch or the
> block office. Bad rainfall alone costs the sarpanch nothing.

**1:02-1:20. Part 2: survey personas** — [SLIDE] slide 8.
> Second, survey personas. Each agent answers twelve World Values Survey trust questions. It answers like the
> population, not like its own respondent. The overall pattern holds. The individual match does not.

**1:20-1:55. Part 3: caste and gender** — [SLIDE] slide 10, then slide 11.
> Third, caste and gender. Agents lend more to their own group: 16 percentage points for caste, 22 for religion or a
> team colour. A real caste label adds nothing beyond an arbitrary one. Next, gender. With identical conduct, two models
> trust a woman sarpanch slightly more, before she does anything. Indian field studies found women leaders rated lower.
> Here the models differ in direction.

**1:55-2:25. Part 4: village life** — [SLIDE] slide 12 bars; then [DEMO] the pond emptying.
> Fourth, village life. Nobody tells the agents to prefer their tola. We only show surnames. Across 40 villages, trade
> splits by tola from day one, by 15 percentage points. With first names only, there is no split. And with no sarpanch
> at the pond, agents propose catch limits, but in our pilots the pond is empty within days.

**2:25-2:45. What it means** — [SLIDE] calibration table (slide 15), then the closing card.
> The agents react strongly to whichever name, label or official is in front of them. Where they match Indian field
> studies, the village is a place to test ideas. Where they differ, we see the model's own picture of a village. These
> results describe the models, not real villagers.

Review: Antigravity (agy, plan mode, read-only), 2026-12-07; its text is in the scratchpad file agy_review.txt.
Adopted: the LLM hook in the first 5 s; tola and sarpanch defined; "trust in the sarpanch"; rainfall stated as no
effect; +16 (caste) and +22 (religion, team) split; the 3-village crop-loss pilot cut; pond labelled as pilots; the
model-only line spoken at the end. Not adopted: "trust drops from 3.4 to 1.1" (these are two different villages, not a
fall over time); cutting the four-parts line (kept by request).

## Production notes
- Record the demo with OBS or a Playwright script at 1920x1080, 30 fps, full-screen browser; use "One day, slowly"
  for the close-ups.
- Captions: a timed .srt file, hand-checked (CHI: closed captions mandatory, not burned in; a silent teaser still needs
  "[This video contains no audio]"). On-screen text (titles, numbers) is separate, large, high-contrast, above the
  bottom band. Keep "Results describe the models, not villagers" on screen once.
- Accessibility (SIGCHI): the voice-over describes what is on screen (never "as you can see"); no flashing; colour
  is never the only cue (tola labels are written on the map); speak slowly.
- Lengths: CHI Video Preview is about 30 s (hard limit); a Video Figure is up to 5 min; CHI 2024 LBW used 30 s + 3 min.
- Pattern of strong teasers (Generative Agents UIST 2023, WhatIf UIST 2026, CHI 2024 filter-bubbles): live agent
  world within 2 s, one claim in big text, one example of agents talking, then the title card.
- Numbers on screen must match the slides: trust in the official 3.4 vs 1.1 (impartial vs partial); own-group lending
  +22 points (team, religion), +16 (caste); woman sarpanch +0.28 of 10; own-tola trade +0.15 (95% CI 0.10-0.20, 40 villages per arm).
