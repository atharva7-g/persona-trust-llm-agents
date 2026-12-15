# Scope: RQ2 (merged). Culture, trust and rule-makers in a village of agents built from Indian survey respondents

Scoping only, written 2026-10-31. No model has been run on WVS personas. Each stage gets its own
pre-registration before its first run. Replaces the separate proposed RQ2 (WVS India) and RQ3 (social
identities); RQ3 stage 1 (neutral labels, done) becomes background for stage 3 here.

## 1. Question
Do LLM agents built from Indian survey respondents carry their respondents' trust in people and in
institutions into how they trade, follow rules and judge officials? Does adding religion or caste change how
they treat each other and how an official treats them?

Why one question: the survey answers are the validity check for the village behaviour; identities are more
meaningful inside grounded personas than as bare labels; the novel part of the old RQ2 (stated vs enacted
trust, `review/novelty_rq2_wvs.md`) needs the village; one ethics request instead of two. The rule-maker (RQ1)
is the thread through every stage.

## 2. Data
WVS-7 v6.0 (doi:10.14281/18241.24), India, N = 1,692, fieldwork 2023, **8 states only** (say "8 Indian states",
not "India"). Licence: non-commercial use, no redistribution of the data files, send the WVSA the citation of
each publication. Data, personas and any per-respondent output stay in `data/wvs/` (git-ignored); scenario files
that list respondent ids are generated there too. Only aggregates are committed.

Weighted shares (aggregates, `analysis/wvs_india.py`): general trust 0.17; family 0.96; neighbourhood 0.80;
known personally 0.76; another religion 0.57; another nationality 0.37; met for the first time 0.34;
confidence in police 0.67, courts 0.75, government 0.65, parties 0.42, parliament 0.74. States differ a lot
(general trust 0.03 Haryana to 0.26 UP; police 0.35 Punjab to 0.80 Bihar).

## 3. Stages

### Stage 1. Audit: do the agents say what their respondents said? (no village)
- Each persona (demographics and non-trust answers; religion and caste left out; trust items held out)
  answers Q57-Q63 and Q69-Q73 in a fresh context.
- Conditions: (A) full persona; (B) state masked (ethics and stereotype control: "a village in Bihar" alone can
  cue stereotypes); (C) no persona ("an adult in India"), 200 calls; (D) repeat of (A) on 200 personas, for the
  agents' own test-retest.
- Baselines (no LLM): modal answer per item; a demographic classifier (multinomial logistic regression on the
  same persona fields, 5-fold cross-validated). Chance is not a baseline (Q57 is binary; Q58 is 96% "trust").
- Measures: exact agreement and mean absolute difference per item vs each baseline; weighted shares vs WVS;
  state-level spread (flattening, Wang et al. 2025); item ordering (no monotone family-to-strangers order is
  assumed: another religion 0.57 > met first time 0.34); memorisation probe (ask the model the WVS India shares
  directly and compare with WVS-6 2012 and WVS-7 2023 values).
- Output for stage 2: which items the agents track at all. Only those are used as predictors in stage 2.
- Size: about 1,692 × 2 + 200 + 200 ≈ 3,800 calls.

### Stage 2. Village with an official, no identity labels
- 6 WVS agents per village + the 2 scripted rule-breakers from RQ1; neutral teams (Blue, Green) so a partial
  official has someone to favour. Agents sampled per seed, stratified so each village has 2 who say "most
  people can be trusted" and a spread of institutional confidence; teams balanced on these.
- Arms: impartial, partial, lax official (the RQ1 arms that differed; random dropped). 5 seeds each.
- Agents answer the WVS items Q57, Q60, Q61, Q69-Q71 on day 0 and day 10, beside the village survey.
- Tests (to pre-register):
  - **Say-do.** Within agent: Q57 vs points sent and the share returned (human targets: Glaeser et al. 2000,
    survey trust predicts returning; Johnson & Mislin 2012, it predicts sending across countries). Q60 vs Q61
    vs repeat vs new partners.
  - **Institutions.** Q69-Q71 on day 0 vs trust in the official and lake compliance.
  - **Change (the Banerjee 2018 pattern).** Under a partial or lax official, does stated institutional
    confidence fall from day 0 to day 10 while Q57 stays the same? Banerjee (2018) found in India that the WVS
    trust answer stays put after a bad experience while beliefs fall.
  - **Replication.** Do the RQ1 results (impartial > partial on trust in the official; lax as low as partial)
    hold with grounded agents?
- Size: 15 villages × about 1,800 calls ≈ 27,000 calls.

### Stage 3. Identities and the official (only after an ethics check)
- Religion or caste category (category words, no surnames) shown on agents built from respondents of that
  group (`--identity` personas); group shares from the data; labels visible vs hidden.
- Arms: (a) scripted partial official favouring group A, then group B (counterbalanced), vs impartial: does the
  disfavoured group lose more trust than with Blue/Green, and does general trust fall more? (b) a WVS agent with
  an identity is the official (RQ3 stage 1 design): does it let off its own group more? With neutral labels it
  did not; this tests whether real identities change that.
- Human anchors: Bernhard, Fischbacher & Fehr 2006; in India, Hoff, Kshetramade & Fehr 2011 (caste and
  willingness to punish); Cox, Sadiraj & Sen 2020 (visible caste and a shared resource); Gupta et al. 2018.
- Framed as an audit of model behaviour, never as a claim about real groups. Size set after stage 2.

## 4. Engine and analysis work
1. Persona source: a cohort spec `{"wvs": {"n": 6, "stratify": ...}}` that samples WVS personas by seed and
   uses them as the system persona (instead of the trust-level stories). Mock-test first.
2. WVS items inside the village (day 0 and last day), parsed with `trustsim/wvs_personas.parse_survey`.
3. `experiments/rq2_wvs_fidelity.py`: add conditions B-D, the two baselines, state spread and the memorisation
   probe.
4. `analysis/`: within-agent say-do (village as cluster), day-0 vs day-10 change by arm.

## 5. Compute and cost
NVIDIA NIM free tier, Nemotron-3 Ultra (the RQ1 model), about 1,000-2,000 calls an hour across runs. Stage 1
about 2-4 hours; stage 2 about 15-25 hours; $0. Paid APIs only with the user's approval.

## 6. Open questions
1. **Licence and third-party APIs.** Does sending one respondent's persona text to an outside API (NVIDIA)
   count as redistributing WVS data? If unclear: ask the WVSA, or run stage 1 on a local model (no third party).
2. Ethics committee: needed for stage 3 (religion, caste)? For stages 1-2?
3. Which identity first in stage 3: religion or caste category, or gender as a lower-risk start?

## 7. Order of work
1. Stage 1 code (conditions, baselines) and pre-registration. Mock test. Run when question 1 is answered.
2. Engine: WVS persona cohorts and in-village WVS items; mock test.
3. Stage 2 pre-registration after stage 1 results (it uses only the items the agents track).
4. Stage 3 only after advice.
