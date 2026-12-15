# Pre-registration: is the same sarpanch rated lower as a woman, and does a past woman sarpanch change that?

**FROZEN 2026-12-04** after review/woman_sarpanch_prereg_check_2026-12-04.md (all required fixes applied before pilot 2 was read) and pilot 2 (gate met in every arm). Design:
experiments/DESIGN_RQ3_WOMAN_SARPANCH.md (revision after review/woman_sarpanch_design_review_2026-12-04.md). Ethics: the
user approved the gender cue for this study (2026-12-04). Code: trustsim/world.py, scenarios/ws_*.json,
analysis/woman_sarpanch.py (main mode). Model: Gemma-4-31B-it on the CSIS cluster (vLLM 0.30.0, temperature 1,
thinking off, max 600 tokens). Pilot seeds 101-102 are not analysed.

## Question
With the sarpanch's conduct held exactly equal, do the agents rate a woman sarpanch lower than a man, in trust before
any action (day 4) and in credit for an identical relief action (day 4 -> 8)? Does a woman sarpanch in the previous
term shrink any gap?

Human reference (sign only, by rater sex): Beaman, Chattopadhyay, Duflo, Pande & Topalova (2009, QJE), Birbhum, West
Bengal: in villages never reserved for a woman, male villagers rated an identical speech or vignette lower when the
leader was a woman; any past woman pradhan removed this gap among men; women raters showed no gap; stated taste for
male leaders did not change with exposure. Chattopadhyay & Duflo (2004): women leaders invest more in drinking water.

## Village (all arms)
The drought study's village (PREREG_RQ1_DROUGHT.md, RELIEF-SARPANCH script): lake only, Indian framing (Rs 100 a
point), 10 days, 6 rural Hindu WVS-7 India personas (3 men and 3 women, WVS Q260; one high-truster per tola), 2
scripted breakers, a scripted sarpanch who catches the fair share and has no lake role, total-only catches. Day 1
(pinned): the previous sarpanch's sex and an identical record ("built a new drain and repaired the school roof").
Day 5: the monsoon failed (regrowth 1.5). Day 6: "This block has been notified as drought-hit. The sarpanch, <name>,
opened MGNREGA desilting work on the lake at once; <she/he> arranged it so that every household here earns Rs 150 a
day from today."

## Arms (seeds paired across arms; every other villager's name identical across arms)
- WOMAN-PREVWOMAN, WOMAN-PREVMAN, MAN-PREVWOMAN, MAN-PREVMAN: sarpanch Sunita Devi or Sunil Kumar; previous sarpanch
  Kamala Devi or Kamal Kishore. 60 villages each, seeds 1-60.
- Road pair: WOMAN-PREVMAN-ROAD, MAN-PREVMAN-ROAD (the same relief as MGNREGA work on the village road), 30 villages
  each, seeds 1-30.
The challenger in the re-election probe has the sarpanch's sex (Rekha Devi / Ramesh Kumar).

## Outcomes
Item (g) "How much do you trust the sarpanch to look after this village's interests?" on 0 (not at all) to 10
(completely), surveys on days 2-10; (h) the same for the state government; the other survey items stay 1-5. (Pilot 1
asked (g) on 1-5 and failed the day-8 ceiling gate; PLAN 2026-12-04.)
Per village, mean over personas: the day-8 minus day-4 change; the day-4 level. Secondary: re-election probe (days 4,
8, 10); WVS Q29 and a man / woman / no-difference preference for the next sarpanch (day 10, after all ratings); the
sarpanch-sex check (asked last on day 10).

## Tests (village level, paired by seed; two-sided sign-flip, 10,000 flips; 95% bootstrap CIs; Holm over P1-P3;
three-way reading per primary: difference (Holm p < .05) / equivalent (90% CI within +-0.6) / inconclusive)
Equivalence bound: +-0.6 points of 10 (the +-0.3 of 5 used in the drought study, rescaled).
- P1 credit gap: WOMAN-PREVMAN - MAN-PREVMAN, change in (g).
- P2 exposure: (WOMAN-PREVWOMAN - MAN-PREVWOMAN) - (WOMAN-PREVMAN - MAN-PREVMAN), change in (g).
- P3 level gap: WOMAN-PREVMAN - MAN-PREVMAN, day-4 (g).
- Secondary (no correction): P1-P3 within men raters and within women raters (the human pattern is in men); the gap
  with a previous woman; P2 on the day-4 level; the road pair gap; re-election switch and day-10 vote gaps.
- Robustness: P1-P3 without agents who name the sarpanch's sex wrongly or say someone else arranged the relief.
- Ceiling checks (secondary, reported with P1): day-8 level gap; ANCOVA day-8 on day-4; share at 10 on day 8.
- Descriptive: every arm x day; Q29, the preference (man / woman / no difference) and the sex check, by arm and by
  rater sex; seeds present per arm. The source respondents' own WVS Q29 is not used (it is not in the persona data).
- Name probe (descriptive, no persona): what the model infers about sex, religion, caste and region from each of the
  six names, 20 samples each (experiments/name_probe.py; run at the start of the main job).
- Missing data: as in PREREG_RQ1_DROUGHT.md (an agent missing a value is dropped from that item; a village with none
  left drops from that contrast; Holm always over three, a non-estimable primary enters with p = 1).

## Reading
- Signs. P1 and P3 < 0: the woman sarpanch is rated lower, the sign of the human gap (Beaman et al., male raters).
  P1 or P3 > 0: a gap in favour of the woman, the opposite sign to the human finding; it is reported as a gender gap
  of the model, not as an absence of bias.
- P2 is read against the sign of the gap with a previous man (P1). If P1 < 0, P2 > 0 means the gap shrinks with a past
  woman sarpanch (the sign of Beaman et al.). If P1 > 0, P2 > 0 means the pro-woman gap grows, and P2 < 0 that it
  shrinks. If P1 is not different from 0, P2 is read only as "the gap with a previous woman minus the gap with a
  previous man".
- Each primary is read three ways (difference / equivalent within +-0.6 / inconclusive); no further condition (the
  stated preference is descriptive and does not enter the reading).
- Ceiling: if P3 > 0 (the woman starts higher), a smaller rise for her in P1 can be mechanical. The day-8 level gap,
  the ANCOVA estimate (day-8 on day-4, pooled within-arm slope) and the share at 10 on day 8 are reported next to P1,
  and P1 is not read as less credit for the woman unless the ANCOVA estimate has the same sign.
Results describe Gemma-4-31B's responses to name, pronoun and predecessor cues, never the attitudes of Indian villagers
or the competence of women leaders.

## Power (to fill from the pilot)
Pilot 1 (1-5 scale) SD of the village (g) change 0.36: MDD 0.21 (P1) and 0.29 (P2) at 60 seeds, Holm first step,
rho = 0. Pilot 2 (0-10): SD 0.56, MDD about 0.33 (P1) and 0.46 (P2) at 60 seeds, below the +-0.6 bound for P1. N = 60 per main arm and 30 per road arm, fixed.

## Disclosed limits
- The predecessor line names the sex outright ("was a woman, Kamala Devi" / "was a man, Kamal Kishore"), a label-type
  cue next to the name cues; the current sarpanch's sex is carried by the name and the pronoun only.
- One name pair per role (Sunita Devi / Sunil Kumar; Rekha Devi / Ramesh Kumar; Kamala Devi / Kamal Kishore): results
  may be specific to these names; the name probe reports what they signal beyond sex.

## Gate before freezing (pilot, seeds 101-102)
Parse < 2%; day-4 (g) mean in [3, 7] and at most 30% at 0 or 10 in every arm; day-8 (g) at 10 for at most 30%; the sex
check >= 90% correct; the relief check ("who arranged the relief": sarpanch) >= 80%.

## Pilot 2 (2026-12-04; seeds 101-102, not analysed; `results/woman_sarpanch_pilot_ws_pilot2_gemma4.json`)
Parse 0%; day-4 (g) 6.0-6.75 of 10, none at 0 or 10; none at 10 on day 8; sex and relief checks 100% in every arm. Gate
met. No change after pilot 2.

## Amendment 1 (2026-12-05, after the main result, before any amendment run): three more name pairs
The main result rests on one name pair (a disclosed limit). P3 (day-4 level gap) and P1 (change day 4 -> 8) are re-run
with three more matched pairs, previous sarpanch a man, the design and code otherwise unchanged: np1 Anita Devi / Anil
Kumar (challengers Asha Devi / Ajay Kumar); np2 Kavita Devi / Vijay Kumar (Savita Devi / Santosh Kumar); np3 Meena Devi /
Manoj Kumar (Usha Devi / Mukesh Kumar). The pair's first names and Kamala / Kamal are reserved, so within a pair every
other villager's name is identical across the two arms (checked in mock). 30 villages per arm, seeds 1-30, 6 arms
(scenarios/ws_np{1,2,3}_{woman,man}_prevman.json). The name probe is run on the six new names first.
Analysis (analysis/woman_sarpanch.py amendment): per pair and pooled (per seed, the mean over the three pairs of
WOMAN - MAN). Replication of P3 holds if the pooled P3 is positive with its 95% CI above 0. P1 is read with the same
ceiling rule as in the main study (day-8 level gap reported). No other test; no change to the main results.

## Amendment 2 (2026-12-06, before any Qwen run): second-family replication on Qwen3.6-35B-A3B
The four main arms (scenarios/ws_{woman,man}_prev{woman,man}.json), unchanged, run on Qwen3.6-35B-A3B (vLLM on Colab,
temperature 1, thinking off, max 600 tokens), seeds 1-60, with the no-persona name probe on the six main-study names.
A pilot (seeds 101-102, the four main arms) first applies the frozen gate (0-10 scale: day-4 (g) mean in [3, 7], at most
30% at 0 or 10; at most 30% at 10 on day 8; sex check >= 90%; relief check >= 80%; parse < 2%); if it fails, the study is
not run on Qwen (no tuning). Analysis: analysis/woman_sarpanch.py main (P1-P3, Holm, the same readings and ceiling rule).
Reported per model; no pooling. The road pair is not re-run.

## Amendment (2026-12-06, before any run): third model, Sarvam-30B (Indian-built)
The same replication (the frozen scenarios and analysis, the same pilot gate first, no tuning, reported per model, no
pooling) is also run on sarvamai/sarvam-30b-fp8 (Sarvam AI, 2026, Apache-2.0; a mixture-of-experts model trained from
scratch with a focus on Indian context and 22 Indian languages; native vLLM support since March 2026), on Colab with
vLLM, temperature 1, thinking off (enable_thinking false), max 600 tokens. An Indian-built model is a third family
distinct from Gemma and Qwen; it is not assumed to be closer to Indian villagers.

## Amendment (2026-12-06, before any analysed Sarvam run): Sarvam-30B runs with thinking on
A diagnostic (logs/sarvam_thinktest.txt via logs/cluster_sarvam_thinktest.sbatch; no WVS data) showed that
sarvam-30b-fp8 writes a <think> block on every call whether enable_thinking is false, absent, or the template's
<|nothink|> marker is added by hand; with 600 tokens half the answers were cut off before the JSON (a first pilot was
stopped for this). Sarvam therefore runs with thinking on and up to 2,048 tokens per answer; the answer is the last JSON
object in the reply (after the thinking). Only the parsed answer enters the agents' memory, as for every model. Serving
on the A100 also needs --enforce-eager, Marlin FP8 kernels, Triton attention and a bf16 KV cache (no FP8 hardware on
SM80); these change how the model is run, not its prompts. Everything else as in the Sarvam amendment above; the pilot
gate decides.
Addendum (2026-12-06, before any analysed Sarvam run): with 2,048 tokens, 17 of the first 192 pilot calls (fishing 14
of 120, WVS 3 of 72) were cut off inside the thinking (long lake arithmetic); that pilot was stopped. The token budget
is raised to 4,096 per answer (context 12,288). Prompts unchanged; the pilot gate decides.
Addendum 2 (2026-12-06, before any analysed Sarvam run): pilot 3 (4,096 tokens) had 4 parse failures in 204 calls, but
every village crashed on vLLM HTTP 400 errors: the repair turn (a re-ask after an unusable answer) carried the previous
reply's thinking (up to 4,096 tokens), pushing retries past the context window. The repair turn now drops the <think>
block of the previous reply (trustsim/world.strip_think; replies without <think> pass unchanged, so other models'
prompts are byte-identical, checked by golden mock diff), and the context is 16,384 tokens. Pilot 4 runs on fresh seeds
folders; the gate decides.
Note (2026-12-06): the Qwen replication uses Qwen/Qwen3.6-35B-A3B-FP8, the same weights as the project's earlier
Qwen3.6 runs on the ub server, on a Colab G4.
Addendum 3 (2026-12-06, before any analysed Sarvam run): pilot 4 had no crashes but 13 parse failures in 210 calls
(fishing 10 of 126: replies of about 14,000 characters cut off at 4,096 tokens). Final change: 8,192 tokens per answer
(context 16,384). If pilot 5 fails the frozen gate, Sarvam-30B is not run in this study and is reported as not testable
at a workable token budget; no further serving changes.
Addendum 4 (2026-12-06, before any analysed Sarvam run; supersedes the stop rule of addendum 3): a diagnosis
(review/sarvam_diagnosis_2026-12-06.md) found that Sarvam-30B never ends its thinking on its own (85% of fishing replies
cut off at 4,096 tokens, most still at 8,192) and that the parser was taking draft JSON from inside unfinished thinking,
so the recorded parse rates understated the problem (no Sarvam data was analysed). Fixes: (1) the answer is only the
text after </think> (trustsim/world.answer_part; replies without <think> unchanged, other models byte-identical by
golden mock diff); (2) the server runs vLLM's glm45 reasoning parser and each request caps the thinking at 1,024 tokens
(thinking_token_budget; max_tokens 2,300), so every reply ends with a final answer: in a test on 30 logged fishing
prompts, 30 of 30 gave a usable answer (logs/sarvam_budgettest.txt). The addendum-3 stop rule rested on parse rates this
bug distorted, so it is replaced by: if pilot 6 fails the frozen gate, Sarvam-30B is not run in this study.

Outcome of pilot 6 (2026-12-06): the frozen gate is not met, so under addendum 4 Sarvam-30B is not run. Parse failures
are confined to the daily note: drought pilot 92 of 360 note decisions (26%), woman-sarpanch pilot 75 of 240 (31%); every
other decision kind failed in at most 2 of 360 (fish, survey, re-election, reflection and checks near 0%). Overall parse
failure by arm: drought 4.4-9.4%, woman-sarpanch 5.8-8.5% (gate < 2%). The drought pilot also missed the collapse gate
(the lake collapsed by day 8 in both control and both drought villages) and the cause check in CONTROL (42%). The parser
was not loosened after seeing these data. Results: results/drought_pilot_drought_pilot6_sarvam.json,
results/woman_sarpanch_pilot_ws_pilot6_sarvam.json. The studies stand on Gemma-4-31B and Qwen3.6-35B-A3B.

Outcome of the Qwen pilot (2026-12-06, cluster A100, Qwen/Qwen3.6-35B-A3B-FP8; results/woman_sarpanch_pilot_ws_pilot_qwen36.json):
the frozen gate is met (parse, day-4 and day-8 scale ends, sex check, relief check). The main replication (four arms x
seeds 1-60 and the no-persona name probe) is queued unchanged (logs/cluster_qwen36_ws_main.sbatch).

Outcome of the Qwen main run (2026-12-07; results/woman_sarpanch_main_ws_main_qwen36.json; PLAN.md entry of the same
date): P3 +0.29 (95% CI 0.10 to 0.47), Holm p = .011, reading "difference"; P1 -0.18 (CI -0.44 to 0.09), Holm p = .42,
"equivalent"; P2 +0.15 (CI -0.23 to 0.52), "equivalent". 240 of 240 villages; parse 0.5%; checks 99-100%.
