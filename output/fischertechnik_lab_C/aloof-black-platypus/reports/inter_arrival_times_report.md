# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

Case arrivals were extracted from the event log using `scheduled` rows of the first activity (`/hbw/unload`). The earliest timestamp per case (arrival time) was used, with no censored cases excluded (initial WIP = 0).

| Metric | Value |
|---|---|
| Total cases | 37 |
| Observation window | 4656.4 s (~77.6 min) |
| Inter-arrival times computed | 36 |

## 2. Overall IAT Distribution (No Gaps Removed)

The overall inter-arrival time distribution is highly bimodal (CV = 2.04), reflecting the bursty release pattern.

| Statistic | Value (seconds) |
|---|---|
| Mean | 129.35 |
| Std Dev | 264.36 |
| CV | 2.04 |
| Median | 1.64 |
| Min | 0.51 |
| Max | 989.28 |

The high coefficient of variation and the large gap between median (1.64 s) and mean (129.35 s) indicate a **two-regime arrival process**: short intra-burst intervals mixed with long inter-burst gaps.

## 3. Regime Decomposition

The algorithm identified **two distinct regimes** using a data-driven threshold of 23.26 s (log-separation = 0.888, gap-to-burst ratio = 212.2×).

### 3.1 Intra-Burst IATs (25 observations)

Short intervals between consecutive cases within the same burst.

| Statistic | Value (seconds) |
|---|---|
| Count | 25 |
| Mean | 1.97 |
| Std Dev | 3.11 |
| CV | 1.57 |
| Median | 1.08 |
| Min | 0.51 |
| Max | 16.25 |

### 3.2 Inter-Burst Gaps (11 observations)

Long intervals between bursts.

| Statistic | Value (seconds) |
|---|---|
| Count | 11 |
| Mean | 418.83 |
| Std Dev | 334.42 |
| CV | 0.80 |
| Median | 416.82 |
| Min | 33.30 |
| Max | 989.28 |

### 3.3 Burst-Size Distribution (12 bursts)

| Burst Size | Frequency | Probability |
|---|---|---|
| 1 | 4 | 0.333 |
| 2 | 3 | 0.250 |
| 3 | 1 | 0.083 |
| 5 | 3 | 0.250 |
| 9 | 1 | 0.083 |
| **Mean** | — | **3.08** |

Burst sizes: [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3]

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **Two-regime detection**: The IAT distribution has CV = 2.04 with a clear bimodal structure. The algorithm's regime decomposition finds 12 bursts separated by long gaps (mean 418.8 s) with short intra-burst intervals (mean 2.0 s). The gap-to-burst ratio of 212× confirms strong separation.

2. **Release rule**: The control policy specifies `"open (bursty releases)"` — not WIP-capped — confirming that arrivals are externally driven in bursts rather than gated by system capacity.

3. **Consistency with extraction plan**: The topology report independently identified 12 bursts with consistent burst IAT (~2 s) and gap IAT (~419 s) across all variants, matching the decomposition results.

### Model Parameters (written to spec)

- **Burst size**: Categorical distribution over {1, 2, 3, 5, 9} with probabilities {0.333, 0.250, 0.083, 0.250, 0.083}
- **Intra-burst IAT**: Empirical quantiles (25 observations, mean 1.97 s)
- **Inter-burst gap**: Empirical quantiles (11 observations, mean 418.83 s)

All distributions use empirical quantiles to preserve the observed variability without parametric assumptions. This is appropriate given the small sample sizes (n=11 for gaps, n=25 for intra-burst IATs, n=12 for burst sizes).

## 5. Simulation Implementation Notes

To simulate arrivals:
1. Sample a gap from `inter_burst_gap` to determine when the next burst arrives.
2. Sample a burst size `k` from `burst_size`.
3. Generate `k` case arrivals, spacing consecutive arrivals within the burst using `intra_burst_iat`.
4. Each arriving case is assigned a variant according to the variant mix probabilities (defined in the `variants` spec section).
