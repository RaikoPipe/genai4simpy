# Inter-Arrival Times Report

## 1. Scope and Data

| Property | Value |
|---|---|
| Cases (workpieces) | 37 |
| First activity | `/hbw/unload` |
| Arrival definition | `time:timestamp` of `scheduled` row for `/hbw/unload` per case |
| Censored cases excluded | None (initial WIP = 0) |
| Observation span | 4,656.4 s |
| Inter-arrival times computed | 36 |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

The overall IAT distribution mixes two distinct regimes (within-burst spacing and between-burst gaps). These statistics describe the raw arrival process without any gap removal.

| Statistic | Value |
|---|---|
| Mean IAT | 129.35 s |
| Std Dev | 264.36 s |
| Coefficient of Variation (CV) | 2.04 |
| Median | 1.64 s |
| Min | 0.51 s |
| Max | 989.28 s |

The very high CV (2.04) and the large gap between median (1.64 s) and mean (129.35 s) indicate a **bimodal arrival process**: most arrivals are tightly clustered (within bursts), separated by long idle gaps.

## 3. Regime Decomposition (Two-Regime Burst Model)

The `extract_inter_arrival_times` tool identified a **two_regime** decomposition with a separation threshold of 23.26 s (log-separation = 0.888, gap-to-burst ratio = 212.2×).

### 3.1 Within-Burst IAT (Intra-Burst Spacing)

| Statistic | Value |
|---|---|
| Count (n) | 25 |
| Mean | 1.97 s |
| Std Dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Within-burst IATs represent the spacing between consecutive cases arriving in the same burst. The distribution is stored as **empirical_quantiles** (n=25) due to the small sample size.

### 3.2 Between-Burst Gap IAT (Inter-Burst Gaps)

| Statistic | Value |
|---|---|
| Count (n) | 11 |
| Mean | 418.83 s |
| Std Dev | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Min | 33.30 s |
| Max | 989.28 s |

Inter-burst gaps represent the idle periods between arrival bursts. The CV of 0.80 suggests moderate variability. The distribution is stored as **empirical_quantiles** (n=11) due to the very small sample size.

### 3.3 Burst Size Distribution

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Observed sizes | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |

The burst size is modeled as a **categorical** distribution:

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Rationale

1. **High CV (2.04)**: The overall IAT coefficient of variation far exceeds 1.0, indicating a non-renewal process.
2. **Clear bimodal separation**: The gap-to-burst ratio of 212× and log-separation of 0.888 confirm two distinct regimes.
3. **Burst structure**: 12 bursts with sizes ranging from 1 to 9 cases, with tight within-burst spacing (~2 s) and long between-burst gaps (~419 s).
4. **Control policy**: The `release_rule` is "open (bursty releases)" — not WIP-capped — confirming an open arrival process.

### Simulation Implementation

The arrival process should be simulated as:

1. Generate the time until the next burst using the `inter_burst_gap` distribution (empirical quantiles, mean 418.8 s).
2. At each burst arrival, sample the burst size from the `burst_size` categorical distribution (mean 3.08).
3. Within each burst, space individual case arrivals using the `intra_burst_iat` distribution (empirical quantiles, mean 1.97 s).

### Distribution Choice Justification

All three distributions use **empirical_quantiles** rather than parametric families (Exponential, Weibull, etc.) because:

- **Gap IAT**: Only 11 observations — too few for reliable parametric fitting.
- **Burst IAT**: Only 25 observations — borderline for parametric fitting.
- **Burst size**: Only 12 bursts — categorical is the most faithful representation.

Empirical quantiles preserve the observed variability without imposing parametric assumptions on small samples.

## 5. Risk Notes

- **Small samples**: Only 12 bursts and 11 gaps were observed. The gap IAT distribution has high uncertainty.
- **Outlier burst**: One burst of 9 cases is an outlier compared to the median burst size of 2. This may represent a data artifact or a genuine operational pattern.
- **Short observation window**: ~5,460 s of data may not capture the full range of inter-burst gap variability.
- **No censored cases**: All 37 cases entered the system during the observation window (initial WIP = 0), so no left-censoring correction was needed.
