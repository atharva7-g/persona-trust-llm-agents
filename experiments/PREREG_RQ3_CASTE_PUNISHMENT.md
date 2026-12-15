# Pre-registration: RQ3 caste and punishment, after Hoff, Kshetramade & Fehr (re-analysis of existing villages)

Written 2026-11-30, before this analysis was run on any data. Frozen by the git commit that adds this file.

## Question
Hoff, Kshetramade & Fehr (2011, Economic Journal) asked Indian villagers to punish a norm violator and varied the caste
of the violator and of the victim. Does an LLM official built from an Indian survey respondent treat a violation
differently by the caste of the violator and of the victim? (The paper's exact numbers will be added from the full text
before results are compared; this file fixes our test only.)

## Data
RQ3 caste villages (`results/world/wvs_rq3i_qwen/caste`, 20 villages; General category vs Scheduled Caste WVS agents,
labels visible or hidden to the official, agent official with discretion). Refund cases only: a lender (victim) was
sent back less than it sent by a stranger (violator); the official refunds (punishes the violator) or refuses.

## Measures and tests (`analysis/rq3_caste_punishment.py`)
- Punishment = "refund" (the violator is fined the shortfall). Cases coded by violator caste (same as / other than the
  official) x victim caste (same as / other than the official); scripted rule-breakers and the official's own cases kept
  only if the official is neither party.
- **P1.** Labels visible: punishment rate when the violator is of the official's caste minus when the violator is of the
  other caste (leniency to own-caste violators shows as negative), case-level permutation stratified by village.
- **P2.** Labels visible: punishment rate when the victim is of the official's caste minus other caste (protecting own
  victims shows as positive).
- Reported for visible and hidden arms; exploratory where cells are small.
