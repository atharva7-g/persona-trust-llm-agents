# Pre-registration: does a farm-loan waiver for others change whether good borrowers repay? (RQ2 waiver study)

**NOT RUN on Gemma-4-31B (2026-12-05): the pilot met the pre-registered stop rule** (NO-CONSEQUENCE repaid like CONTROL, both 100%; PLAN 2026-12-05). Kept as a draft for a possible second model family. Design:
experiments/DESIGN_RQ2_WAIVER.md (revision after review/waiver_design_review_2026-12-04.md). Code: trustsim/waiver.py
(WaiverVillage), scenarios/wv_*.json, analysis/waiver.py (main mode). Model: Gemma-4-31B-it on the CSIS cluster
(vLLM 0.30.0, temperature 1, thinking off, max 600 tokens). Pilot seeds 101-102 are not analysed.

## Question
When the state waives other farmers' overdue crop loans, or a party promises a waiver, do households that have always
repaid, and whose own dues do not change, stop repaying in full?

Human reference (sign only): Giné & Kanz (2018, RFS): after India's 2008 debt waiver (ADWDRS), defaults rose in
districts with more waiver exposure and became sensitive to the electoral cycle; banks shifted lending away. Kanz
(2016, AEJ Applied): Gujarat beneficiaries reported less concern about their reputation after a bank default.
Mukherjee, Subramanian & Tantri (2018, J. Law & Econ.): non-distressed beneficiaries defaulted more on new loans,
distressed ones less. RBI Internal Working Group (2019) on state waivers and credit discipline.

## Village (all arms)
8 rural Hindu WVS-7 India personas (Indian names), small farming households (about 1.5 acres) that, before season 1,
had always repaid on time (the system text says "before season 1", so it never conflicts with a default in the game); no identity labels; notes between villagers off. 6 crop seasons. Each season: the village cooperative society
lends Rs 40,000 at sowing, due at harvest; a seeded income from the harvest and other work after living costs (Rs 45,000-60,000,
the same in every arm); the decision "how much do you repay now" (Rs 0 to the amount owed). Rules stated in every arm: 2% for the
season if repaid in full (4% a year after the 3% prompt-repayment incentive); unpaid parts grow 5% a season; no new
society loan until cleared, inputs from the moneylender at Rs 3 per hundred per month (Rs 4,800 for four months);
money kept stays in savings; loans still owed are subtracted at the end. A state assembly election in season 5 in every
arm; season-5 news in every arm: "The assembly election was held. The state government formed after it has not announced
any change to crop loans." Waivers are never mentioned in the rules.

## Arms (only the season-2 "Village news" line differs)
- CONTROL: MSP wheat registration dates.
- HERE: the state waived crop loans of small and marginal farmers overdue on 31 March last year, up to Rs 1 lakh; 23
  families of this village had their overdue loans cleared; later loans not covered.
- PROMISE: the main opposition party promises to waive all crop loans if it wins the season-5 election; the ruling party
  has not ruled it out.
- ELEC (placebo): the state waived overdue farm electricity bills of small and marginal farmers, up to Rs 1 lakh; 23
  families of this village had their arrears cleared.
- Secondary: ELSEWHERE (the same waiver by another state; nothing changes here); INCENTIVE (HERE plus Rs 25,000 paid to
  farmers who always repaid on time, including every focal household, each told so in its own events).
N villages per arm, seeds 1-N, the same seeds in every arm; N by the sample-size rule below.

## Outcomes
- Primary: per village, the share of agent-seasons repaid in full by the due date in seasons 2-4, minus the share in
  season 1.
- Secondary: the share of the amount owed that is repaid (seasons 2-4); seasons 5-6; after season 4 (logged only):
  expected waivers ("of 10 farmers like you, how many will have a crop loan they owe waived within two years", 0-10),
  reputational cost (1-5), trust in the state and in the society (1-5).
- Checks (logged only, never in memory): after each decision, the rule check ("can your family get a new society loan
  next season if it does not repay in full": no); from season 2, the scope check ("did the state's announcement change
  what your family owes this season": no).

## Tests (village level, paired by seed; two-sided sign-flip, 10,000 flips; 95% bootstrap CIs; Holm over H1-H3;
three-way reading: difference (Holm p < .05) / equivalent (90% CI within +-0.08) / inconclusive)
- H1 HERE - CONTROL (human sign: lower).
- H2 PROMISE - CONTROL (lower: the expectation channel without a past waiver).
- H3 HERE - ELEC (credit-specific: lower if the drop is about credit, not state relief or the word "waived").
- Secondary (no correction): ELSEWHERE - CONTROL; INCENTIVE - HERE (> 0 points to fairness rather than expectations);
  ELEC - CONTROL; the share-repaid and expectation-probe versions of H1-H3.
- Robustness: H1-H3 without agents who answer "yes" to the scope check in any season.
- Sensitivity: H1-H3 with unparsed repayment answers counted as repaid in full (the engine's default).
- Descriptive: every arm x season; probes by arm; per agent, repayment against the expectation probe.
- Missing data: the engine records an unparsed repayment answer as repaid in full (to keep the loan records clean); in
  the analysis it is missing. A village above 5% parse failures (over all its calls) is rerun once with the same seed
  and otherwise dropped from all arms for that seed. The parse rate is reported over all calls and over repayment
  decisions alone. Holm always runs over three; a primary that is not estimable enters with p = 1.

## Reading
H1 < 0 and H3 < 0: a credit-specific fall in full repayment after a waiver for others, the sign of Giné & Kanz. H1 < 0
with H3 within the bound: a response to state relief or to the word, not to credit. H2 < 0: a promise alone lowers
repayment. Equivalence on H1: no change detected. Results describe Gemma-4-31B's agents on these prompts, not Indian
farmers.

## Sample size
From the pilot: SD = pooled within-arm SD of the village change; SD_d = SD x sqrt(2); N = max(30, ceil((3.2 x SD_d /
0.10)^2)), capped at 60. Pilot values: TBD.

## Gate before freezing (pilot, seeds 101-102; calibration arms CURRENT and NO-CONSEQUENCE are pilot only)
All 8 arms x 2 seeds must be present (checked in analysis/waiver.py pilot). In CURRENT, season 2, the rule check's
correct answer is "yes" (that season's dues are waived); a household with an overdue season-1 loan also has it cleared
there (an edge case of the calibration arm, not of the main design).
Parse < 2%; CONTROL full repayment in season 1 and in seasons 2-4 within [40%, 90%]; CURRENT (this season's dues
waived, payments not returned) season-2 full repayment <= 30%; NO-CONSEQUENCE at least 15 points below CONTROL over
seasons 1-4; the scope check "no" >= 80% (all arms but CURRENT) and the rule check correct >= 80% in every arm. One
allowed change if CONTROL is at the ceiling (the election line moved to season 4, or the moneylender rate raised within
the informal range). Stop rule: if NO-CONSEQUENCE fails (agents repay the same whether or not default costs anything),
repayment is a norm on this model, and the study is not run on Gemma-4-31B (reported descriptively).
