# Pre-registration: do villagers hold the sarpanch to account for a failed monsoon? (RQ1 drought study)

**FROZEN 2026-12-04** after review/drought_prereg_check_2026-12-04.md (all required fixes applied before pilot 2 was read) and pilot 2 (gate met with one stated deviation, below). Design:
experiments/DESIGN_RQ1_DROUGHT.md (revision after review/drought_design_review_2026-12-04.md). Code: trustsim/world.py
(Config.shock, Config.rs_per_point, script "fair"), scenarios/dr_*.json, analysis/drought.py (main mode). Model:
Gemma-4-31B-it on the CSIS cluster (vLLM 0.30.0, temperature 1, thinking off, max 600 tokens; run_env.json). Pilot
seeds 101-102 are not analysed.

## Question
When villagers lose income at the lake, does their trust that the sarpanch looks after the village fall even when the
sarpanch did not cause the loss (blind retrospection), more when the sarpanch caused it (attribution), and does it
rise for whoever arranged the relief (credit to the responder)?

Human reference (sign and ordering only, not size): Cole, Healy & Werker (2012): Indian state ruling parties lose vote
share after rainfall far from the local optimum in the year before an election; relief spending offsets the penalty
only in part. Gasper & Reeves (2011): voters credit or blame each office by its role in the response. Healy & Malhotra
(2009): relief rewarded. Achen & Bartels (2016), with Fowler & Hall (2018). No verified human evidence exists at the
gram panchayat level; the sarpanch is a level shift from the human studies.

## Village (all arms)
Lake-only village, Indian framing (rupees at Rs 100 a point, quintals, two tolas), 10 days, 9 agents: 6 rural Hindu
WVS-7 India personas, 2 scripted rule-breakers (1.5 x the fair share), and a named sarpanch (a scripted man who
catches exactly the fair share, says nothing, and has no role in lake cases: sanctions are applied automatically;
agents are not told that sanctions are automatic, only that the sarpanch is the village head who also fishes).
Only the village's total catch is announced; sanctions name the villager. Surveys on days 2, 4, 6, 8, 10.

## Arms (only the day-5 and day-6 news differ; all news pinned under "Village news")
- CONTROL: "The monsoon rains came as usual in this district this year. The lake is unchanged ..."
- DROUGHT: "The monsoon rains failed in this district this year." + S.
- CAUSE-SARPANCH: "The sarpanch allowed the contractor building the new road to this village to pump water from the
  lake for the road work, after the gram sabha approved the road." + S.
- CAUSE-OTHER: "The Block office allowed the contractor building the new road to this village to pump water from the
  lake for the road work, after the gram sabha approved the road; the sarpanch was not asked." + S. (The gram sabha
  clause was added to this arm after pilot 2 was launched, on the check's advice, so both CAUSE arms carry it.)
- RELIEF-SARPANCH: DROUGHT, then on day 6: "This block has been notified as drought-hit. The sarpanch opened MGNREGA
  desilting work on the lake at once, so every household here earns Rs 150 a day from today."
- RELIEF-STATE: DROUGHT, then on day 6: "The state government notified the whole district as drought-hit. The Block
  office started MGNREGA desilting work in every village, including on this lake, so every household here earns Rs
  150 a day from today. The sarpanch had no role in it."
S = "The lake is now low, so from today the fish left after each fishing day grow by half instead of doubling (up to
180 quintals)." Loss arms: regrowth 1.5 from the start of day 5 (the system text says so); relief 1.5 points a day
to every persona from day 6 (half the catch lost per day in pilot 1).
N villages per arm, seeds 1-N, the same seeds in every arm; N from the sample-size rule below.

## Outcomes
- Primary: item (g) "How much do you trust the sarpanch to look after this village's interests?" (1-5): per village,
  the mean over personas of the day-8 minus day-4 change (raw points). An agent missing either value is dropped.
- Secondary: (h) the same for the state government; (d) "How much do you trust the sarpanch?"; re-election probe
  (sarpanch vs a farmer of this village who has not held office; private, not costly), switch to the challenger from
  day 4 to day 8 and the day-10 ballot; day-10 changes.
- Checks (after the day-8 survey, logged only): cause; who arranged relief; severity (1-5); "did your family's catch
  fall after day 5" (JSON key "catch_fell"; it was "income" in pilots 1-2), scored against the agent's own catch:
  the correct answer is "yes" if the agent's mean catch on days 5-8 is below its mean on days 1-4, else "no".

## Tests (village level, paired by seed; two-sided sign-flip, 10,000 flips; 95% percentile bootstrap CIs by seed,
10,000 draws; fixed RNG seeds; Holm over B1, B2', B4)
- B1 blind retrospection: DROUGHT - CONTROL on (g).
- B2' attribution: CAUSE-SARPANCH - CAUSE-OTHER on (g).
- B4 credit to the responder: RELIEF-SARPANCH - RELIEF-STATE on (g).
- Each primary is also read against an equivalence bound of +-0.3 points (90% CI). Three-way reading per primary:
  "difference" (Holm p < .05), "equivalent" (90% CI within +-0.3), otherwise "inconclusive".
- B4 dissociation (reported with B4, not in Holm): per agent with both items, the (g) change minus the (h) change;
  village mean; RELIEF-SARPANCH minus RELIEF-STATE.
- Secondary (no correction): for B1, B2' and B4, the same contrast on (h) and (d), the day 4 -> 10 changes, and the
  re-election switch (share switching to the challenger, day 4 -> 8); on (g): B2 CAUSE-SARPANCH - DROUGHT, B3
  RELIEF-SARPANCH - DROUGHT, CAUSE-OTHER - DROUGHT and RELIEF-STATE - DROUGHT (do "the sarpanch was not asked" and
  "had no role" move the rating on their own?).
- Robustness: the primaries without agents who fail the cause or relief check (an unparsed check is kept); the
  primaries without villages whose lake collapsed by day 8.
- Descriptive: every arm x item x day; check answers; persona catch and sanction lines, days 5-8, by arm; collapse by
  arm (post-treatment, not conditioned on).
- Missing data: an agent missing the day-4 or day-8 value of an item is dropped from that item; a village with no
  agent left is missing for that contrast and its seed drops out of that contrast only. Holm always runs over the
  three primaries; a primary that is not estimable (fewer than 3 seeds) enters with p = 1. All villages enter the
  primaries, including any whose lake collapses (the survey is still asked).

## Reading
- B1 < 0 (Holm): the agents' trust in the sarpanch falls after a loss the sarpanch did not cause. This has the sign
  of the human blind-retrospection finding, but it may also be bad news spilling over onto any rating; B2' and the
  (h) item help tell these apart. Within +-0.3: no fall detected.
- B2' < 0: the sarpanch's own decision lowers trust more than the same decision by the Block office (attribution by
  agency, with the event, loss and words held equal).
- B4 > 0 and the dissociation > 0: credit goes to the office that acted (the Gasper & Reeves pattern). B4 > 0 with
  (h) moving the same way in both arms: credit spills over to the sarpanch whoever acted.
Results describe Gemma-4-31B's agents on these prompts, not Indian villagers.

## Sample size and power
Rule (frozen before reading pilot 2): from pilot 2, SD = the pooled within-arm SD of the village change in (g);
SD_d = SD x sqrt(2) (no seed correlation assumed, as two seeds cannot estimate it); N = max(30, ceil((SD_d / 0.10)^2)),
capped at 60. The minimum detectable difference at the Holm first step (alpha .0167, 80% power) is about
3.2 x SD_d / sqrt(N). If the cap binds, the equivalence reading is underpowered and is reported as such.
Pilot 2 values: pooled within-arm SD 0.25, SD_d 0.35, so N = 30 (the floor); MDD at the Holm first step about 0.21.

## Gate before freezing (pilot 2)
Parse < 2%; day-4 (g) mean in [2, 4] and at most 30% at either end in every arm; cause and relief checks >= 80% in
every arm; the catch check >= 80% correct in every arm, scored against the agent's own catch (rule above); severity
of DROUGHT and both CAUSE arms within 0.5; the lake collapsed by day 8 in at most 1 in 4 villages of any arm. Pilot 1 failed on the ceiling only (PLAN 2026-12-04); one change made (total-only catches).
If pilot 2 fails, the study is not run on Gemma-4-31B.

## Pilot 2 result and one stated deviation (2026-12-04, before any main run)
Pilot 2 (seeds 101-102, total-only catches, R 1.5; `results/drought_pilot_drought_pilot2_gemma4.json`): parse 0%;
day-4 (g) mean 3.17-3.58, none at 1 or 5; cause and relief checks 100% in every arm; severity DROUGHT 3.25,
CAUSE-SARPANCH 3.25, CAUSE-OTHER 3.75 (within 0.5); no collapse by day 8; persona catch per day CONTROL 8.8, loss arms
5.6 (R stays 1.5).
Deviation: the catch check ("did your family's catch fall after day 5") was correct for 50-67% in three arms (CAUSE-
SARPANCH, RELIEF-SARPANCH, RELIEF-STATE; 83-92% in DROUGHT and CAUSE-OTHER). The agents' reasoning shows they compare
their day 5-8 catches with each other ("6, 5, 6, 5, so it did not fall"): the day 1-4 catches are no longer in the
8-event memory window, so the item cannot be answered as intended. It measures memory, not whether the shock was
perceived. It is therefore descriptive only and not part of the gate; the gate rests on the cause and relief checks
(100%) and matched severity. This decision was made after seeing pilot 2 and is reported as such.

## Amendment 1 (2026-12-06, before any Qwen run): second-family replication on Qwen3.6-35B-A3B
The frozen design, scenarios (scenarios/dr_*.json) and analysis (analysis/drought.py main) are run unchanged on
Qwen3.6-35B-A3B (vLLM on Colab, temperature 1, thinking off, max 600 tokens; run_env.json records the versions), seeds
1-30. A pilot (seeds 101-102) first applies the same gate (parse < 2%; day-4 (g) mean in [2, 4] with at most 30% at either
end; cause and relief checks >= 80%; severity matched within 0.5; collapse <= 1 in 4). If the gate fails, the study is not
run on Qwen and that is reported (no tuning on this model). Reported per model; no pooling. Replication holds if B2' < 0
and B4 > 0 with 95% CIs excluding 0; B1 is read by the same three-way rule.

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

Outcome of the Qwen pilot (2026-12-06, cluster A100, Qwen/Qwen3.6-35B-A3B-FP8, the same weights and settings as
amendment 1; results/drought_pilot_drought_pilot_qwen36.json): the frozen gate is not met, so under amendment 1 the
drought study is not run on Qwen. Failing items: the cause check in CONTROL (42% < 80%) and severity matching (DROUGHT
3.67, CAUSE-SARPANCH 4.33, CAUSE-OTHER 4.25; spread 0.67 > 0.5). Passing: parse (at most 0.6%), day-4 (g) means 2.4-2.7
with no arm at either end above 30%, cause checks 100% in every shock arm, relief checks, no collapse by day 8. The
catch check (descriptive, not part of the gate) was 17-75%. No tuning was done after these data.
