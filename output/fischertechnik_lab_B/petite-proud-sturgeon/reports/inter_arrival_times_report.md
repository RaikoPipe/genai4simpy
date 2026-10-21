# Inter-Arrival Times Report — Fischertechnik Lab B

## 1. Overview

| Metric | Value |
|---|---|
| Total cases | 38 |
| Observation window | 5,189.4 s (~86.5 min) |
| Overall mean IAT | 140.25 s |
| Overall std IAT | 280.42 s |
| Overall CV | 1.999 |
| Regime detected | **Two-regime (bursty)** |

The arrival process is **bursty**: cases arrive in short bursts separated by long idle gaps. A single renewal process cannot capture this behavior (CV ≈ 2.0). The two-regime decomposition separates intra-burst spacing from inter-burst gaps.

## 2. Burst Detection

**Method**: Consecutive case releases separated by < 17.85 s (automatically computed threshold) are grouped into the same burst. This threshold cleanly separates the fast intra-burst arrivals (~2.4 s mean) from the slow inter-burst gaps (~395 s mean).

| Metric | Value |
|---|---|
| Number of bursts | 14 |
| Burst sizes | 4, 9, 4, 5, 1, 1, 1, 1, 6, 1, 1, 1, 2, 1 |
| Mean burst size | 2.714 |
| Gap-to-burst ratio | 161.5× |

## 3. Regime Decomposition

### 3.1 Intra-Burst IAT (within-burst spacing)

Time between consecutive case releases **within the same burst**.

| Statistic | Value |
|---|---|
| N (observations) | 24 |
| Mean | 2.44 s |
| Std | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |

The intra-burst IAT has CV ≈ 1.0, consistent with an approximately exponential distribution. Cases within a burst are released very quickly (median 1.44 s apart).

### 3.2 Inter-Burst Gap (between-burst spacing)

Time between the **last case of one burst** and the **first case of the next burst**.

| Statistic | Value |
|---|---|
| N (observations) | 13 |
| Mean | 394.67 s (~6.6 min) |
| Std | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s (~4.9 min) |
| Min | 32.27 s |
| Max | 1,336.65 s (~22.3 min) |

The inter-burst gap has CV ≈ 0.9, also consistent with an approximately exponential distribution. Gaps are highly variable, ranging from 32 s to over 22 minutes.

### 3.3 Burst Size Distribution

| Size | Probability |
|---|---|
| 1 | 0.5714 (8/14 bursts) |
| 2 | 0.0714 (1/14) |
| 4 | 0.1429 (2/14) |
| 5 | 0.0714 (1/14) |
| 6 | 0.0714 (1/14) |
| 9 | 0.0714 (1/14) |

Over half of all bursts (57%) consist of a single case. Larger bursts (4–9 cases) are less frequent but contribute significantly to total throughput.

## 4. Chosen Arrival Model

**Model**: `two_regime_bursts`

**Justification**:
- The automatic regime detection identified a clear two-regime structure (log separation = 0.882, gap-to-burst ratio = 161.5×).
- The overall CV of 1.999 is far too high for a simple Poisson/renewal process.
- The `control_policies.release_rule` is "open (bursty releases)" — no WIP cap controls arrivals.
- A two-regime burst model captures both the fast within-burst releases and the long idle periods between bursts.

**Implementation**:
1. Sample a burst size from the categorical distribution above.
2. Generate `burst_size - 1` intra-burst IATs from the empirical quantile distribution (mean 2.44 s).
3. After each burst, sample an inter-burst gap from the empirical quantile distribution (mean 394.67 s).

**Note**: Empirical quantile distributions are used (not parametric fits) because sample sizes are small (N=24 for intra-burst, N=13 for gaps). Parametric fitting should be deferred to the distribution-fitting agent with formal goodness-of-fit tests.

## 5. Spec Section Written

The `arrivals` section of the simulation spec has been written with:
- `model`: `two_regime_bursts`
- `burst_size`: categorical distribution over {1, 2, 4, 5, 6, 9}
- `intra_burst_iat`: empirical quantiles (24 observations)
- `inter_burst_gap`: empirical quantiles (13 observations)

All parameters sourced from `extract_inter_arrival_times` tool.
