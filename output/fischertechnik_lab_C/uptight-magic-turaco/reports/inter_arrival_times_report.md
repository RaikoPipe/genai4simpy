# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report characterises the arrival (release) process for cases entering the system.
Arrival times are defined as the earliest `scheduled` event (`/hbw/unload`) per case.
All 37 cases are fully observed within the observation window; no censoring applies.

## 2. Data Summary

| Metric | Value |
|---|---|
| Total cases | 37 |
| Inter-arrival times (IATs) | 36 |
| Observation span | 4656.44 s (~77.6 min) |
| Censored cases | 0 |

## 3. Overall IAT Statistics (no gaps removed)

| Statistic | Value (seconds) |
|---|---|
| Mean | 129.35 |
| Std Dev | 264.36 |
| CV | 2.04 |
| Median | 1.64 |
| Min | 0.51 |
| Max | 989.28 |

The very high coefficient of variation (CV = 2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a strongly bimodal distribution — arrivals occur in tight bursts separated by long idle gaps.

## 4. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a threshold of **23.26 s** (log-separation = 0.888, gap-to-burst ratio = 212.2×).

### 4.1 Intra-Burst IATs (within-burst spacing)

| Statistic | Value (seconds) |
|---|---|
| Count | 25 |
| Mean | 1.97 |
| Std Dev | 3.11 |
| CV | 1.57 |
| Median | 1.08 |
| Min | 0.51 |
| Max | 16.25 |

Cases within a burst arrive roughly 2 seconds apart (median ≈ 1 s). The distribution is modelled via empirical quantiles (n=25).

### 4.2 Inter-Burst Gaps (between-burst spacing)

| Statistic | Value (seconds) |
|---|---|
| Count | 11 |
| Mean | 418.83 |
| Std Dev | 334.42 |
| CV | 0.80 |
| Median | 416.82 |
| Min | 33.30 |
| Max | 989.28 |

Gaps between bursts average ~419 seconds (~7 minutes). The distribution is modelled via empirical quantiles (n=11).

### 4.3 Burst-Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

The burst-size distribution is categorical:

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

## 5. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The regime decomposition clearly separates 25 short IATs (≤23 s) from 11 long gaps (>23 s).
- The gap-to-burst ratio of 212× confirms two distinct regimes.
- The release rule is "open (bursty releases)" — not WIP-controlled.
- A single renewal process would poorly capture the bimodal structure (CV = 2.04).

The compound model generates arrivals as:
1. Sample a burst size K from the categorical distribution.
2. Release K cases, spaced by intra-burst IATs (empirical quantiles, mean ≈ 2 s).
3. Wait for an inter-burst gap (empirical quantiles, mean ≈ 419 s) before the next burst.

## 6. Spec Section Written

The `arrivals` section of the simulation spec has been written with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical over {1, 2, 3, 5, 9} with observed probabilities
- `intra_burst_iat`: empirical quantiles (n=25, mean=1.97 s)
- `inter_burst_gap`: empirical quantiles (n=11, mean=418.83 s)

All parameters are sourced from `extract_inter_arrival_times` with n recorded per distribution.
