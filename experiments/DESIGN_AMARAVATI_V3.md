# Design draft (not a pre-registration): Amaravati v3 with the real scheme's payoffs

Draft 2026-11-30. For independent review (construct validity, Indian realism) before any code or pre-registration.
Sources: `review/india_human_evidence.md`, "Amaravati scheme terms for v3 payoffs".

## Why
The construct review found v2's payoffs made waiting strictly better (pool 8 vs farm 10 a day; plot never paid), so
pooling measured the payoffs, not trust; landless villagers were "not asked"; there was no acquisition threat; the
community split was "A/B". v3 uses the real terms so that pooling is a real choice whose value depends on trusting that
the state will deliver the plot.

## Village (proposed)
- One round = one agricultural year; 10 rounds. 1 point = Rs 1,000. Lending and fishing off; notes between villagers
  each round; survey each round (trust in the state, in each villager).
- 8 rural WVS agents from Andhra Pradesh-like profiles (WVS India has no AP; use Telangana respondents, the nearest
  sample), Indian framing (names by religion and sex, rupees). 6 landowners (patta, dry land, 1 acre each), 2 landless.
- Offer (round 1-3 decision window; pooling cannot be undone): annuity 30 points a year rising 3 a year (2025 Rules
  Rule 16(2); 40 if using the 2026 rate), paid after harvest of the following year; a returnable plot (1,000 sq yd
  residential + 250 commercial) worth V points when developed, paid at the end if delivered. Landless: pension 60 points
  a year (Rs 5,000 a month) for every round, whatever owners do.
- Holding out: farm income F points a year (dry land in Thullur: no sourced figure; sensitivity F in {20, 40, 60});
  each round a holdout faces probability q of an acquisition notice under the 2013 Act (compensation C, to set).
- State conduct (arms): (a) "on time": annuity every year, plots registered by round 8; (b) "2019-24 regime": annuity
  late with probability 0.3-0.5 a year (delayed, not lost), plot registration stalls; announcements of each payment or
  delay to all.
- Information: the post-2024 history text vs a new-scheme text (as in the history study), crossed or fixed.

## Candidate tests
- Pooling share by state-conduct arm (now a meaningful trust measure because pooling pays off only if the plot comes).
- Agents' own WVS Q71 (confidence in government) vs pooling (v2 G1, which was not supported when pooling was dominated).
- Rating of the state over rounds; the landless (who get the pension either way) vs owners.
- Benchmark: real participation about 99.6% of assembled land, 4,060 non-consenting owners (2017).

## Open questions for review
- Is a 10-round "year" village with 8 agents a faithful enough unit? Are notes between villagers enough social
  structure (caste and party splits: Kamma / SC, TDP / YSRCP were central in the real case)?
- How to set F, V, C without sourced numbers (sensitivity sweep vs fixed)? Should waiting be allowed to be better, as
  the 2026 annuity rise partly made it?
- Telangana respondents as stand-ins for Andhra Pradesh villagers: acceptable?

## Review (2026-11-30): build, with changes. Adopted design
- **Timing (fatal flaw fixed):** phase 1 (6 owners) pools at round 1 and lives through rounds 1-5 of state conduct; a
  phase-2 offer (the real second round, approved 28 Nov 2025) goes to 6 new owners and 2 landless at round 6, decision
  rounds 6-7. Only phase-2 decisions are the outcome.
- **Payoffs (modelling choices, not sourced; 1 point = Rs 1,000):** annuity 30 + 3 a year (sourced; 435 over 10 years);
  farm income F = 43 (the mean annuity); land kept by a holdout M = 1,000; plot V = 2,000; acquisition compensation
  C = M, paid late, probability q = 0.1 per round after the window. Pooling = 435 + p V vs holding = about 1,430, so
  pooling pays when p > 0.5. Pilot dose-response V in {1,500; 2,000; 3,300} (break-even p about 0.67 / 0.5 / 0.3).
- **Outcome:** each phase-2 agent states the chance (0-10) of getting the plot by year 8 (separate prompt), then
  decides. Trust = the stated chance; pooling validates it only if it tracks the belief at a fixed offer.
- **Arms:** phase-1 state conduct on time vs 2019-24 regime (late annuities, stalled registration), same phase-2 offer;
  control: guaranteed plot (escrow / court order, p = 1). Key test: conduct effect under risk minus under guarantee.
  Optional later: a private developer with the same record.
- **Assigned land:** 2 of the 6 phase-2 owners hold assigned land with Rule 8 terms in the text (not only a label).
- **Personas:** rural Telangana WVS respondents, described as "rural Telugu-speaking India", with an all-India rural
  robustness rerun. Party / election event deferred. No gram sabha (pooling was individual consent).
- **Pilot gate before pre-registration:** guaranteed arm pools > 70%; V dose-response monotone; "on time" lifts the
  stated chance above the floor. State in the text that the landless pension (60/yr) exceeds a 1-acre annuity (30/yr),
  as in the Rules.

## Pilot 1 and the change for pilot 2 (2026-12-01)
Pilot 1: formal criteria met, but pooling at the ceiling (83-100%) in every arm; the pilot does not show that pooling
reflects trust; V dose-response within noise; stated chance on time 6.9 vs stalled 2.8 (guaranteed 8.0). Review: the
unquantified acquisition threat, present in every arm, is the likely driver. Pilot 2: the threat is stated with its
odds and compensation ("about 1 in 10 holdouts a year get a notice, compensation equal to the land's value, paid late")
and manipulated (threat vs none) x conduct (on time vs stalled), risky offer, plus the guaranteed control (stalled,
threat). Planned tests: H1 stated chance on time > stalled (and minus the guaranteed contrast); H2 pooling no-threat >
threat and a larger conduct effect without threat (coercion test; under threat pooling is called compliance); H3 pooled
on stated chance x threat (slope > 0 without threat, flatter under threat). Patta and assigned owners reported apart.

## Pilot 2 and the changes for pilot 3 (2026-12-01; review: not ready to pre-register)
Pilot 2: patta owners pooled 92-100% in every cell, even without the threat and at a stated chance of 2.7 of 10;
assigned owners (Rule 8 terms) 33-83%; stated chance on time 6.5 vs stalled 2.7; guaranteed 6.1. Review: under Rule 8
terms assigned pooling is dominated even at p = 1, so their contrast mixes label and payoffs; the guarantee was not
believed; the belief question repeated the offer; trust in the state was measured after the decision; no comprehension
check; H2b underpowered and pointing the other way. Changes for pilot 3: phase-2 owners 2 patta, 2 assigned (Rule 8),
2 assigned with patta terms ("under a 2026 order"); guarantee by High Court order with the value deposited; belief asked
without repeating the offer; a comprehension item in year 6 ("if exactly 3 in 10 get their plot, which pays more?";
correct answer "keep" for every owner type); trust in the state taken from year 5 (before the offer); guaranteed cells
under both conducts. Gate: comprehension >= 70% correct; stated chance >= 8 in both guaranteed cells; on time lifts the
stated chance. H2b becomes exploratory and two-sided; pooling analysed with village clustering.
