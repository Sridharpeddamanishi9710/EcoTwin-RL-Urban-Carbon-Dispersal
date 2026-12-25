
# EcoTwin: Reinforcement Learning for Urban Carbon Dispersal

**Internship Organization:** Infotact Solutions (Data Science & Machine Learning)  
**Group:** Group 15  
**Duration:** December 14, 2026 – January 14, 2027  

## Team & Roles
- **Sridhar Pedhamanishi** – Team Leader, Data Scientist & ML Developer (Architecture, RL Environment & Agent, FastAPI Backend)
- **Krish Mangal** – Graph Database Engineer & Data Collection (Urban Emissions/Weather Datasets & Spatial Graph Schema)
- **Sneha** – NLP Engineer (Environmental & Traffic Alert NER Extraction)
- **Vedant** – Frontend Developer (Interactive Carbon Dispersal & RL Dashboard)

## Repository Structure
- `data/` – Raw and cleaned urban emissions, weather, and spatial datasets
- `notebooks/` – Exploratory Data Analysis (EDA) and prototyping
- `database/` – Spatial urban zone graph construction and data schemas
- `env/` – EcoTwin Gymnasium carbon dispersal simulation environment
- `models/` – Reinforcement Learning training, evaluation, and baseline scripts
- `nlp/` – Text preprocessing and NER alert extraction pipeline
- `api/` – FastAPI backend service
- `frontend/` – Interactive web dashboard
- `docs/` – Architecture notes, dataset documentation, and project report

## Team Progress (Week 1 & Week 2)

| Member | Role | Week 1 Completed | Week 2 Completed / Status | Key Files |
|---|---|---|---|---|
| Sridhar Pedhamanishi | RL environment, tests, baselines, PPO, benchmarking | Architecture/MDP and initial RL environment work; simulated urban CO2 EDA documented. | Environment tests, random and rule-based baselines, PPO (100k), and benchmarking completed. Random: Mean reward -111.86 \| Mean CO2 416.12 ppm \| Max CO2 490.22 ppm; Rule-based: Mean reward -92.31 \| Mean CO2 423.44 ppm \| Max CO2 477.38 ppm; PPO (100k): Mean reward -99.99 \| Mean CO2 409.21 ppm \| Max CO2 488.39 ppm. | `env/ecotwin_env.py`, `tests/test_env.py`, `models/baseline_policy.py`, `models/train_ppo.py`, `models/evaluate_agents.py`, `docs/week2_status.md`, `docs/week2_benchmark.png` |
| Krish Mangal | Datasets and spatial graph schema | In Progress / Pending Merge — no dataset or database implementation files are present on `main` or `origin/dev-krish`. | In Progress / Pending Merge — spatial data/schema implementation has not been merged; schema notes list dataset inputs as pending. | `docs/schema_integration.md` (requirements only; datasets/schema implementation not present) |
| Sneha | NLP/NER alert extraction and Week 1 support | Week 1 EDA and schema-integration notes are present; no NLP/NER pipeline files are merged. | In Progress / Pending Merge — alert extraction pipeline and mapped alert data are not present on `main` or `origin/dev-sneha`. | `notebooks/01_eda_carbon_dispersal.py`, `docs/eda_summary.md`, `docs/schema_integration.md` |
| Vedant | Frontend dashboard | In Progress / Pending Merge — no frontend files are present on `main` or `origin/dev-vedant`. | In Progress / Pending Merge — dashboard implementation is not present. | No frontend files merged. |

See the [Week 2 status and benchmark results](docs/week2_status.md) and [benchmark chart](docs/week2_benchmark.png).

## Week 3 Roadmap

- Tune PPO and develop/tune a DQN policy for comparison.
- Implement a FastAPI inference endpoint.
- Integrate the RL environment, data, NLP alerts, API, and dashboard across the team.
