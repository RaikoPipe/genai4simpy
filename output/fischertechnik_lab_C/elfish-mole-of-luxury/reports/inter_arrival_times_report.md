# Inter-Arrival Time Extraction Report

## 1. Overview

| Parameter | Value |
|---|---|
| **Case column** | `case` |
| **Timestamp column** | `time:timestamp` (first `/hbw/unload` scheduled event per case) |
| **Total cases** | 37 |
| **Observation window** | 4656.44 s |
| **Censored cases excluded** | None (initial WIP = 0) |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

All 36 inter-arrival times between consecutive case entries are considered. The long gaps between bursts are part of the arrival process and are **not** removed.

| Statistic | Value |
|---|---|
| **N (IATs)** | 36 |
| **Mean** | 129.35 s |
| **Std** | 264.36 s |
| **CV** | 2.04 |
| **Median** | 1.64 s |
| **Min** | 0.51 s |
| **Max** | 989.28 s |

The very high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal** arrival process: short intra-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a log-space separation threshold of 23.26 s (log separation = 0.888, gap-to-burst ratio = 212.2).

### 3.1 Intra-Burst IATs (within bursts)

| Statistic | Value |
|---|---|
| **N** | 25 |
| **Mean** | 1.97 s |
| **Std** | 3.11 s |
| **CV** | 1.57 |
| **Median** | 1.08 s |
| **Min** | 0.51 s |
| **Max** | 16.25 s |

Cases within a burst arrive rapidly, typically within 1–2 seconds of each other.

### 3.2 Inter-Burst Gaps (between bursts)

| Statistic | Value |
|---|---|
| **N** | 11 |
| **Mean** | 418.83 s |
| **Std** | 334.42 s |
| **CV** | 0.80 |
| **Median** | 416.82 s |
| **Min** | 33.30 s |
| **Max** | 989.28 s |

Gaps between bursts average ~7 minutes, with substantial variability (CV = 0.80).

### 3.3 Burst Sizes

| Statistic | Value |
|---|---|
| **N bursts** | 12 |
| **Mean burst size** | 3.08 |
| **Burst sizes** | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

Burst sizes range from 1 to 9 cases. The distribution is:

| Size | Count | Probability |
|---|---|---|
| 1 | 4 | 0.333 |
| 2 | 3 | 0.250 |
| 3 | 1 | 0.083 |
| 5 | 3 | 0.250 |
| 9 | 1 | 0.083 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Clear bimodal structure**: The CV of 2.04 and the 212× gap-to-burst ratio confirm two distinct regimes.
2. **Log-space separation**: The tool's log-space separation metric (0.888) indicates well-separated regimes.
3. **Control policy**: The `release_rule` is "open (bursty releases)" — not WIP-capped — so a `wip_controlled` model is inappropriate.
4. **Not renewal**: A single renewal process cannot capture the bimodal structure; it would either overestimate short-term arrivals or underestimate long gaps.

### Model Parameters (written to spec)

| Component | Family | Key Parameters | N |
|---|---|---|---|
| **Burst size** | categorical | values=[1,2,3,5,9], probs=[0.333, 0.250, 0.083, 0.250, 0.083] | 12 |
| **Intra-burst IAT** | empirical_quantiles | mean=1.97 s, 21 quantiles | 25 |
| **Inter-burst gap** | empirical_quantiles | mean=418.83 s, 21 quantiles | 11 |

All distributions use empirical quantiles to preserve the observed variability without parametric assumptions, given the small sample sizes (11 gaps, 25 intra-burst IATs, 12 bursts).

## 5. Simulation Interpretation

The arrival process is simulated as:

1. Sample a **burst size** k from the categorical distribution
2. Generate k cases with **intra-burst IATs** drawn from the empirical distribution (mean ~2 s)
3. After the burst, wait for an **inter-burst gap** drawn from the empirical distribution (mean ~419 s)
4. Repeat

This reproduces the observed pattern of rapid case arrivals in groups of 1–9, separated by multi-minute quiet periods.
