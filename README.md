# EcoTwin: Reinforcement Learning for Urban Carbon Dispersal

**Internship Organization:** Infotact Solutions (Data Science & Machine Learning)  
**Group:** Group 15  
**Duration:** December 14, 2026 – January 14, 2027

## Team & Roles

- **Sridhar Pedhamanishi** – Team Leader, Data Scientist & ML Developer (Architecture, RL Environment & Agent, FastAPI Backend); covering the React MVP dashboard.
- **Krish Mangal** – Graph Database Engineer & Data Collection (Urban Emissions/Weather Datasets & Spatial Graph Schema).
- **Sneha** – NLP Engineer (Environmental & Traffic Alert NER Extraction).
- **Vedant** – Frontend Developer (Interactive Carbon Dispersal & RL Dashboard).

## Repository Structure

- `data/` – Raw and cleaned urban emissions, weather, and spatial datasets
- `notebooks/` – Exploratory Data Analysis (EDA) and prototyping
- `database/` – Spatial urban zone graph construction and data schemas
- `env/` – EcoTwin Gymnasium carbon dispersal simulation environment
- `models/` – Reinforcement Learning training, evaluation, and baseline scripts
- `nlp/` – Text preprocessing and NER alert extraction pipeline
- `api/` – FastAPI backend service
- `frontend/` – Interactive web dashboard
- `tests/` – Automated unit and integration tests via `pytest`
- `docs/` – Architecture notes, dataset documentation, and project report

## Team Progress (Week 1 & Week 2 — Mid-Review Snapshot)

| Member | Role | Week 1 Completed | Week 2 Completed / Status | Key Files |
|---|---|---|---|---|
| Sridhar Pedhamanishi | RL environment, tests, baselines, PPO, benchmarking | Architecture/MDP and initial RL environment work; simulated urban CO2 EDA documented. | Environment tests, random and rule-based baselines, PPO (100k), and benchmarking completed. Random: Mean reward -111.86 \| Mean CO2 416.12 ppm \| Max CO2 490.22 ppm; Rule-based: Mean reward -92.31 \| Mean CO2 423.44 ppm \| Max CO2 477.38 ppm; PPO (100k): Mean reward -99.99 \| Mean CO2 409.21 ppm \| Max CO2 488.39 ppm. | `env/ecotwin_env.py`, `tests/test_env.py`, `models/baseline_policy.py`, `models/train_ppo.py`, `models/evaluate_agents.py`, `docs/week2_status.md`, `docs/week2_benchmark.png` |
| Krish Mangal | Datasets and spatial graph schema | In Progress / Pending Merge — no dataset or database implementation files are present on `main` or `origin/dev-krish`. | **In Review (`dev-krish`)** — cleaned `data/processed/zones.csv`, `data/processed/corridors.csv`, `docs/data_sources.md`, and `scripts/build_zone_network.py` pushed on `dev-krish`; pending sync with `main` and PR merge. | `data/processed/zones.csv`, `data/processed/corridors.csv`, `docs/data_sources.md`, `scripts/build_zone_network.py` |
| Sneha | NLP/NER alert extraction and Week 1 support | Week 1 EDA and schema-integration notes are present. | **Merged to `main` (PR #3)** — NLP preprocessing, NER extraction, alert-to-zone mapping, alert state adapter, RL feature bridge, processed alert data, validation docs, and automated tests (23 files merged). Next step: align zone mapping to the 5-zone MVP. | `nlp/`, `data/processed/`, `docs/`, `tests/` |
| Vedant | Frontend dashboard | No frontend updates on `dev-vedant`. | **Pending / Reassigned** — no frontend updates on `dev-vedant`; Sridhar taking over the React MVP dashboard in Week 3 to stay on schedule for January 14, 2027. | `frontend/` (Week 3 MVP) |

See the [Week 2 status and benchmark results](docs/week2_status.md) and [benchmark chart](docs/week2_benchmark.png).

## Verification & Testing

All **26/26 automated tests pass** on `main` via `py -3.11 -m pytest -v`:

- `tests/test_env.py` — 3/3 passed
- `tests/test_alert_state_adapter.py` — 13/13 passed
- `tests/test_live_rl_integration.py` — 2/2 passed
- `tests/test_rl_feature_bridge.py` — 8/8 passed

## Week 3 Roadmap (Post Mid-Review)

- Tune PPO and develop/tune a DQN policy for comparison.
- Implement a FastAPI inference endpoint in `api/main.py`.
- Build the React MVP dashboard in `frontend/`.
- Complete full 5-zone MVP integration across the RL environment, data, NLP alerts, API, and dashboard.
