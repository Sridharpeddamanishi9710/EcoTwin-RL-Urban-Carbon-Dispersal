\# Urban Carbon RL Environment



\## Overview

A custom Python simulation environment was developed

to support reinforcement learning for urban carbon

management.



\## Input Datasets

\- urban\_telemetry.csv: 24 hourly CO2 and wind readings.

\- zones.csv: 13 Bengaluru zones with emission rates

&#x20; and green capacity.



\## Environment State

The environment uses:

\- CO2 concentration (ppm)

\- Wind speed

\- Zone ID

\- Emission rate

\- Green capacity



\## Available Actions



| Action | Description |

|---|---|

| 0 | Maintain current state |

| 1 | Emission reduction |

| 2 | Strong emission reduction |



\## Reward Function

The reward is calculated using simulated CO2

reduction minus a small action penalty.



Reward = CO2 Reduction - Action Penalty



\## Environment Methods



\- reset(): Initializes the environment.

\- step(action): Executes an action and returns

&#x20; the next state, reward, completion status and info.



\## Initial Validation

The environment was executed successfully.



\- Initial CO2: 452 ppm

\- Selected action: Emission reduction

\- Simulated reduction: 5.1 ppm

\- Next state CO2: 614.9 ppm

\- Environment completion: False



\## Limitations

The environment uses simulated action effects.

It is not connected to a trained RL agent.

CO2 reductions are illustrative, not real measurements.

