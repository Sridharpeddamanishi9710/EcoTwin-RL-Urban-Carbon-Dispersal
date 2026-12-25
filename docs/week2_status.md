# Week 2 Status (Dec 21 – Dec 27, 2026)

**Branch:** `dev-sridhar`

## Completed deliverables

- `env/ecotwin_env.py` — Gymnasium carbon dispersal environment.
- `tests/test_env.py` — all 3 tests passed with `py -3.11 -m pytest tests/test_env.py`.
- `models/baseline_policy.py` — random and rule-based policy evaluation.
- `models/train_ppo.py` — PPO training for EcoTwinEnv.
- `models/evaluate_agents.py` — policy comparison runner.
- `models/plot_benchmarks.py` — benchmark table and chart generation.
- `docs/week2_benchmark.png` — three-panel benchmark chart.

## Benchmark results

Five episodes of 24 steps each, using `base_seed=42`:

| Policy | Mean reward | Mean CO2 | Max CO2 |
|---|---:|---:|---:|
| Random | -111.86 | 416.12 | 490.22 |
| Rule-based | -92.31 | 423.44 | 477.38 |
| PPO (100k) | -99.99 | 409.21 | 488.39 |

## Week 2 commits on `dev-sridhar`

- `4ad8ff7` — implement the custom EcoTwin Gymnasium environment.
- `3168b46` — add Gymnasium checks and environment contract tests.
- `405d0a4` — add rule-based carbon threshold policy and evaluation script.
- `149c94f` — add Stable-Baselines3 PPO training script.
- `9d038be` — add comparison script for PPO and baseline policies.

## Week 3 roadmap

- Tune PPO hyperparameters and compare training outcomes.
- Add a DQN agent for comparison.
- Implement a FastAPI inference endpoint.
- Integrate model inference and benchmark results into the React dashboard.
