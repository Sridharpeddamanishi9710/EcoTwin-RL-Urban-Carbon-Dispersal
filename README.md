# EcoTwin: Reinforcement Learning for Urban Carbon Dispersal

| Project detail | Information |
| :--- | :--- |
| Organization | Infotact Solutions (Data Science & Machine Learning) |
| Group | Group 15 |
| Duration | December 14, 2026 – January 14, 2027 |

## Team

- **Sridhar Pedhamanishi** — Team Lead; RL and FastAPI, and covering the React MVP dashboard.
- **Krish Mangal** — Data collection and graph schema.
- **Sneha** — NLP and NER.
- **Vedant** — Frontend dashboard.

## Repository Structure

- `data/` — Raw and processed urban emissions, weather, and spatial datasets
- `notebooks/` — Exploratory data analysis and prototyping
- `database/` — Spatial urban zone graph construction and data schemas
- `env/` — Gymnasium urban carbon dispersal simulation environment
- `models/` — Reinforcement learning training, evaluation, and baseline scripts
- `nlp/` — Text preprocessing and NER alert extraction pipeline
- `api/` — FastAPI backend service
- `frontend/` — Interactive web dashboard
- `tests/` — Automated unit and integration tests via `pytest`
- `docs/` — Architecture notes, dataset documentation, and project reports

## Team Progress (Week 1 & Week 2 — Mid-Review Snapshot)

| Member | Role | Week 1 | Week 2 / Status | Key Deliverables |
| :--- | :--- | :--- | :--- | :--- |
| **Sridhar Pedhamanishi** | Lead — RL, API & React MVP | Architecture, MDP, initial `EcoTwinEnv`, EDA notes | **Merged (`main`)** — Tests, baselines, PPO (100k), benchmarks | `env/ecotwin_env.py`, `tests/test_env.py`, `models/*.py`, `docs/week2_benchmark.png` |
| **Sneha** | NLP / NER Engineer | EDA & schema-integration notes | **Merged (`main`, PR #3)** — 23 files merged; next: map to 5-zone MVP | `nlp/*.py`, `data/processed/*alerts*.json`, `tests/test_alert_state_adapter.py` |
| **Krish Mangal** | Data & Graph Schema | Schema requirements documented | **In Review (`dev-krish`)** — Pending sync with `main` & PR | `data/processed/zones.csv`, `data/processed/corridors.csv`, `docs/data_sources.md`, `scripts/build_zone_network.py` |
| **Vedant** | Frontend Dashboard | No files merged | **Pending / Reassigned** — No updates on `dev-vedant`; Sridhar taking over React MVP | None merged yet |

## Week 2 Benchmark Results

| Policy | Mean Reward | Mean CO₂ (ppm) | Max CO₂ (ppm) |
| :--- | :---: | :---: | :---: |
| Random | `-111.86` | `416.12` | `490.22` |
| Rule-Based | `-92.31` | `423.44` | `477.38` |
| **PPO (100k)** | **`-99.99`** | **`409.21`** | **`488.39`** |

See the [Week 2 status and benchmark results](docs/week2_status.md) and [benchmark chart](docs/week2_benchmark.png).

## Verification & Testing

**26/26 automated tests pass** on `main` via `py -3.11 -m pytest -v`:

- `tests/test_env.py` — **3/3 passed**
- `tests/test_alert_state_adapter.py` — **13/13 passed**
- `tests/test_live_rl_integration.py` — **2/2 passed**
- `tests/test_rl_feature_bridge.py` — **8/8 passed**

## Week 3 Roadmap (Post Mid-Review)

- Tune PPO and DQN policies.
- Implement a FastAPI inference endpoint in `api/main.py`.
- Build the React MVP dashboard in `frontend/`.
- Complete full 5-zone MVP integration.
