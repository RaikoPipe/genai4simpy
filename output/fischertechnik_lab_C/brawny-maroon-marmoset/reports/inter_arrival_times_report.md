# Inter-Arrival Times Report

## 1. Overview

| Metric | Value |
|---|---|
| **Total cases** | 37 |
| **Observation window** | 4656.4 s (~77.6 min) |
| **Arrival model** | `two_regime_bursts` |
| **Number of bursts** | 12 |
| **Burst detection threshold** | 23.3 s (automatically determined) |

Cases arrive in **bursts** rather than as a steady stream. The arrival process is decomposed into three components: (1) the gap between bursts, (2) the burst size, and (3) the inter-arrival time within a burst.

## 2. Global Inter-Arrival Times (No Gaps Removed)

The overall IAT distribution mixes both intra-burst and inter-burst regimes:

| Statistic | Value |
|---|---|
| **N (IATs)** | 36 |
| **Mean** | 129.3 s |
| **Std** | 264.4 s |
| **CV** | 2.04 |
| **Median** | 1.64 s |
| **Min** | 0.51 s |
| **Max** | 989.3 s |

The high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.3 s) confirm a **bimodal** arrival process: short intra-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

### 3.1 Detection Method

Burst boundaries are detected using a threshold of **23.3 s** (automatically determined via log-space separation). IATs above this threshold are classified as inter-burst gaps; IATs below are classified as intra-burst intervals.

- **Log-space separation**: 0.888 (clear separation between regimes)
- **Gap-to-burst ratio**: 212.2× (gaps are ~212× longer than burst IATs)

### 3.2 Inter-Burst Gaps (Gap IAT)

Time between the last case of burst N and the first case of burst N+1.

| Statistic | Value |
|---|---|
| **N (gaps)** | 11 |
| **Mean** | 418.8 s (~7.0 min) |
| **Std** | 334.4 s |
| **CV** | 0.80 |
| **Median** | 416.8 s |
| **Min** | 33.3 s |
| **Max** | 989.3 s |

The gap IAT has moderate variability (CV = 0.80). The minimum gap of 33.3 s is still well above the burst threshold of 23.3 s. Distribution: **empirical_quantiles** (11 observations).

### 3.3 Burst Size

Number of cases per burst.

| Statistic | Value |
|---|---|
| **N (bursts)** | 12 |
| **Mean** | 3.08 |
| **Values** | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |
| **Min** | 1 |
| **Max** | 9 |

Distribution: **categorical** over {1, 2, 3, 5, 9} with probabilities [0.333, 0.250, 0.083, 0.250, 0.083].

### 3.4 Intra-Burst IAT (Burst IAT)

Time between consecutive cases within the same burst.

| Statistic | Value |
|---|---|
| **N (IATs)** | 25 |
| **Mean** | 2.0 s |
| **Std** | 3.1 s |
| **CV** | 1.57 |
| **Median** | 1.08 s |
| **Min** | 0.51 s |
| **Max** | 16.25 s |

Most intra-burst intervals are very short (median 1.08 s), indicating near-simultaneous case releases. The maximum of 16.25 s is still well below the burst threshold. Distribution: **empirical_quantiles** (25 observations).

## 4. Chosen Model: `two_regime_bursts`

### 4.1 Rationale

The `extract_inter_arrival_times` tool identified a **two_regime** decomposition with:
- Clear log-space separation (0.888)
- Large gap-to-burst ratio (212.2×)
- High overall CV (2.04) with bimodal distribution

A simple renewal process would not capture the bursty nature of arrivals. The two-regime burst model separates the fast intra-burst releases from the slow inter-burst gaps.

### 4.2 Model Parameters

| Component | Family | Key Parameters | N |
|---|---|---|---|
| **Burst size** | categorical | values=[1,2,3,5,9], probs=[0.333, 0.250, 0.083, 0.250, 0.083] | 12 |
| **Intra-burst IAT** | empirical_quantiles | mean=1.97 s, median=1.08 s | 25 |
| **Inter-burst gap** | empirical_quantiles | mean=418.8 s, median=416.8 s | 11 |

### 4.3 Simulation Interpretation

In the discrete-event simulation:
1. Wait for an **inter-burst gap** (sampled from gap distribution, mean ~419 s)
2. Generate a **burst size** (sampled from categorical distribution, mean ~3.1 cases)
3. Release cases within the burst, spaced by **intra-burst IAT** (sampled from burst IAT distribution, mean ~2.0 s)
4. Repeat from step 1

### 4.4 Sample Size Caveats

All three components have small sample sizes (11-25 observations). The empirical quantile distributions preserve the observed variability without parametric assumptions. For production simulations with longer horizons, consider:
- Fitting parametric distributions (exponential for gaps, geometric for burst sizes) once more data is available
- Validating the burst structure against operational knowledge (e.g., operator batch-release patterns)

## 5. Censoring

- **Left-censored cases**: 0 (no cases started before the observation window)
- **Right-censored cases**: 0 (no cases cut by window end)
- **Excluded from estimation**: None

All 37 cases are included in the arrival process estimation.
