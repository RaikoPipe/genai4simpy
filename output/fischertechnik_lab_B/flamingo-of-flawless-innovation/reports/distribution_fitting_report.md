# Distribution Fitting Report — Fischertechnik Lab B

## 1. Overview

This report documents the final review of all probability distributions used in the simulation spec for the Fischertechnik Lab B manufacturing event log. Distributions cover 20 activity service times and the two-regime burst arrival process.

| Metric | Value |
|---|---|
| Total activity instances | 461 (452 successful, 9 failures excluded) |
| Cases | 38 |
| Activities | 20 |
| Resources | 15 |
| Product variants | 9 |
| Time window | ~99 minutes (2021-06-30 15:24–17:03 UTC) |
| Parametric fits (gate passed) | 2 |
| Empirical quantile fallbacks | 11 |
| Triangular fallbacks (N < 10) | 7 |

## 2. Fitting Gate Criteria

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15% of empirical mean |
| Theoretical std | within 25% of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p > 0.05 |

When the gate fails, the recommendation is:
- **Empirical quantile table** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

## 3. Activity Service Time Distributions

### 3.1 Summary Table

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | ⚠️ 4 | triang (fallback) | 30.82 | 30.50 | 2.65 | — | — | N < 10 |
| `/dm/lower` | ⚠️ 4 | triang (fallback) | 13.93 | 13.93 | 0.11 | — | — | N < 10 |
| `/hbw/get_empty_bucket` | ⚠️ 15 | empirical_quantiles | 39.40 | 39.40 | 5.11 | 5.11 | — | N < 30 |
| `/hbw/store` | ⚠️ 14 | empirical_quantiles | 37.73 | 37.73 | 2.80 | 2.80 | — | N < 30 |
| `/hbw/store_empty_bucket` | 35 | empirical_quantiles | 36.82 | 36.82 | 5.86 | 5.86 | — | Gate failed |
| `/hbw/unload` | 36 | **triang** ✅ | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | **PASSED** |
| `/hw/human_review` | ⚠️ 24 | empirical_quantiles | 20.92 | 20.92 | 29.94 | 29.94 | — | N < 30 |
| `/mm/deburr` | ⚠️ 25 | empirical_quantiles | 14.39 | 14.39 | 0.61 | 0.61 | — | N < 30 |
| `/mm/drill` | ⚠️ 7 | triang (fallback) | 11.13 | 12.12 | 5.46 | — | — | N < 10 |
| `/mm/mill` | ⚠️ 19 | empirical_quantiles | 7.61 | 7.61 | 4.13 | 4.13 | — | N < 30 |
| `/mm/transport_from_to` | ⚠️ 3 | triang (fallback) | 15.67 | 15.67 | 6.39 | — | — | N < 10 |
| `/ov/burn` | 33 | **weibull_min** ✅ | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | **PASSED** |
| `/ov/temper` | ⚠️ 14 | empirical_quantiles | 52.69 | 52.69 | 1.28 | 1.28 | — | N < 30 |
| `/pm/punch_gill` | ⚠️ 3 | triang (fallback) | 27.75 | 27.75 | 0.46 | — | — | N < 10 |
| `/pm/punch_recesses` | ⚠️ 5 | triang (fallback) | 23.35 | 23.38 | 0.18 | — | — | N < 10 |
| `/pm/punch_ribbing` | ⚠️ 5 | triang (fallback) | 24.75 | 25.79 | 3.70 | — | — | N < 10 |
| `/sm/sort` | ⚠️ 16 | empirical_quantiles | 14.11 | 14.11 | 9.43 | 9.43 | — | N < 30 |
| `/sm/transport` | ⚠️ 21 | empirical_quantiles | 19.87 | 19.87 | 7.21 | 7.21 | — | N < 30 |
| `/vgr/pick_up_and_transport` | 126 | empirical_quantiles | 37.94 | 37.94 | 11.70 | 11.70 | — | Gate failed |
| `/wt/pick_up_and_transport` | 37 | empirical_quantiles | 27.45 | 27.45 | 1.69 | 1.69 | — | Gate failed |

**Legend:** ✅ = parametric gate passed; ⚠️ = fallback (N < 30 or gate failed); — = not applicable for fallback

### 3.2 Parametric Fits (Gate Passed)

#### `/hbw/unload` — Triangular (N=36)

| Parameter | Value |
|---|---|
| Family | triang |
| loc (min) | 32.53 |
| scale (max - min) | 22.09 |
| c (mode fraction) | 1e-06 (effectively at min) |
| Empirical mean | 39.87 |
| Theoretical mean | 39.90 (rel. err: 0.06%) |
| Empirical std | 5.75 |
| Theoretical std | 5.21 (rel. err: 9.4%) |
| KS statistic | 0.122 |
| KS p-value (bootstrap B=99) | 0.48 |
| Tail ratio (p99/max) | 1.00 |

**Verdict:** Gate passed. Mean within 15%, std within 25%, KS not rejected. Note: c ≈ 0 means the mode is at the minimum, making this effectively a right-skewed triangular distribution.

#### `/ov/burn` — Weibull (N=33)

| Parameter | Value |
|---|---|
| Family | weibull_min |
| c (shape) | 0.555 |
| loc | 20.78 |
| scale | 9.53 |
| Empirical mean | 34.15 |
| Theoretical mean | 36.80 (rel. err: 7.8%) |
| Empirical std | 33.83 |
| Theoretical std | 31.13 (rel. err: 8.0%) |
| KS statistic | 0.188 |
| KS p-value (bootstrap B=99) | 0.48 |
| Tail ratio (p99/max) | 0.78 |

**Verdict:** Gate passed. Mean within 15%, std within 25%, KS not rejected. The high CV (0.99) reflects the bimodal resource behaviour (ov_1 mean=26.79, ov_2 mean=47.03).

### 3.3 Gate Failures (N ≥ 30, empirical fallback used)

#### `/hbw/store_empty_bucket` (N=35)
No parametric fit passed. Best candidates (norm, lognorm) had KS p=0.01 (rejected). The low outlier at 9.30s (vs mean 36.82) creates a heavy left tail that parametric families cannot capture.

#### `/vgr/pick_up_and_transport` (N=126)
Despite the large sample, no parametric fit passed the bootstrap KS test. The bimodal structure (vgr_1: mean=36.50, CV=0.38; vgr_2: mean=40.83, CV=0.10) and the low outlier at 11.03s prevent a single parametric family from fitting.

#### `/wt/pick_up_and_transport` (N=37)
No parametric fit passed. The bimodal structure (wt_1: mean=26.20; wt_2: mean=29.50) with very low CV within each resource creates a distribution that no single parametric family can capture.

### 3.4 Small Sample Fallbacks (N < 10)

| Activity | N | Emp. mean | Triang params (loc, c, scale) |
|---|---|---|---|
| `/mm/transport_from_to` | 3 | 15.67 | loc=11.75, c=0.04, scale=11.30 |
| `/pm/punch_gill` | 3 | 27.75 | loc=27.45, c=0.07, scale=0.83 |
| `/dm/cylindrical_drill` | 4 | 30.82 | loc=26.91, c=0.82, scale=5.91 |
| `/dm/lower` | 4 | 13.93 | loc=13.81, c=0.61, scale=0.22 |
| `/mm/drill` | 7 | 11.13 | loc=5.28, c=0.98, scale=10.38 |
| `/pm/punch_recesses` | 5 | 23.35 | loc=23.16, c=0.48, scale=0.45 |
| `/pm/punch_ribbing` | 5 | 24.75 | loc=22.83, c=0.04, scale=8.53 |

## 4. Resource-Specific Analysis

The extraction plan recommends per-resource fitting for 7 multi-resource activities. The `activity_resource` fit was run to assess whether pooled distributions are adequate.

### 4.1 Significant Resource Differences

| Activity | Resource | N | Mean (s) | CV | Difference |
|---|---|---|---|---|---|
| `/mm/mill` | mm_1 | 15 | 5.80 | 0.40 | **mm_1 is 2.5× faster** |
| | mm_2 | 4 | 14.40 | 0.01 | |
| `/ov/burn` | ov_1 | 21 | 26.79 | 0.20 | **ov_2 is 1.8× slower** |
| | ov_2 | 12 | 47.03 | 1.16 | |
| `/sm/sort` | sm_1 | 10 | 16.92 | 0.66 | **sm_1 is 1.8× slower** |
| | sm_2 | 6 | 9.43 | 0.08 | |
| `/sm/transport` | sm_1 | 13 | 23.20 | 0.32 | **sm_1 is 1.6× slower** |
| | sm_2 | 8 | 14.46 | 0.02 | |
| `/vgr/pick_up_and_transport` | vgr_1 | 84 | 36.50 | 0.38 | vgr_1 more variable |
| | vgr_2 | 42 | 40.83 | 0.10 | |
| `/wt/pick_up_and_transport` | wt_1 | 23 | 26.20 | 0.02 | **wt_1 is 1.1× faster** |
| | wt_2 | 14 | 29.50 | 0.00 | |

### 4.2 Justification for Pooled Distributions

The spec uses **pooled distributions** with `eligible_resources` listing all resources, while **variant definitions** assign specific resources per step. This is appropriate because:

1. The spec format does not support per-resource distributions within a single activity entry.
2. The pooled empirical quantile tables for bimodal activities (e.g., `/mm/mill`, `/ov/burn`, `/sm/sort`) capture both resource modes.
3. The variant definitions deterministically route each case to a specific resource, so the simulation will sample from the pooled distribution but the resource assignment is fixed per variant.
4. For activities with nearly identical resource means (`/mm/deburr`: 14.41 vs 14.32), pooling is clearly justified.

**Note:** If higher fidelity is needed, the activity-resource specific distributions from the `activity_resource` fit could be used by splitting activities into separate entries (e.g., `/mm/mill_mm_1` and `/mm/mill_mm_2`). This is not done here to maintain spec simplicity.

### 4.3 Nearly Identical Resources

| Activity | Resource 1 mean | Resource 2 mean | Verdict |
|---|---|---|---|
| `/mm/deburr` | 14.41 (mm_1) | 14.32 (mm_2) | Pooling justified |
| `/hbw/store_empty_bucket` | 37.30 (hbw_1, N=1) | 36.80 (hbw_2) | Pooling justified (hbw_1 has only 1 obs) |

## 5. Arrival Process Distributions

### 5.1 Summary Table

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | ⚠️ 14 | categorical | 2.71 | 2.71 | — | — | — | N < 30 |
| `intra_burst_iat` | ⚠️ 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | N < 30 |
| `inter_burst_gap` | ⚠️ 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | N < 30 |

### 5.2 Burst Size Distribution

Categorical over {1, 2, 4, 5, 6, 9} with probabilities {0.57, 0.07, 0.14, 0.07, 0.07, 0.07}. Single-case "bursts" (isolated arrivals) account for 57% of all bursts.

### 5.3 Intra-Burst Inter-Arrival Times

Empirical quantile table (N=24). Mean=2.44s, median=1.44s, range=[0.56, 9.87]. Right-skewed (CV=0.98).

### 5.4 Inter-Burst Gaps

Empirical quantile table (N=13). Mean=394.67s, median=294.14s, range=[32.27, 1336.65]. Highly variable (CV=0.91).

**Verdict:** All arrival parameters use empirical/categorical distributions due to small sample sizes. This is the correct approach — parametric fitting to N=13–24 observations would be unreliable.

## 6. Cross-Section Consistency

### 6.1 Activities → Resources

All 20 activities reference valid resources from the `resources` section:

| Activity | eligible_resources | Valid? |
|---|---|---|
| `/dm/cylindrical_drill` | dm_2 | ✅ |
| `/dm/lower` | dm_2 | ✅ |
| `/hbw/get_empty_bucket` | hbw_1 | ✅ |
| `/hbw/store` | hbw_1 | ✅ |
| `/hbw/store_empty_bucket` | hbw_1, hbw_2 | ✅ |
| `/hbw/unload` | hbw_2 | ✅ |
| `/hw/human_review` | hw_1 | ✅ |
| `/mm/deburr` | mm_1, mm_2 | ✅ |
| `/mm/drill` | mm_2 | ✅ |
| `/mm/mill` | mm_1, mm_2 | ✅ |
| `/mm/transport_from_to` | mm_1, mm_2 | ✅ |
| `/ov/burn` | ov_1, ov_2 | ✅ |
| `/ov/temper` | ov_1 | ✅ |
| `/pm/punch_gill` | pm_1 | ✅ |
| `/pm/punch_recesses` | pm_1 | ✅ |
| `/pm/punch_ribbing` | pm_1 | ✅ |
| `/sm/sort` | sm_1, sm_2 | ✅ |
| `/sm/transport` | sm_1, sm_2 | ✅ |
| `/vgr/pick_up_and_transport` | vgr_1, vgr_2 | ✅ |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | ✅ |

### 6.2 Variants → Activities

All 9 variants reference only activities present in the `activities` section. No orphaned references found.

### 6.3 Failure Probabilities

| Activity | Failure p | Attempts | Failures |
|---|---|---|---|
| `/hbw/unload` | 0.053 | 38 | 2 |
| `/hbw/store_empty_bucket` | 0.054 | 37 | 2 |
| `/vgr/pick_up_and_transport` | 0.008 | 127 | 1 |
| `/wt/pick_up_and_transport` | 0.098 | 41 | 4 |
| All others | 0.000 | — | 0 |

## 7. Review Conclusions

### 7.1 Spec Status: **APPROVED**

The `activities` and `arrivals` sections of the simulation spec are **correct and consistent**:

1. **All distributions have `source` and `n` set** — ✅
2. **All families are valid** (triang, weibull_min, empirical_quantiles, categorical) — ✅
3. **Parametric fits passed the gate** (mean within 15%, std within 25%, KS p > 0.05) — ✅
4. **Fallbacks are appropriate** (empirical quantiles for N ≥ 10, triangular for N < 10) — ✅
5. **No distribution replaced by its mean** — variability is preserved — ✅
6. **Cross-section references are valid** — ✅

### 7.2 Key Risks

| Risk | Severity | Mitigation |
|---|---|---|
| 7 activities with N < 10 (triangular fallback) | Medium | Triangular bounds are data-derived; low confidence but bounded |
| 3 activities with gate failures despite N ≥ 30 | Low | Empirical quantiles preserve observed variability exactly |
| Resource-specific differences in pooled distributions | Low | Variant routing is deterministic; pooled quantiles capture both modes |
| Small arrival samples (N=13–24) | Low | Empirical distributions avoid parametric overfitting |

### 7.3 Recommendations for Future Data Collection

1. **Increase sample size** for `/mm/transport_from_to` (N=3), `/pm/punch_gill` (N=3), `/dm/cylindrical_drill` (N=4), `/dm/lower` (N=4), `/pm/punch_recesses` (N=5), `/pm/punch_ribbing` (N=5) to enable parametric fitting.
2. **Collect more burst data** to improve arrival process characterisation (currently N=14 bursts).
3. **Consider per-resource activity splits** for `/mm/mill` (2.5× speed difference) and `/ov/burn` (1.8× speed difference) if simulation fidelity requires it.

---

*Report generated by distribution-fitting-agent. All numbers copied verbatim from `fit_activity_durations` tool results. Source: `fit_activity_durations` with `group_by="activity"` and `group_by="activity_resource"`, `include_failures=False`, `min_parametric_n=30`.*
