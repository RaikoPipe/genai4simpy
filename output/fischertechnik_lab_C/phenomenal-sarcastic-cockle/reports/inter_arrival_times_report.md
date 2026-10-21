# Inter-Arrival Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of the arrival (release) process for the Fischertechnik Lab C manufacturing simulation. The arrival process is **bursty** (not Poisson): cases arrive in clusters separated by long idle periods.

**Data source**: `eventlog_cleaned.parquet` — 37 cases, 9 product variants.
**Arrival definition**: `scheduled` transitions of `/hbw/unload` (first activity for each case).
**Censoring**: No left-censored cases (system was empty at window start; `wip_at_start = 0`).

## 2. Overall Inter-Arrival Time Statistics

| Statistic | Value |
|-----------|-------|
| Cases | 37 |
| IAT observations | 36 |
| Time span | 4,656.4 s (~77.6 min) |
| Mean IAT | 129.3 s |
| Std dev | 264.4 s |
| Coefficient of variation (CV) | 2.04 |
| Median | 1.64 s |
| Min | 0.51 s |
| Max | 989.3 s |

The very high CV (2.04) and the large gap between median (1.64 s) and mean (129.3 s) confirm a **bimodal arrival process**: short inter-arrival times within bursts mixed with long gaps between bursts.

## 3. Regime Decomposition

The `extract_inter_arrival_times` tool identified a **two-regime** structure using a data-driven threshold of 23.3 s (automatically computed). The gap-to-burst ratio is 212×, confirming strong separation between regimes.

### 3.1 Within-Burst Inter-Arrival Times (Intra-Burst IAT)

| Statistic | Value |
|-----------|-------|
| Observations | 25 |
| Mean | 1.97 s |
| Std dev | 3.11 s |
| CV | 1.57 |
| Median | 1.08 s |
| Min | 0.51 s |
| Max | 16.25 s |

Within bursts, cases arrive rapidly, typically 1–2 seconds apart. The distribution is right-skewed (mean > median) due to a few longer within-burst gaps.

**Fitted distribution**: Empirical quantiles (21 quantile points, n=25).

### 3.2 Between-Burst Gaps (Inter-Burst Gap)

| Statistic | Value |
|-----------|-------|
| Observations | 11 |
| Mean | 418.8 s (~6.98 min) |
| Std dev | 334.4 s |
| CV | 0.80 |
| Median | 416.8 s |
| Min | 33.3 s |
| Max | 989.3 s (~16.5 min) |

Gaps between bursts average ~7 minutes. The CV of 0.80 suggests moderate variability. The minimum gap (33.3 s) is well above the within-burst IAT range, confirming the burst boundary.

**Fitted distribution**: Empirical quantiles (21 quantile points, n=11).

### 3.3 Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 12 |
| Mean burst size | 3.08 cases |
| Observed sizes | [9, 1, 5, 5, 2, 2, 2, 1, 1, 5, 1, 3] |
| Min | 1 |
| Max | 9 |

**Fitted distribution**: Categorical (discrete)

| Burst size | Probability |
|------------|-------------|
| 1 | 0.3333 |
| 2 | 0.2500 |
| 3 | 0.0833 |
| 5 | 0.2500 |
| 9 | 0.0833 |

The most common burst sizes are 1 (single arrivals) and 2, with occasional larger bursts of 5 or 9 cases.

## 4. Chosen Arrival Model

**Model**: `two_regime_bursts`

**Rationale**:
- The `extract_inter_arrival_times` tool classified the regime as `two_regime` based on:
  - Gap-to-burst ratio of 212× (long gaps vs. short within-burst IATs)
  - Clear bimodal distribution with CV = 2.04
  - 12 distinct bursts identified via threshold analysis
- The release rule in `control_policies` is "open (bursty releases)" — no WIP cap controls arrivals
- A simple renewal process would fail to capture the burst structure and would severely misrepresent both the short-term (within-burst) and long-term (between-burst) dynamics

### Model Structure

```
Simulation time → [Gap] → Burst of k cases → [Gap] → Burst of k cases → ...
                     ↑            ↑
               inter_burst_gap  burst_size (categorical)
                                intra_burst_iat (empirical)
```

1. **Inter-burst gap**: Sample from empirical quantile distribution (mean 418.8 s, n=11)
2. **Burst size**: Sample from categorical distribution over {1, 2, 3, 5, 9}
3. **Within-burst IAT**: For each consecutive pair within a burst, sample from empirical quantile distribution (mean 1.97 s, n=25)
4. **Variant selection**: At each arrival, select variant from the 9-product mix (see Section 5)

## 5. Variant Mix

Variant probabilities are derived from case-level proportions across all 37 cases:

| Variant | Cases | Probability |
|---------|-------|-------------|
| WF_101 | 4 | 0.1081 |
| WF_102 | 5 | 0.1351 |
| WF_103 | 5 | 0.1351 |
| WF_104 | 3 | 0.0811 |
| WF_105 | 4 | 0.1081 |
| WF_108 | 3 | 0.0811 |
| WF_109 | 3 | 0.0811 |
| WF_1106 | 6 | 0.1622 |
| WF_1107 | 4 | 0.1081 |
| **Total** | **37** | **1.0000** |

WF_1106 is the most common variant (16.2%), while WF_104, WF_108, and WF_109 are the least common (8.1% each).

## 6. Spec Parameters Written

The following parameters have been written to the simulation spec (`arrivals` section):

- **model**: `two_regime_bursts`
- **burst_size**: categorical over {1, 2, 3, 5, 9} with probabilities [0.3333, 0.25, 0.0833, 0.25, 0.0833]
- **intra_burst_iat**: empirical_quantiles (21 points, mean 1.97 s, n=25)
- **inter_burst_gap**: empirical_quantiles (21 points, mean 418.8 s, n=11)

## 7. Limitations and Notes

1. **Small sample sizes**: Only 11 inter-burst gaps and 25 within-burst IATs were observed. Empirical quantiles are used instead of parametric fits to avoid overfitting with small n.
2. **Single observation window**: The 12 bursts span ~78 minutes. Longer observation windows may reveal different burst patterns.
3. **No left censoring**: The system was confirmed empty at the start (`wip_at_start = 0`), so all 37 cases represent genuine arrivals within the observation window.
4. **Burst size tail**: The maximum burst size of 9 is based on a single observation. Larger bursts may occur but were not observed.
