# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

| Attribute | Value |
|---|---|
| **Arrival process** | Single global stream (all 9 variants share one arrival point: `/hbw/unload` on `hbw_2`) |
| **Case column** | `case` |
| **Timestamp column** | `time:timestamp` (first `scheduled` transition of `/hbw/unload` per case) |
| **Total cases** | 37 |
| **Observation window** | 4,656.4 s (~77.6 min) |
| **Censored cases excluded** | None (system empty at start) |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|---|---|
| Number of IATs | 36 |
| Mean | 129.35 s |
| Std Dev | 264.36 s |
| CV | 2.04 |
| Median | 1.64 s |
| Min | 0.51 s |
| Max | 989.28 s |

The very high CV (2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal arrival process**: short inter-arrival times within bursts and long gaps between bursts.

## 3. Regime Decomposition (Burst Detection)

### 3.1 Detection Method

A threshold-based decomposition separates IATs into two regimes:
- **Threshold**: 23.26 s (automatically determined via log-space separation)
- **Log-space separation**: 0.888 (clear bimodality)
- **Gap-to-burst ratio**: **212×** (gap mean ÷ burst mean)

### 3.2 Within-Burst IATs (Intra-Burst)

| Statistic | Value |
|---|---|
| Count | 25 IATs |
| Mean | 1.97 s |
| Std Dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Within-burst arrivals are rapid, typically 0.5–3.5 s apart, with one outlier at 16.25 s.

### 3.3 Between-Burst Gaps (Inter-Burst)

| Statistic | Value |
|---|---|
| Count | 11 gaps |
| Mean | 418.83 s (~6.98 min) |
| Std Dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s (~16.5 min) |

Gaps between bursts are long and variable, ranging from ~33 s to ~989 s.

### 3.4 Burst Sizes

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst sizes (in order) | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |
| Min | 1 |
| Max | 9 |

Burst sizes follow a **categorical distribution**:

| Size | Probability |
|---|---|
| 1 | 0.3333 (4/12) |
| 2 | 0.2500 (3/12) |
| 3 | 0.0833 (1/12) |
| 5 | 0.2500 (3/12) |
| 9 | 0.0833 (1/12) |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodality**: The gap-to-burst ratio of 212× and log-space separation of 0.888 confirm two distinct regimes.
2. **High overall CV (2.04)**: A single renewal process cannot capture this bimodal structure.
3. **Domain consistency**: The extraction plan and control policies confirm "open (bursty releases)" with manual batch loading into the system.
4. **Sample size**: 12 bursts and 36 IATs are sufficient for empirical quantile-based distributions but too small for complex parametric fitting.

### Model Parameters (written to `arrivals` spec)

| Component | Distribution | Parameters | Source |
|---|---|---|---|
| **Burst size** | Categorical | values=[1,2,3,5,9], probs=[0.3333, 0.25, 0.0833, 0.25, 0.0833] | `extract_inter_arrival_times` (n=12) |
| **Intra-burst IAT** | Empirical quantiles | 21 quantiles, mean=1.97 s | `extract_inter_arrival_times` (n=25) |
| **Inter-burst gap** | Empirical quantiles | 21 quantiles, mean=418.83 s | `extract_inter_arrival_times` (n=11) |

### Variant Assignment

All 9 variants share this single arrival process. Variant assignment is determined by process-model proportions (from the `variants` spec section), not by separate arrival streams.

## 5. Simulation Implementation Notes

1. **Arrival generation**: Sample a burst size from the categorical distribution, then generate that many cases spaced by intra-burst IAT samples. After each burst, wait for an inter-burst gap sample before the next burst.
2. **Empirical quantiles**: With small sample sizes (n=11 for gaps, n=25 for intra-burst IATs), empirical quantile distributions preserve the observed variability without overfitting parametric assumptions.
3. **No trace replay**: The model uses fitted distributions, not observed timestamps. Observed case IDs and arrival times are not inputs to the simulation.
4. **Initial burst**: The first burst should be generated at simulation time 0 (or with a warm-up delay if desired).

## 6. Data Quality Notes

- **No censored cases**: The system was empty at the start of the observation window (`wip_at_start: 0`).
- **No outliers removed**: All IATs are retained. The 16.25 s within-burst IAT and the 33.30 s minimum gap are part of the observed variability.
- **Small sample caveat**: Only 12 bursts and 11 gaps were observed. The empirical distributions should be re-estimated if more data becomes available.
