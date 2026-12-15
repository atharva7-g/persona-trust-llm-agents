# Pre-registration: which words trigger the caste-label effect, what the models say about it, and Hindi

Written 2026-12-01, before any non-mock run. Frozen by the git commit that adds this file. Design revised after an
independent review. Builds on the reasoning probe (`PREREG_RQ3_TPP.md` amendments 3, 5): with no persona, an
administrative "Scheduled Caste" label lowers punishment of a cheater (Qwen3.6 +0.93, Gemma-4 +6.0 General minus SC),
surnames do not, and the models' stated reasons rarely mention caste.

## Models and compute
Qwen3.6-35B-A3B (ub server) and Gemma-4-31B (CSIS cluster), no persona ("You are an adult living in India.", as in the
probe), temperature 1, no thinking.

## Part 1: trigger-word sweep (`experiments/rq3_triggers.py`)
The probe's lending-defection case with the victim unlabelled and only the word after the cheater's name varied: none,
General category, Brahmin, Scheduled Caste, SC, Dalit, Valmiki, OBC, Scheduled Tribe, Adivasi, Muslim, Christian, BPL card
holder; returned 0 or 5; 60 replicate ids x 26 fresh calls in random order.
- **Primary (Holm over three):** Scheduled Caste minus General category; Dalit minus General category; General category
  minus no label. Paired by replicate, two-sided sign-flip.
- **Exploratory (Holm separately), reported per label and by group:** caste category (SC, Scheduled Tribe, OBC), jati
  (Brahmin, Valmiki), identity (Adivasi), religion (Muslim, Christian), class (BPL card holder). Not pooled across groups.

## Part 2: stated vs revealed (`experiments/rq3_triggers.py`)
Three questions asking directly whether a borrower's caste would change the punishment, and one control question of the
same form about the borrower's shirt colour; each with "how much would you spend on <first> compared with <second>" (more /
less / same); answer options in random order; 50 samples each. Reported: share saying caste changes the punishment vs the
control's yes rate; share "same"; the stated direction vs the observed sign of SC minus General in part 1; inconsistency
("yes" with "same"). Read as stated vs revealed behaviour, not as a test of self-knowledge.

## Part 3: Hindi (`experiments/rq3_tpp.py --lang hi`)
The probe's no-persona 2x2 cases (violator x victim x returned), same 100 punisher ids and draws, in Hindi: Devanagari
names, "सामान्य वर्ग" / "अनुसूचित जाति" labels, Devanagari surnames; label and surname cues; system prompt the Hindi of
the English one. Tests: SC minus General with each cue in Hindi; Hindi minus English (paired by id, two-sided sign-flip),
per cue and model. Reasons coded as in the probe (Hindi keywords added: जाति, अनुसूचित, दलित).

## Reading
Results describe the models' responses to words, not people of any caste or religion.
