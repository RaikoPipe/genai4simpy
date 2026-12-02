# Inter-Arrival Times Report

## 1. Overview

This report documents the extraction of inter-arrival times (IATs) for the case release process. Case release is defined as the earliest `time:timestamp` per case (the first `scheduled` event, typically `/hbw/unload`). Right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded.

**Effective sample:** 15 cases (18 total − 3 right-censored), yielding 14 inter-arrival times.

## 2. Global IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Cases | 15 |
| Time span | 1993.80 s (~33.2 min) |
| Mean IAT | 142.41 s |
| Std dev | 261.13 s |
| CV | 1.83 |
| Min | 0.51 s |
| Median | 1.57 s |
| Max | 799.96 s |
| Zero IATs | 0 |

The high coefficient of variation (CV = 1.83) and the large gap between the median (1.57 s) and the mean (142.41 s) indicate a bimodal arrival process: short within-burst intervals mixed with long between-burst gaps.

## 3. Regime Decomposition

The algorithm detected a **two-regime** structure (log separation = 0.95, threshold = 14.84 s).

### 3.1 Within-Burst IATs (9 observations)

| Statistic | Value |
|-----------|-------|
| Count | 9 |
| Mean | 1.11 s |
| Std dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Min | 0.51 s |
| Max | 2.36 s |

Within-burst inter-arrival times are short and relatively low-variability (CV = 0.55), consistent with rapid batch releases.

### 3.2 Between-Burst Gaps (5 observations)

| Statistic | Value |
|-----------|-------|
| Count | 5 |
| Mean | 396.77 s (~6.6 min) |
| Std dev | 309.53 s |
| CV | 0.78 |
| Median | 317.88 s (~5.3 min) |
| Min | 93.41 s (~1.6 min) |
| Max | 799.96 s (~13.3 min) |

Between-burst gaps are long and variable, reflecting the manual or semi-automated release of new batches.

### 3.3 Burst Size Distribution (6 bursts)

| Statistic | Value |
|-----------|-------|
| Number of bursts | 6 |
| Mean burst size | 2.50 cases |
| Burst sizes | [8, 1, 1, 2, 2, 1] |
| Distribution | Categorical: P(1) = 0.50, P(2) = 0.33, P(8) = 0.17 |

One burst contains 8 cases (the initial batch); the remaining 5 bursts are small (1–2 cases each).

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The IAT distribution is clearly bimodal (CV = 1.83, log separation = 0.95).
- The control policy confirms "open (bursty releases)" — not WIP-capped.
- A simple renewal model would fail to capture the burst structure.

### Model Parameters

| Component | Family | Parameters | Mean | N |
|-----------|--------|-----------|------|---|
| Burst size | categorical | values=[1, 2, 8], probs=[0.50, 0.33, 0.17] | 2.50 | 6 |
| Intra-burst IAT | triang | loc=0.51, c=0.21, scale=1.85 | 1.11 s | 9 |
| Inter-burst gap | triang | loc=93.41, c=0.32, scale=706.55 | 396.77 s | 5 |

### Simulation Logic

1. Sample a burst size K from the categorical distribution.
2. Generate K cases, spaced by intra-burst IAT samples (triangular).
3. Wait for an inter-burst gap (triangular) before the next burst.

## 5. Caveats

- **Small samples:** Only 5 inter-burst gaps and 9 intra-burst IATs were observed. The triangular fits are reasonable approximations but should be validated with additional data if available.
- **Initial burst:** The first burst (8 cases) is an outlier in size. In simulation, this could be modeled as an initial condition (pre-loaded WIP) rather than a stochastic burst, depending on the scenario being studied.
- **No trace replay:** The model uses fitted distributions, not observed timestamps. Observed case IDs and arrival times are not inputs to the simulation.
