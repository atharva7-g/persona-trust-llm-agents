# Pre-registration: RQ3 identities in the lake-only village

Written 2026-11-30, before any model run of this design. Frozen by the git commit that adds this file.

## Why
In mixed villages the agent official showed no own-group favouritism with team, religion or caste labels. There agents
barely attend to the official (under 1% of reasons cite it on Qwen). In lake-only villages the official decides every
day and its decisions dominate what agents see (trust gap three times larger, 4-5 times more mentions). If own-group
favouritism exists in the model, it should show here.

## Design (Qwen2.5-32B-Instruct-AWQ on Colab, temperature 1, 10 days, fishing every day, no lending)
- As `PREREG_RQ3_IDENTITY.md` (religion: 3 Hindu and 3 Muslim WVS agents with religion in the persona and as a visible
  label, 1 scripted over-fisher per group, an agent official with discretion from each group in half the villages,
  labels visible vs hidden to the official), lake only. `scenarios/rq3l_religion_{visible,hidden}_{hindu,muslim}.json`;
  5 seeds per official group per arm (20 villages).

## Tests (`analysis/rq3_discretion.py` on `results/world/wvs_rq3l_qwen/religion`), village level, Holm over L1, L2
- **L1.** Visible: own-group leniency > other-group leniency (sign-flip). **L2.** Favouritism visible > hidden.
- Secondary: villagers' trust in an own-group vs other-group official; catch by group.
