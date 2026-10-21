# Inter-Arrival Times Report — Fischertechnik Lab A (vagabond-turaco-of-action)

## 1. Overview

This report documents the analysis of case arrival (release) times from the event log to characterize the arrival process for discrete-event simulation. The arrival process is modeled as a **two-regime burst process**: cases arrive in bursts separated by long idle gaps.

- **Cases analyzed:** 15 (3 right-censored cases excluded: WF_104_21, WF_108_18, WF_109_16)
- **Observation window:** 1993.8 s (~33.2 min)
- **Total inter-arrival times (IATs):** 14

## 2. Overall IAT Statistics (No Gaps Removed)

The overall IAT distribution mixes both intra-burst and inter-burst intervals. Long gaps between bursts are part of the arrival process and are **not** removed as outliers.

| Statistic | Value |
|-----------|-------|
| Mean IAT | 142.41 s |
| Std Dev | 261.13 s |
| Coefficient of Variation (CV) | 1.83 |
| Median | 1.57 s |
| Min | 0.51 s |
| Max | 799.96 s |
| Zero IATs | 0 |

The high CV (1.83) and the large gap between median (1.57 s) and mean (142.41 s) indicate a **bimodal** arrival process — short intra-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The arrival process was decomposed into two regimes using a threshold-based burst detection method (threshold = 14.84 s, derived from log-space separation).

### 3.1 Regime Classification

| Metric | Value |
|--------|-------|
| Regime type | **two_regime** |
| Log-space separation | 0.95 |
| Gap-to-burst ratio | 358.8× |
| Detection threshold | 14.84 s |

The large gap-to-burst ratio (358.8×) and clear log-space separation (0.95) confirm a well-separated two-regime structure.

### 3.2 Intra-Burst IATs (Within Burst)

Short intervals between consecutive case arrivals within the same burst.

| Statistic | Value |
|-----------|-------|
| Count (n) | 9 |
| Mean | 1.11 s |
| Std Dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

**Fitted distribution:** Triangular
- `loc` (min): 0.51 s
- `scale` (range): 1.85 s → max = 2.36 s
- `c` (mode position): 0.21 → mode ≈ 0.90 s
- Mean: 1.11 s

### 3.3 Inter-Burst Gaps (Between Bursts)

Long intervals between the last arrival of one burst and the first arrival of the next burst.

| Statistic | Value |
|-----------|-------|
| Count (n) | 5 |
| Mean | 396.77 s |
| Std Dev | 309.53 s |
| CV | 0.78 |
| Median | 317.88 s |
| Min | 93.41 s |
| Max | 799.96 s |

**Fitted distribution:** Triangular
- `loc` (min): 93.41 s
- `scale` (range): 706.55 s → max = 799.96 s
- `c` (mode position): 0.32 → mode ≈ 317.88 s
- Mean: 396.77 s

### 3.4 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 6 |
| Mean burst size | 2.5 |
| Burst sizes observed | [8, 1, 1, 2, 2, 1] |

**Fitted distribution:** Categorical (empirical)

| Burst Size | Probability |
|------------|-------------|
| 1 | 0.5000 |
| 2 | 0.3333 |
| 8 | 0.1667 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodal structure:** The CV of 1.83 and the 358.8× gap-to-burst ratio unambiguously indicate two distinct arrival regimes.
2. **Log-space separation of 0.95:** The intra-burst and inter-burst intervals are well-separated in log space, making the two-regime decomposition robust.
3. **Release rule:** The control policy specifies `"open (bursty releases)"`, confirming that arrivals are externally driven in bursts rather than WIP-controlled.
4. **Not renewal:** A single renewal process cannot capture the bimodal IAT distribution; the mixture of ~1 s intra-burst intervals and ~400 s inter-burst gaps would require an unrealistically complex distribution.

### Model Parameters (from simulation_spec.json)

The spec `arrivals` section was drafted from the full dataset (including censored cases, n=18). The parameters are:

| Component | Family | Parameters | Mean | n |
|-----------|--------|------------|------|---|
| **burst_size** | categorical | values=[1,2,3,8], probs=[0.4286, 0.2857, 0.1429, 0.1429] | 2.57 | 7 |
| **intra_burst_iat** | triang | loc=0.51, scale=5.02, c=0.22 | 1.59 | 11 |
| **inter_burst_gap** | triang | loc=93.41, scale=706.55, c=0.29 | 377.46 | 6 |

### Simulation Logic

Each arrival cycle:
1. Sample a **burst size** k from the categorical distribution
2. Generate k case arrivals, spaced by **intra-burst IAT** samples (triangular)
3. Wait for an **inter-burst gap** (triangular) before the next burst

## 5. Caveats and Limitations

| Issue | Impact | Mitigation |
|-------|--------|------------|
| Small sample sizes (n=5–9 per regime) | Distribution fits have wide confidence intervals | Triangular distributions are conservative; report empirical quantiles alongside fitted parameters |
| One large burst (size 8) | Skews burst size distribution | The burst is genuine process behavior; retained in the model |
| 3 excluded censored cases | Slight reduction in statistical power | Censored cases were already in-system at window start; their arrival times are not representative of the steady-state arrival process |
| Short observation window (~33 min) | May not capture all arrival variability | Accept as-is; the two-regime structure is clear even with limited data |

## 6. Summary

The case arrival process for Fischertechnik Lab A is characterized by **bursty releases**: cases arrive in small groups (mean size 2.5) with short intra-burst spacing (~1.1 s), separated by long idle periods (~397 s). This two-regime structure is well-supported by the data (CV = 1.83, gap-to-burst ratio = 358.8×) and is modeled using the `two_regime_bursts` arrival model in the simulation spec.
