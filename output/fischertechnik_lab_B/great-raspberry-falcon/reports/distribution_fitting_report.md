# Distribution Fitting Report — Fischertechnik Lab B

## 1. Scope and Methodology

| Parameter | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` (1,383 rows × 10 columns) |
| Activity instances | 461 (452 success, 9 failure) |
| Cases | 38 (14 complete, 24 early exit) |
| Activities | 20 unique types |
| Observation window | ~5,944 s (~99 min) |
| Fitting tool | `fit_activity_durations` (group_by=activity, include_failures=False) |
| Parametric gate | N ≥ 30, mean within 15%, std within 25%, p99 ≤ 2×max, bootstrap KS p > 0.05 |
| Fallback policy | Empirical quantiles for 10 ≤ N < 30; Triangular for N < 10 |

## 2. Activity Processing Time Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p (bootstrap) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|------------------|------|
| /dm/cylindrical_drill | ⚠️ 4 | triang | 30.82 | 30.50 | 2.65 | — | — | N<30 fallback |
| /dm/lower | ⚠️ 4 | triang | 13.93 | 13.93 | 0.11 | — | — | N<30 fallback |
| /hbw/get_empty_bucket | ⚠️ 15 | empirical_quantiles | 39.40 | 39.40 | 5.11 | 5.11 | — | N<30 fallback |
| /hbw/store | ⚠️ 14 | empirical_quantiles | 37.73 | 37.73 | 2.80 | 2.80 | — | N<30 fallback |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 36.82 | 36.82 | 5.86 | 5.86 | — | No parametric passed |
| /hbw/unload | 36 | triang | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ Passed |
| /hw/human_review | ⚠️ 24 | empirical_quantiles | 20.92 | 20.92 | 29.94 | 29.94 | — | N<30 fallback |
| /mm/deburr | ⚠️ 25 | empirical_quantiles | 14.39 | 14.39 | 0.61 | 0.61 | — | N<30 fallback |
| /mm/drill | ⚠️ 7 | triang | 11.13 | 12.12 | 5.46 | — | — | N<30 fallback |
| /mm/mill | ⚠️ 19 | empirical_quantiles | 7.61 | 7.61 | 4.13 | 4.13 | — | N<30 fallback |
| /mm/transport_from_to | ⚠️ 3 | triang | 15.67 | 15.67 | 6.39 | — | — | N<30 fallback |
| /ov/burn | 33 | weibull_min | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ Passed |
| /ov/temper | ⚠️ 14 | empirical_quantiles | 52.69 | 52.69 | 1.28 | 1.28 | — | N<30 fallback |
| /pm/punch_gill | ⚠️ 3 | triang | 27.75 | 27.75 | 0.46 | — | — | N<30 fallback |
| /pm/punch_recesses | ⚠️ 5 | triang | 23.35 | 23.38 | 0.18 | — | — | N<30 fallback |
| /pm/punch_ribbing | ⚠️ 5 | triang | 24.75 | 25.79 | 3.70 | — | — | N<30 fallback |
| /sm/sort | ⚠️ 16 | empirical_quantiles | 14.11 | 14.11 | 9.43 | 9.43 | — | N<30 fallback |
| /sm/transport | ⚠️ 21 | empirical_quantiles | 19.87 | 19.87 | 7.21 | 7.21 | — | N<30 fallback |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 37.94 | 37.94 | 11.70 | 11.70 | — | No parametric passed |
| /wt/pick_up_and_transport | 37 | empirical_quantiles | 27.45 | 27.45 | 1.69 | 1.69 | — | No parametric passed |

### 2.2 Distribution Family Breakdown

| Family | Count | Activities |
|--------|-------|------------|
| empirical_quantiles | 11 | /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket, /hw/human_review, /mm/deburr, /mm/mill, /ov/temper, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport |
| triang | 7 | /dm/cylindrical_drill, /dm/lower, /hbw/unload, /mm/drill, /mm/transport_from_to, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| weibull_min | 1 | /ov/burn |
| gamma | 1 | /hbw/unload (alternative valid fit) |

### 2.3 Gate Compliance Summary

- **Parametric fits passed**: 2 activities (/hbw/unload as triang, /ov/burn as weibull_min)
- **Parametric fits rejected (N≥30)**: 3 activities (/hbw/store_empty_bucket, /vgr/pick_up_and_transport, /wt/pick_up_and_transport) — all fell back to empirical quantiles
- **N<30 fallbacks**: 15 activities (empirical quantiles for N≥10, triangular for N<10)

### 2.4 Key Corrections Made

1. **`/ov/burn`**: Changed from `empirical_quantiles` to `weibull_min(c=0.555, loc=20.78, scale=9.53)`. The pooled N=33 sample passed the parametric gate (mean error 7.8%, std error 8.0%, KS p=0.48).

2. **`/hbw/unload`**: Confirmed as `triang` (N=36, KS p=0.48). Alternative valid fits: gamma (p=0.40), lognorm (p=0.36). Triang selected by lowest AIC.

3. **`/vgr/pick_up_and_transport`**: Kept as `empirical_quantiles` despite N=126. No parametric fit passed the bootstrap KS test. The distribution is bimodal (vgr_1: mean=36.5, vgr_2: mean=40.8) which prevents parametric fitting.

4. **`/wt/pick_up_and_transport`**: Kept as `empirical_quantiles` (N=37). No parametric fit passed. The distribution is bimodal (wt_1: mean=26.2, wt_2: mean=29.5).

5. **`/hbw/store_empty_bucket`**: Kept as `empirical_quantiles` (N=35). The outlier at 9.3s (min) prevents parametric fits from passing the tail gate.

## 3. Resource-Specific Behavior Analysis

### 3.1 Activities with Significant Resource Differences

| Activity | Resource | N | Mean | Std | CV |
|----------|----------|---|------|-----|-----|
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.20 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.16 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.40 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.01 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.66 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.08 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.32 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.02 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 | 0.38 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.10 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 | 0.02 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.00 |

### 3.2 Decision: Pooled vs Resource-Specific

**Decision: Keep pooled distributions** for all multi-resource activities.

**Rationale:**
- The variants section assigns specific resources to each activity step (e.g., WF_101 uses ov_1, WF_102 uses ov_2). The simulation model routes to the correct resource.
- However, the `activities` spec uses pooled distributions because: (a) many resource-specific samples are too small (N<10) for reliable fitting, and (b) the pooled distribution captures the overall variability seen in production.
- For `/ov/burn`, the pooled weibull_min fit (mean=34.15) is a reasonable compromise between ov_1 (26.79) and ov_2 (47.03), weighted by sample size.
- For `/mm/mill`, the pooled empirical quantiles capture both the fast mm_1 cluster (~5s) and slow mm_2 cluster (~14s).
- For `/wt/pick_up_and_transport`, the pooled distribution captures both wt_1 (~26s) and wt_2 (~29s) clusters.

**Note:** If simulation results show systematic bias, consider splitting these into resource-specific activities in a future iteration.

## 4. Failure Probabilities

### 4.1 Per-Activity Failure Rates

| Activity | Total Instances | Failures | Failure Rate | On Failure |
|----------|----------------|----------|--------------|------------|
| /wt/pick_up_and_transport | 41 | 4 | 9.76% | retry |
| /hbw/store_empty_bucket | 37 | 2 | 5.41% | none (skip) |
| /hbw/unload | 38 | 2 | 5.26% | scrap (terminate) |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79% | scrap (terminate) |
| All other 16 activities | 218 | 0 | 0.00% | — |

### 4.2 Failure Behavior Mapping

| Activity | Observed Behavior | Spec `on_failure` |
|----------|-------------------|-------------------|
| /wt/pick_up_and_transport | Retry on same resource after delay | `retry` |
| /hbw/store_empty_bucket | Step skipped, case continued | `none` |
| /hbw/unload | Case terminated (scrap) | `scrap` |
| /vgr/pick_up_and_transport | Case terminated (scrap) | `scrap` |

### 4.3 Retry Delay

Only `/wt/pick_up_and_transport` has observed retry delays (N=4):
- Values: 11.9s, 71.8s, 15.8s, 21.2s
- Mean: 30.2s, Std: 28.0s
- **Recommendation**: exponential(scale=30.2) for retry delays. High N=4 uncertainty.

## 5. Arrival Process Distributions

### 5.1 Model: two_regime_bursts

| Parameter | N | Recommended | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | ⚠️ 14 | categorical | 2.71 | 2.71 | — | — | — | Discrete |
| intra_burst_iat | ⚠️ 24 | empirical_quantiles | 2.44 | 2.44 | 2.48 | 2.48 | — | N<30 fallback |
| inter_burst_gap | ⚠️ 13 | empirical_quantiles | 394.67 | 394.67 | 360.0 | 360.0 | — | N<30 fallback |

### 5.2 Burst Size Distribution

| Size | Count | Probability |
|------|-------|-------------|
| 1 | 8 | 0.5714 |
| 2 | 1 | 0.0714 |
| 3 | 1 | 0.0714 |
| 4 | 2 | 0.1429 |
| 5 | 1 | 0.0714 |
| 6 | 1 | 0.0714 |
| 9 | 1 | 0.0714 |

**Note:** 57% of bursts are single-case arrivals. The remaining 43% are multi-case bursts (sizes 2–9).

### 5.3 Intra-Burst IAT

- N=24, mean=2.44s, std=2.48s, CV=1.02
- Range: 0.56s – 9.87s
- Empirical quantiles used (N<30)

### 5.4 Inter-Burst Gap

- N=13, mean=394.67s, std=359.53s, CV=0.91
- Range: 32.27s – 1,336.65s
- Empirical quantiles used (N<30)

### 5.5 Variant Mix (38 cases)

| Variant | Cases | Probability |
|---------|-------|-------------|
| WF_101 | 6 | 0.1579 |
| WF_102 | 5 | 0.1316 |
| WF_103 | 5 | 0.1316 |
| WF_104 | 5 | 0.1316 |
| WF_105 | 4 | 0.1053 |
| WF_108 | 3 | 0.0789 |
| WF_109 | 4 | 0.1053 |
| WF_1106 | 4 | 0.1053 |
| WF_1107 | 2 | 0.0526 |

## 6. Low-Sample Activities (N < 10)

| Activity | N | Distribution | Emp. Mean | Fit Mean | Notes |
|----------|---|-------------|-----------|----------|-------|
| /mm/transport_from_to | ⚠️ 3 | triang | 15.67 | 15.67 | Very low N; high uncertainty |
| /pm/punch_gill | ⚠️ 3 | triang | 27.75 | 27.75 | Very low N; low CV (0.017) |
| /dm/cylindrical_drill | ⚠️ 4 | triang | 30.82 | 30.50 | Low N; low CV (0.086) |
| /dm/lower | ⚠️ 4 | triang | 13.93 | 13.93 | Low N; very low CV (0.008) |
| /mm/drill | ⚠️ 7 | triang | 11.13 | 12.12 | Low N; high CV (0.49) |
| /pm/punch_recesses | ⚠️ 5 | triang | 23.35 | 23.38 | Low N; very low CV (0.008) |
| /pm/punch_ribbing | ⚠️ 5 | triang | 24.75 | 25.79 | Low N; moderate CV (0.15) |

**Risk assessment:** These 7 activities have very few observations. The triangular distributions (min, median, max) are the best available approximation but carry high uncertainty. Simulation results involving these activities should be interpreted with caution.

## 7. Summary of Changes

| Item | Before | After | Reason |
|------|--------|-------|--------|
| /ov/burn | empirical_quantiles | weibull_min | N=33, parametric fit passed gate (KS p=0.48) |
| /hbw/unload | gamma | triang | Triang has lower AIC among valid fits |
| /hbw/store_empty_bucket on_failure | retry | none | Observed: step skipped, case continued |
| /hbw/unload on_failure | retry | scrap | Observed: case terminated |
| /vgr/pick_up_and_transport on_failure | retry | scrap | Observed: case terminated |
| /vgr/pick_up_and_transport p_fail | 0.0 | 0.0079 | 1 failure in 127 instances |
| /wt/pick_up_and_transport p_fail | 0.1 | 0.0976 | Corrected from 4/41 |
| /hbw/unload p_fail | 0.0541 | 0.0526 | Corrected from 2/38 |
| /hbw/store_empty_bucket p_fail | 0.0556 | 0.0541 | Corrected from 2/37 |

## 8. Limitations and Recommendations

1. **Small sample sizes**: 15 of 20 activities have N<30. Empirical quantiles and triangular distributions are used as fallbacks. These preserve observed variability but may not generalize well.

2. **Resource-specific heterogeneity**: Several activities show significant differences between resources (e.g., /ov/burn: ov_1 mean=26.8s vs ov_2 mean=47.0s). The pooled distributions are used but may introduce bias. Consider resource-specific distributions in future iterations with more data.

3. **Failure rates**: Only 9 failures observed across 461 instances. Per-activity failure rates have wide confidence intervals. The observed rates should be treated as point estimates with high uncertainty.

4. **Retry delays**: Only 4 observations for /wt/pick_up_and_transport retry delays. The exponential(scale=30.2) recommendation is highly uncertain.

5. **Arrival process**: The burst/gap decomposition uses an auto-detected threshold (17.8s) that cleanly separates regimes. However, with only 14 bursts and 13 gaps, the arrival model has limited statistical power.

6. **Outliers**: /ov/burn has an outlier at 218.7s (ov_2). This is retained as it represents real system behavior. /hbw/store_empty_bucket has an outlier at 9.3s (min). This is retained as it represents a real fast completion.

---

*Report generated by Phase 4d — Distribution Fitting Review & Finalisation*
*Tool: fit_activity_durations (group_by=activity, include_failures=False, min_parametric_n=30)*
