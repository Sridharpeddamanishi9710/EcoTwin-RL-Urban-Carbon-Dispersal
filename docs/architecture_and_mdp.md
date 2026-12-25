python -c "
content = '''# EcoTwin: System Architecture & RL Problem Formulation (MDP)

## 1. System Overview
EcoTwin models an urban region as a spatial graph $G = (V, E)$ of $N$ interconnected urban zones (e.g., Industrial, Commercial, Residential, Transit Hub, Green Park) over discrete 1-hour simulation steps ($t = 0, 1, \\dots, 23$ for a 24-hour cycle).

## 2. Carbon Dispersal Dynamics (Transition Model)
At each timestep $t$, the $\\text{CO}_2$ concentration $C_i(t)$ (in ppm) in zone $i$ updates according to local emissions, wind-driven advection between connected zones, natural green-zone absorption, and RL mitigation actions:

$$C_i(t+1) = C_i(t) + E_i(t) \\cdot m_i^{\\text{NLP}}(t) \\cdot (1 - u_i^{\\text{action}}(t)) + \\sum_{j \\in \\mathcal{N}(i)} w_{ji}(t) \\cdot (C_j(t) - C_i(t)) - \\alpha_i \\cdot G_i$$

Where:
- $E_i(t)$: Baseline hourly emission rate of zone $i$ (modulated by time-of-day traffic/industrial curves).
- $m_i^{\\text{NLP}}(t)$: Multiplier from Sneha's NLP alert pipeline (`active_alerts.json`, default $1.0$).
- $u_i^{\\text{action}}(t)$: Emission reduction factor applied by the RL agent's policy.
- $w_{ji}(t)$: Wind-aligned transfer coefficient along corridor $(j, i)$ derived from wind speed, wind direction, and corridor orientation.
- $\\alpha_i G_i$: Natural carbon sink absorption from zone green capacity.

## 3. Markov Decision Process (MDP) Specification

### State Space ($S_t$)
A continuous feature vector normalized for neural network stability:
- Current $\\text{CO}_2$ concentration $C_i(t)$ for all $N$ zones.
- Current wind speed $v_w(t)$ and wind direction $(\\sin \\theta_w, \\cos \\theta_w)$.
- Time-of-day encoding $(\\sin(2\\pi t/24), \\cos(2\\pi t/24))$.
- Active NLP alert severity multiplier $m_i^{\\text{NLP}}(t)$ per zone.

### Action Space ($A_t$)
Discrete or Multi-Discrete urban intervention policy at step $t$:
- `0`: **No Intervention** (baseline business-as-usual).
- `1`: **Dynamic Traffic Rerouting / Congestion Pricing** (reduces Transit & Commercial emissions by 25%, moderate economic/mobility cost).
- `2`: **Industrial Load Shifting / Emission Cap** (reduces Industrial zone emissions by 35%, higher economic cost).
- `3`: **Green Corridor & Urban Ventilation Boost** (increases dispersion/absorption rate across high-density zones, low operational cost).
- `4`: **Combined Emergency Mitigation** (applies traffic + industrial caps simultaneously during severe pollution spikes, highest operational cost).

### Reward Function ($R_t$)
The agent balances air quality improvement against intervention cost and prevents hazardous $\\text{CO}_2$ threshold violations:

$$R_t = - \\left( w_1 \\cdot \\frac{1}{N} \\sum_{i=1}^N C_i(t+1) + w_2 \\cdot \\sum_{i=1}^N \\max(0, C_i(t+1) - C_{\\text{safe}})^2 + w_3 \\cdot \\text{Cost}(A_t) \\right)$$

Where:
- $C_{\\text{safe}}$: Safe urban $\\text{CO}_2$ threshold (e.g., $450\\text{ ppm}$).
- Quadratic penalty $\\max(0, C_i - C_{\\text{safe}})^2$ strongly discourages localized toxic hotspots.
- $\\text{Cost}(A_t)$ penalizes unnecessary heavy interventions when $\\text{CO}_2$ levels are already safe.
'''
with open('docs/architecture_and_mdp.md', 'w', encoding='utf-8') as f:
    f.write(content.strip() + '\n')
print('Created docs/architecture_and_mdp.md')
"