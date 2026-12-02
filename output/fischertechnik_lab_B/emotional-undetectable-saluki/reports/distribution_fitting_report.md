# Distribution Fitting Report — Fischertechnik Lab

## 1. Overview

| Metric | Value |
|--------|-------|
| Total activity instances | 461 |
| Unique activities | 20 |
| Unique resources | 15 |
| Cases | 38 |
| Overall failure rate | 9/461 = 1.95% |
| Fitting tool | `fit_activity_durations` (group_by=activity, min_parametric_n=30) |
| Resource-specific checks | `fit_activity_durations` (group_by=activity_resource) |

## 2. Gate Criteria

A parametric family is used **only** when ALL conditions hold:
- **N ≥ 30** (minimum sample size for parametric recommendation)
- **Theoretical mean within 15%** of empirical mean
- **Theoretical std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail constraint)
- **Parametric-bootstrap KS test** (Lilliefors-type: parameters re-estimated in every bootstrap sample, B=99) does **not reject at α=0.05**

Otherwise the recommendation is:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang(min, median, max)** for N < 10

## 3. Activity Service Time Distributions

### 3.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | ⚠️ 4 | triang | 32.00 | 31.70 | 2.95 | — | — | N<10: triang fallback |
| /dm/lower | ⚠️ 4 | triang | 16.10 | 16.39 | 2.05 | — | — | N<10: triang fallback |
| /hbw/get_empty_bucket | ⚠️ 15 | empirical_quantiles | 40.44 | 40.44 | 5.23 | 5.23 | — | N<30: empirical fallback |
| /hbw/store | ⚠️ 14 | empirical_quantiles | 38.95 | 38.95 | 2.82 | 2.82 | — | N<30: empirical fallback |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 38.06 | 38.06 | 6.03 | 6.03 | — | No parametric passed KS |
| /hbw/unload | 36 | triang | 41.14 | 41.11 | 5.74 | 5.44 | 0.43 | ✅ PASSED |
| /hw/human_review | 30 | empirical_quantiles | 17.90 | 17.90 | 28.05 | 28.05 | — | No parametric passed gate |
| /mm/deburr | ⚠️ 25 | empirical_quantiles | 15.68 | 15.68 | 0.86 | 0.86 | — | N<30: empirical fallback |
| /mm/drill | ⚠️ 7 | triang | 12.21 | 13.27 | 5.62 | — | — | N<10: triang fallback |
| /mm/mill | ⚠️ 19 | empirical_quantiles | 8.76 | 8.76 | 4.11 | 4.11 | — | N<30: empirical fallback |
| /mm/transport_from_to | ⚠️ 3 | triang | 16.62 | 16.62 | 6.24 | — | — | N<10: triang fallback |
| /ov/burn | 33 | empirical_quantiles | 35.28 | 35.28 | 33.85 | 33.85 | — | No parametric passed gate |
| /ov/temper | ⚠️ 14 | empirical_quantiles | 53.62 | 53.62 | 1.44 | 1.44 | — | N<30: empirical fallback |
| /pm/punch_gill | ⚠️ 3 | triang | 29.65 | 29.65 | 1.94 | — | — | N<10: triang fallback |
| /pm/punch_recesses | ⚠️ 5 | triang | 24.74 | 24.81 | 0.71 | — | — | N<10: triang fallback |
| /pm/punch_ribbing | ⚠️ 5 | triang | 25.77 | 26.85 | 3.79 | — | — | N<10: triang fallback |
| /sm/sort | ⚠️ 16 | empirical_quantiles | 15.64 | 15.64 | 9.34 | 9.34 | — | N<30: empirical fallback |
| /sm/transport | ⚠️ 21 | empirical_quantiles | 21.12 | 21.12 | 7.10 | 7.10 | — | N<30: empirical fallback |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 39.92 | 39.92 | 11.33 | 11.33 | — | No parametric passed KS |
| /wt/pick_up_and_transport | 37 | gamma | 31.09 | 31.08 | 1.78 | 2.06 | 0.21 | ✅ PASSED |

**Legend:**
- ✅ PASSED: parametric fit passed all gate criteria
- ⚠️: N < 30 (low-sample warning)
- "—" for empirical_quantiles: no KS test (table is the sample's own CDF)
- "—" for triang: no parametric fit attempted (N < 10)

### 3.2 Parametric Fits That Passed Gate (2/20)

| Activity | Family | Parameters | Emp. mean | Fit mean | Emp. std | Fit std | KS p |
|----------|--------|-----------|-----------|----------|----------|---------|------|
| /hbw/unload | triang | c=0.0, loc=33.42, scale=23.08 | 41.14 | 41.11 | 5.74 | 5.44 | 0.43 |
| /wt/pick_up_and_transport | gamma | a=0.852, loc=29.18, scale=2.23 | 31.09 | 31.08 | 1.78 | 2.06 | 0.21 |

### 3.3 Activities with N ≥ 30 but No Parametric Fit Passed (3/20)

| Activity | N | Reason for Fallback |
|----------|---|-------------------|
| /hbw/store_empty_bucket | 35 | Bimodal data (one outlier at 9.39s); norm/gamma rejected by KS (p=0.01) |
| /hw/human_review | 30 | Extreme skew (CV=1.57); gamma mean error 32.5%, weibull mean error 328% |
| /ov/burn | 33 | Extreme outlier (219.82s); lognorm std error 52%, expon rejected by KS |
| /vgr/pick_up_and_transport | 126 | Bimodal (vgr_1 vs vgr_2); triang rejected by KS (p=0.01), norm rejected (p=0.01) |

### 3.4 Low-Sample Activities (N < 10) — Triangular Fallback (7/20)

| Activity | N | Min | Median | Max | Triang mean |
|----------|---|-----|--------|-----|-------------|
| /dm/cylindrical_drill | 4 | 27.73 | 32.88 | 34.50 | 31.70 |
| /dm/lower | 4 | 14.81 | 15.22 | 19.15 | 16.39 |
| /mm/drill | 7 | 6.12 | 16.27 | 17.42 | 13.27 |
| /mm/transport_from_to | 3 | 12.99 | 13.03 | 23.82 | 16.62 |
| /pm/punch_gill | 3 | 28.28 | 28.81 | 31.86 | 29.65 |
| /pm/punch_recesses | 5 | 23.93 | 24.61 | 25.89 | 24.81 |
| /pm/punch_ribbing | 5 | 23.96 | 24.06 | 32.54 | 26.85 |

## 4. Resource-Specific Duration Splits

Three activities show **statistically significant** resource-level duration differences (Welch's t-test, p<0.05, Cohen's d>0.5). The spec uses **pooled distributions** as the primary entry, with resource-specific distributions available via `resource_specific` annotations.

### 4.1 /mm/mill (SPLIT: mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | Distribution |
|----------|---|----------|---------|--------------|
| mm_1 | 15 | 6.96 | 2.24 | empirical_quantiles |
| mm_2 | ⚠️ 4 | 15.54 | 0.34 | triang |

**Test:** Welch's t = −14.29, p < 0.001, Cohen's d = 5.27. **Very large effect.** mm_2 is ~2.2× slower than mm_1.

### 4.2 /wt/pick_up_and_transport (SPLIT: wt_1 vs wt_2)

| Resource | N | Mean (s) | Std (s) | Distribution | Failure p |
|----------|---|----------|---------|--------------|-----------|
| wt_1 | 23 | 29.84 | 0.68 | empirical_quantiles | 0.1481 |
| wt_2 | ⚠️ 14 | 33.14 | 0.80 | empirical_quantiles | 0.0 |

**Test:** Welch's t = −29.84, p < 0.001, Cohen's d = 8.31. **Extremely large effect.** wt_2 is ~11% slower. All failures (4/27) occur on wt_1.

### 4.3 /sm/transport (SPLIT: sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | Distribution |
|----------|---|----------|---------|--------------|
| sm_1 | 13 | 24.43 | 7.27 | empirical_quantiles |
| sm_2 | ⚠️ 8 | 15.97 | 0.64 | triang |

**Test:** Welch's t = 4.24, p = 0.001, Cohen's d = 1.66. **Large effect.** sm_1 is ~53% slower than sm_2.

### 4.4 Activities Tested but Pooled

| Activity | Resource 1 (mean, n) | Resource 2 (mean, n) | p-value | Cohen's d | Decision |
|----------|---------------------|---------------------|---------|-----------|----------|
| /vgr/pick_up_and_transport | vgr_1: 38.82s (84) | vgr_2: 42.11s (42) | 0.011 | 0.41 | POOL (small effect) |
| /ov/burn | ov_1: 27.98s (21) | ov_2: 48.04s (12) | 0.227 | 0.52 | POOL (not significant) |
| /mm/deburr | mm_1: 15.72s (21) | mm_2: 15.47s (4) | 0.584 | 0.18 | POOL (no difference) |
| /sm/sort | sm_1: 18.34s (10) | sm_2: 11.15s (6) | 0.063 | 0.95 | POOL (borderline, low n) |

## 5. Arrival Process Distributions

**Model:** `two_regime_bursts` (confirmed by decomposition: gap-to-burst ratio = 161.5×, CV = 1.999)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | ⚠️ 14 | categorical {1,2,4,5,6,9} | 2.71 | 2.71 | — | — | — | Discrete: empirical frequencies |
| intra_burst_iat | ⚠️ 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | N<30: empirical fallback |
| inter_burst_gap | ⚠️ 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | N<30: empirical fallback |

**Burst size distribution:** categorical with values [1, 2, 4, 5, 6, 9] and probabilities [0.571, 0.071, 0.143, 0.071, 0.071, 0.071].

**Rationale for empirical fallbacks:** All arrival parameters have N < 30. The intra-burst IAT (N=24) and inter-burst gap (N=13) are too small for reliable parametric fitting. The burst size is discrete and best modeled as categorical.

## 6. Failure Probabilities

| Activity | Attempts | Failures | Failure p | Resources Affected |
|----------|----------|----------|-----------|-------------------|
| /hbw/unload | 38 | 2 | 5.26% | hbw_2 |
| /hbw/store_empty_bucket | 37 | 2 | 5.41% | hbw_2 |
| /wt/pick_up_and_transport | 41 | 4 | 9.76% | wt_1 only (4/27) |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79% | vgr_1 |
| **Total** | **461** | **9** | **1.95%** | — |

**Note:** All failures on /wt/pick_up_and_transport occur on wt_1 (4/27). wt_2 has zero failures (0/14). Insufficient failure data to fit a separate retry delay distribution. Failures are modeled as retry-on-same-resource.

## 7. Corrections Made During Review

1. **`/wt/pick_up_and_transport`**: Updated from `empirical_quantiles` to `gamma` (a=0.852, loc=29.18, scale=2.23). The pooled fit (N=37) passes all gate criteria: mean error 0.02%, std error 15.9%, KS p=0.21. This is the only activity where the pooled parametric fit improved over the previous empirical fallback.

2. **`/wt/pick_up_and_transport` failure_probability**: Corrected from 0.1481 (wt_1-specific) to 0.0976 (pooled: 4/41 attempts).

3. **`/sm/transport` quantiles**: Updated to pooled quantile table (N=21) from fresh fit.

4. **`/mm/mill` quantiles**: Updated to pooled quantile table (N=19) from fresh fit.

## 8. Summary Statistics

| Category | Count | Percentage |
|----------|-------|------------|
| Parametric fits (passed gate) | 2 | 10% |
| Empirical quantiles (N ≥ 10) | 11 | 55% |
| Triangular fallback (N < 10) | 7 | 35% |
| **Total activities** | **20** | **100%** |

| Category | Count |
|----------|-------|
| Activities with N ≥ 30 | 5 |
| Activities with 10 ≤ N < 30 | 8 |
| Activities with N < 10 | 7 |

## 9. Assumptions

1. Service times are extracted from `operation_end_time − time:timestamp` on start rows (planned duration), not from lifecycle start-to-complete intervals.
2. Three activities use resource-specific distributions due to statistically significant duration differences: /mm/mill, /wt/pick_up_and_transport, /sm/transport.
3. Activities without significant resource differences are pooled across resources within the same class.
4. Failures are modeled as retry-on-same-resource with no separate retry delay distribution (insufficient data).
5. Outliers are retained as real process variability unless a documented data defect is identified.
6. Low-sample groups (N<10) use triangular distributions bounded by observed min/median/max.
7. The arrival process uses empirical quantiles for all components due to small sample sizes (N < 30 for all arrival parameters).
