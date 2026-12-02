# Inter-Arrival Times Report — Fischertechnik Lab A

## 1. Data Summary

| Parameter | Value |
|-----------|-------|
| Cases used (after exclusions) | 14 |
| Excluded cases | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (right-censored / incomplete) |
| Arrival timestamp column | `time:timestamp` (earliest per case = first `scheduled` transition) |
| Observation span | 1900.39 s (~31.7 min) |
| Total inter-arrival intervals | 13 |

## 2. Overall Inter-Arrival Time Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Mean IAT | 146.18 s |
| Std Dev | 271.39 s |
| Coefficient of Variation (CV) | 1.86 |
| Median | 1.48 s |
| Min | 0.51 s |
| Max | 799.96 s |

The very high CV (1.86) and the large gap between median (1.48 s) and mean (146.18 s) indicate a **bimodal arrival process**: many near-simultaneous releases punctuated by long idle periods.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using an automated threshold (18.12 s) derived from the IAT distribution.

### 3.1 Within-Burst IATs (intra-burst)

| Statistic | Value |
|-----------|-------|
| Count | 9 intervals |
| Mean | 1.11 s |
| Std Dev | 0.61 s |
| CV | 0.55 |
| Median | 0.90 s |
| Range | 0.51 – 2.36 s |

Cases within a burst arrive within seconds of each other.

### 3.2 Between-Burst Gaps (inter-burst)

| Statistic | Value |
|-----------|-------|
| Count | 4 gaps |
| Mean | 472.61 s (~7.9 min) |
| Std Dev | 299.00 s |
| CV | 0.63 |
| Median | 475.69 s |
| Range | 139.11 – 799.96 s |

Gaps between bursts range from ~2.3 min to ~13.3 min.

### 3.3 Burst Sizes

| Statistic | Value |
|-----------|-------|
| Number of bursts | 5 |
| Mean burst size | 2.80 cases |
| Observed sizes | [8, 1, 1, 2, 2] |

The first burst contains 8 cases (the initial batch at window start). The remaining 4 bursts are small (1–2 cases each).

### 3.4 Regime Separation Quality

| Metric | Value |
|--------|-------|
| Log separation | 0.962 |
| Gap-to-burst ratio | 427.4× |

The gap-to-burst ratio of 427× confirms a clear separation between the two regimes.

## 4. Chosen Arrival Model

**Model: `two_regime_bursts`**

Rationale:
- The release rule is "open (bursty releases)" — not WIP-capped.
- The CV of 1.86 and the 427× gap-to-burst ratio confirm two distinct regimes.
- A simple renewal model would conflate near-zero within-burst IATs with multi-minute gaps, producing a poor fit.

### 4.1 Model Parameters (written to spec)

| Component | Distribution | Parameters | n |
|-----------|-------------|------------|---|
| **Burst size** | Categorical | values=[1, 2, 8], probs=[0.4, 0.4, 0.2] | 5 |
| **Intra-burst IAT** | Triangular | loc=0.51, c=0.209, scale=1.85 (mean=1.11 s) | 9 |
| **Inter-burst gap** | Triangular | loc=139.11, c=0.509, scale=660.85 (mean=472.61 s) | 4 |

### 4.2 Simulation Logic

1. Sample a burst size K from the categorical distribution.
2. Generate K arrivals spaced by intra-burst IAT samples.
3. Wait an inter-burst gap before the next burst.
4. Repeat.

## 5. Caveats

1. **Small sample**: Only 5 bursts and 4 inter-burst gaps were observed. Distribution fits have high uncertainty.
2. **Initial burst of 8**: The first burst dominates the burst size distribution. In a longer observation window, the distribution may shift toward smaller sizes.
3. **Triangular fits**: Used due to small n; these are conservative parametric approximations. Consider empirical/sampled alternatives if more data becomes available.
