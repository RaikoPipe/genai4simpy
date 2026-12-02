# Inter-Arrival Time Analysis Report

## 1. Overview

This report characterises the arrival (release) process for the Fischertechnik Lab B manufacturing event log. Case arrivals are defined by the timestamp of the first activity (`/hbw/unload`) per case, ordered chronologically.

| Metric | Value |
|---|---|
| Total cases | 38 |
| Observation window | 2021-06-30 15:24 – 17:03 UTC (~99 min / 5189 s) |
| Inter-arrival times computed | 37 |
| Excluded cases | 0 (no left-censoring; initial WIP = 0) |

## 2. Overall Inter-Arrival Time Statistics

No gaps were removed — the long gaps between bursts are part of the arrival process.

| Statistic | Value (seconds) |
|---|---|
| **Mean** | 140.25 |
| **Std Dev** | 280.42 |
| **CV** | 1.999 |
| **Median** | 3.19 |
| **Min** | 0.56 |
| **Max** | 1336.65 |
| **Zero IATs** | 0 |

The very high coefficient of variation (CV ≈ 2.0) and the large gap between median (3.19 s) and mean (140.25 s) indicate a **bimodal distribution** — arrivals are not well described by a single renewal process.

## 3. Two-Regime Decomposition

The inter-arrival times decompose into two distinct regimes using a data-driven threshold of **17.85 s** (log-separation = 0.882, gap-to-burst ratio = 161.5×).

### 3.1 Intra-Burst Inter-Arrival Times (24 observations)

Short gaps between cases arriving in the same burst:

| Statistic | Value (seconds) |
|---|---|
| **Mean** | 2.44 |
| **Std Dev** | 2.38 |
| **CV** | 0.975 |
| **Median** | 1.44 |
| **Min** | 0.56 |
| **Max** | 9.87 |

### 3.2 Inter-Burst Gaps (13 observations)

Long gaps between consecutive bursts:

| Statistic | Value (seconds) |
|---|---|
| **Mean** | 394.67 |
| **Std Dev** | 357.47 |
| **CV** | 0.906 |
| **Median** | 294.14 |
| **Min** | 32.27 |
| **Max** | 1336.65 |

### 3.3 Burst-Size Distribution (14 bursts)

| Burst Size | Frequency | Probability |
|---|---|---|
| 1 | 8 | 0.571 |
| 2 | 1 | 0.071 |
| 4 | 2 | 0.143 |
| 5 | 1 | 0.071 |
| 6 | 1 | 0.071 |
| 9 | 1 | 0.071 |
| **Mean** | — | **2.71** |

Burst sizes range from 1 to 9 cases, with a mean of 2.71 cases per burst. Single-case "bursts" (isolated arrivals) account for 57% of all bursts.

### 3.4 Burst Sequence

The 14 bursts had sizes: `[4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1]`

The first four bursts are large (4–9 cases each), followed by a mix of isolated arrivals and small bursts.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

The arrival process is modelled as a compound burst process with three components:

1. **Burst size** — categorical distribution over {1, 2, 4, 5, 6, 9}
2. **Intra-burst IAT** — empirical quantile distribution (24 observations, mean 2.44 s)
3. **Inter-burst gap** — empirical quantile distribution (13 observations, mean 394.67 s)

### Rationale

- The CV of 2.0 and the 161× gap-to-burst ratio confirm two distinct regimes.
- A single renewal process would severely misrepresent the arrival dynamics (overestimating short gaps, underestimating long gaps).
- Empirical quantile distributions are used (rather than parametric fits) due to the small sample sizes (n=24 for intra-burst, n=13 for inter-burst), which would make parametric fitting unreliable.

### Simulation Implementation

In the SimPy model, arrivals are generated as follows:

1. Sample a **burst size** k from the categorical distribution.
2. Generate k cases, spaced by **intra-burst IAT** samples (empirical quantiles).
3. After the burst, wait for an **inter-burst gap** sample before the next burst.

This preserves the observed bursty structure without replaying observed timestamps.

## 5. Distribution Parameters (for spec reference)

### Intra-Burst IAT (empirical quantiles, n=24)

| Quantile | Value (s) |
|---|---|
| 0.00 | 0.56 |
| 0.25 | 0.74 |
| 0.50 | 1.44 |
| 0.75 | 3.05 |
| 1.00 | 9.87 |

### Inter-Burst Gap (empirical quantiles, n=13)

| Quantile | Value (s) |
|---|---|
| 0.00 | 32.27 |
| 0.25 | 193.35 |
| 0.50 | 294.14 |
| 0.75 | 478.22 |
| 1.00 | 1336.65 |

## 6. Assumptions and Limitations

1. **Stationarity**: The arrival process is assumed stationary within the ~99-minute observation window.
2. **Small samples**: Only 14 bursts and 24 intra-burst IATs were observed. Empirical distributions are used to avoid overfitting parametric models to small samples.
3. **No left-censoring**: All 38 cases are genuine releases within the observation window (confirmed by `initial_state.wip_at_start = 0`).
4. **Open release rule**: The `control_policies.release_rule` is "open (bursty releases)" — arrivals are not WIP-controlled.
