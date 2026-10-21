# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report characterizes the arrival (release) process for workpieces entering the system.
Arrival is defined as the **first activity start** (`/hbw/unload`) for each case.

| Metric | Value |
|---|---|
| Total cases | 37 |
| Observation window | ~77.6 min (4656 s) |
| Overall mean IAT | 129.35 s |
| Overall std IAT | 264.36 s |
| Overall CV | 2.04 |
| Median IAT | 1.64 s |
| Min IAT | 0.51 s |
| Max IAT | 989.28 s |

The very high coefficient of variation (CV = 2.04) and the large gap between the median (1.64 s) and the mean (129.35 s) indicate a **strongly bursty arrival process**, not a Poisson/renewal process.

## 2. Regime Decomposition

The `extract_inter_arrival_times` tool automatically decomposed the IAT distribution into two regimes using a data-driven threshold (23.26 s). The decomposition confirms a **two-regime burst structure**:

### 2.1 Intra-Burst IATs (within-burst spacing)

| Statistic | Value |
|---|---|
| Count | 25 inter-arrival times |
| Mean | 1.97 s |
| Std | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Range | 0.51 – 16.25 s |

Within bursts, workpieces arrive very quickly, typically within 1–2 seconds of each other.

### 2.2 Inter-Burst Gaps (between-burst spacing)

| Statistic | Value |
|---|---|
| Count | 11 gaps |
| Mean | 418.83 s (~7.0 min) |
| Std | 334.42 s |
| CV | 0.80 |
| Median | 416.82 s |
| Range | 33.30 – 989.28 s |

Between bursts, the system experiences long idle periods averaging ~7 minutes.

### 2.3 Burst Sizes

| Statistic | Value |
|---|---|
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst sizes observed | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |
| Min | 1 |
| Max | 9 |

The burst size distribution is categorical:

| Burst Size | Probability |
|---|---|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

### 2.4 Regime Separation Quality

- **Log separation**: 0.888 (good separation between regimes)
- **Gap-to-burst ratio**: 212.2× (inter-burst gaps are ~212× larger than intra-burst IATs)
- **Detection threshold**: 23.26 s (automatically determined)

## 3. Chosen Arrival Model

**Model: `two_regime_bursts`**

### Justification

1. **CV = 2.04** — far above the CV = 1.0 expected for a Poisson process
2. **Two distinct regimes** — intra-burst IATs (mean 1.97 s) vs. inter-burst gaps (mean 418.83 s) are separated by a factor of ~212×
3. **Log separation = 0.888** — strong bimodal separation in log space
4. **Median (1.64 s) << Mean (129.35 s)** — classic signature of bursty arrivals
5. **control_policies.release_rule = "open (bursty releases)"** — confirms no WIP cap controls arrivals

### Model Parameters (written to spec)

The simulation will generate arrivals as follows:

1. **Burst size**: Drawn from a categorical distribution over {1, 2, 3, 5, 9} with probabilities {0.3333, 0.25, 0.0833, 0.25, 0.0833}
2. **Inter-burst gap**: Drawn from empirical quantiles (mean 418.83 s, n=11)
3. **Intra-burst IAT**: Drawn from empirical quantiles (mean 1.97 s, n=25)

### Why Empirical Quantiles

With small sample sizes (n=11 for gaps, n=25 for intra-burst IATs), parametric fitting is unreliable. Empirical quantile distributions preserve the observed variability without imposing potentially incorrect parametric assumptions. The distribution-fitting agent may later refine these with parametric fits if justified by goodness-of-fit tests.

## 4. Variant Mix

The single global arrival stream is split into 9 process-model variants according to observed proportions:

| Variant | Proportion |
|---|---|
| WF_1106 | 16.2% |
| WF_102 | 13.5% |
| WF_103 | 13.5% |
| WF_104 | 8.1% |
| WF_105 | 10.8% |
| WF_109 | 8.1% |
| WF_101 | 10.8% |
| WF_108 | 8.1% |
| WF_1107 | 10.8% |

## 5. Key Assumptions

1. **No censored cases** — `initial_state.wip_at_start = 0`, so all 37 cases are included.
2. **Single arrival stream** — one global burst process feeds all variants; variant assignment is probabilistic.
3. **No WIP cap** — arrivals are not controlled by in-process inventory limits.
4. **Burst threshold** — the tool's automatic threshold of 23.26 s was used (consistent with the extraction plan's 60 s guideline; the data-driven threshold is more precise).
