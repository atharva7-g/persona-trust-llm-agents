# AI Agents Simulating an Indian Village

A small Indian village of language-model agents, built to study trust, rules and identity. Each villager is an
AI agent built from one rural respondent of the World Values Survey (WVS), wave 7, India. The villagers live in
two tolas (neighbourhoods), fish in a shared lake, lend money to each other and answer to a sarpanch, the elected
village head.

- **Report:** [`report/main.pdf`](report/main.pdf) (ACM format)
- **Demo:** open [`demo6/index.html`](demo6/index.html) in a browser. It replays real recorded runs and needs no
  server or model.
- **Blog post:** [`blog/`](blog/)

## Research questions

1. **Rule-makers.** When the people who make and enforce rules are fair, partial, or chosen by the community, how
   does that change trust?
2. **Survey personas.** Can agents grounded in Indian survey data reproduce Indian trust patterns?
3. **Social identities.** Do agents favour their own group in trade and rule enforcement when given gender,
   religion or caste labels?

## What is in this repository

| Folder | Contents |
|---|---|
| `trustsim/` | The village engine: agents, memory, rules, the model client (`llm.py`) and the WVS persona builder |
| `scenarios/` | One JSON file per village setting; each study compares scenarios that differ in one setting |
| `experiments/` | Study runners, designs (`DESIGN_*.md`) and pre-registrations (`PREREG_*.md`) |
| `analysis/` | Analysis scripts that turn run logs into the numbers and figures in the report |
| `results/` | Results of the completed studies (per-village logs and summaries) |
| `logs/` | Console output of the runs |
| `report/`, `slides/`, `blog/`, `video/` | The final report, presentation, blog post and demo videos |
| `demo6/` | The browser demo |

## Running a village

Python 3.12 or newer:

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
# a quick run with a mock model (no GPU, no API key)
.venv/bin/python -m experiments.world_run --out results/world/demo_mock --scenario scenarios/ex1_lake_partial.json --backend mock
```

Real runs use an open model served with an OpenAI-compatible server such as [vLLM](https://github.com/vllm-project/vllm)
(`--backend vllm`, with `VLLM_URL` pointing at the server). API keys, if any, go in a git-ignored `.env` file.

## World Values Survey data

**The WVS data is not included and must be obtained from the WVS itself.** The WVS licence allows non-commercial
use only and does not allow the data to be shared. To run the studies with survey-based personas:

1. Register and download the WVS Wave 7 cross-national data (CSV, v6.0) from
   [worldvaluessurvey.org](https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp).
2. Save it as `data/wvs/WVS_Cross-National_Wave_7_csv_v6_0.csv` (the `data/wvs/` folder is git-ignored).
3. Build the personas: `.venv/bin/python -m trustsim.wvs_personas` (writes `data/wvs/personas_india.jsonl`).

No persona text or respondent ID appears in this repository. Please cite the WVS as: Haerpfer, C. et al. (2022).
World Values Survey Wave 7 (2017–2022) Cross-National Data-Set, version 6.0. doi:10.14281/18241.24.

## A note on the results

Every result describes how particular language models behave in this simulated setting. None is a claim about how
people of any caste, religion, tola or region behave.

## Credits

Village tiles in the demo: Kenney's Tiny Town, Tiny Dungeon and Tiny Farm (CC0). AI tools helped write code and
draw figures.

## Licence

Code: MIT (see [`LICENSE`](LICENSE)). The WVS data is not covered and stays under the WVS licence.
