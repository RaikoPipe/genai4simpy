# Distribution Fitting Report

**Date**: Phase 4c — Distribution Review & Finalisation
**Data source**: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/academic-unique-lobster/work_files/eventlog_cleaned.parquet`
**Fitting tool**: `fit_activity_durations` (group_by: activity and activity_resource)

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 (not rejected) |

When any criterion fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triangular(min, median, max)** for N < 10
- **constant** for N = 1

---

## 2. Activity Distributions

### 2.1 Activities with Parametric Fits (N ≥ 30, Gate Passed)

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 32 | norm(μ=42.64, σ=15.56) | 42.64 | 42.64 | 15.81 | 15.56 | 0.17 | ✅ Pass |

**Decision**: The vgr_1 split is the **only** activity with N ≥ 30. The normal distribution passes all gate criteria. Gamma (p=0.06) and triangular (p=0.15) also pass but norm has the lowest AIC (270.46). Weibull is rejected (p=0.02).

**Note on pooled vgr**: The pooled `/vgr/pick_up_and_transport` (N=50, both resources) does **not** pass the bootstrap KS test (p=0.01 for all candidates). The resource split is therefore justified — vgr_1 (high variability, CV=0.37) and vgr_2 (low variability, CV=0.09) have fundamentally different distributions.

### 2.2 Activities with Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | hbw_1 | 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | N/A | ⚠️ N<30 |
| `/hbw/store_empty_bucket` | hbw_2 | 13 | empirical_quantiles | 39.43 | 39.43 | 3.85 | 3.85 | N/A | ⚠️ N<30 |
| `/hbw/unload` | hbw_2 | 16 | empirical_quantiles | 39.29 | 39.29 | 5.80 | 5.80 | N/A | ⚠️ N<30 |
| `/hw/human_review` | hw_1 | 14 | empirical_quantiles | 13.99 | 13.99 | 19.21 | 19.21 | N/A | ⚠️ N<30 |
| `/ov/burn` | ov_1, ov_2 | 13 | empirical_quantiles | 30.14 | 30.14 | 6.67 | 6.67 | N/A | ⚠️ N<30 |
| `/vgr/pick_up_and_transport` | vgr_2 | 18 | empirical_quantiles | 40.76 | 40.76 | 3.73 | 3.73 | N/A | ⚠️ N<30 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 14 | empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | N/A | ⚠️ N<30 |

**Notes**:
- `/hw/human_review`: High CV (1.37) with extreme range (0.44–62.25s). Gamma was the best alternative (mean_rel_err=4.8%, std_rel_err=18.2%) but N=14 < 30. Empirical quantiles preserve the heavy tail.
- `/ov/burn`: Pooled across ov_1 (mean=27.2, N=8) and ov_2 (mean=34.8, N=5). The ~28% mean difference is notable but with such small per-resource samples, pooling is the only viable option.
- `/wt/pick_up_and_transport`: Pooled across wt_1 (mean=26.09, N=8) and wt_2 (mean=29.09, N=6). The ~11.5% mean difference is moderate. See §3 for split decision.

### 2.3 Activities with Triangular Fallbacks (N < 10)

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|---|---|---|---|---|---|---|---|---|
| `/mm/deburr` | mm_1, mm_2 | 9 | triang(14.05, 14.41, 15.05) | 14.46 | 14.50 | 0.36 | — | ⚠️ N<10 |
| `/mm/mill` | mm_1, mm_2 | 6 | triang(5.05, 5.10, 14.44) | 6.67 | 8.20 | 3.80 | — | ⚠️ N<10 |
| `/ov/temper` | ov_1 | 5 | triang(51.45, 51.55, 51.61) | 51.54 | 51.54 | 0.06 | — | ⚠️ N<10 |
| `/sm/sort` | sm_1 | 4 | triang(8.58, 12.14, 13.95) | 11.70 | 11.56 | 2.28 | — | ⚠️ N<10 |
| `/sm/sort` | sm_2 | 2 | triang(8.36, 127.03, 245.70) | 127.03 | 127.03 | 167.82 | — | ⚠️ N<10 |
| `/sm/transport` | sm_1 | 5 | triang(18.25, 19.41, 21.58) | 19.92 | 19.75 | 1.41 | — | ⚠️ N<10 |
| `/sm/transport` | sm_2 | 4 | triang(14.39, 14.54, 14.66) | 14.53 | 14.53 | 0.13 | — | ⚠️ N<10 |
| `/wt/pick_up_and_transport` | wt_1 | 8 | triang(25.91, 26.05, 26.37) | 26.09 | 26.11 | 0.18 | — | ⚠️ N<10 |
| `/wt/pick_up_and_transport` | wt_2 | 6 | triang(28.88, 29.15, 29.24) | 29.09 | 29.09 | 0.16 | — | ⚠️ N<10 |

**Notes**:
- `/mm/mill`: The triangular fit mean (8.20) deviates from empirical mean (6.67) by 23% because the extreme value (14.44s on mm_2) pulls the triangular max. This is a known limitation of the triang fallback with skewed small samples.
- `/sm/sort` on sm_2: Extreme values (8.36s and 245.70s) create a very wide triangular. This is real data variability retained per policy.

### 2.4 Activities with Very Small Samples (N ≤ 3)

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Gate |
|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | dm_2 | 2 | triang(21.97, 23.99, 26.02) | 23.99 | 23.99 | ⚠️ N≤3 |
| `/dm/lower` | dm_2 | 2 | triang(13.88, 14.01, 14.14) | 14.01 | 14.01 | ⚠️ N≤3 |
| `/hbw/store` | hbw_1 | 3 | triang(34.64, 36.97, 42.34) | 37.98 | 37.98 | ⚠️ N≤3 |
| `/mm/drill` | mm_1, mm_2 | 4 | triang(5.28, 15.79, 20.91) | 14.44 | 13.99 | ⚠️ N≤3 |
| `/mm/transport_from_to` | mm_2 | 2 | triang(12.59, 12.87, 13.14) | 12.87 | 12.87 | ⚠️ N≤3 |
| `/pm/punch_gill` | pm_1 | 1 | constant(27.48) | 27.48 | 27.48 | ⚠️ N=1 |
| `/pm/punch_recesses` | pm_1 | 2 | triang(23.45, 23.64, 23.83) | 23.64 | 23.64 | ⚠️ N≤3 |
| `/pm/punch_ribbing` | pm_1 | 2 | triang(23.56, 27.39, 31.22) | 27.39 | 27.39 | ⚠️ N≤3 |

---

## 3. Resource Heterogeneity Analysis

### 3.1 Activities Split by Resource (Justified)

| Activity | Resource | Mean | N | Resource | Mean | N | Mean Ratio | Decision |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 42.64 | 32 | vgr_2 | 40.76 | 18 | 1.05 | ✅ Split (different CV: 0.37 vs 0.09; pooled KS fails) |
| `/wt/pick_up_and_transport` | wt_1 | 26.09 | 8 | wt_2 | 29.09 | 6 | 1.11 | ✅ Split (11.5% mean diff; different shop floors) |
| `/sm/sort` | sm_1 | 11.70 | 4 | sm_2 | 127.03 | 2 | 10.86 | ✅ Split (extreme difference; outlier on sm_2) |
| `/sm/transport` | sm_1 | 19.92 | 5 | sm_2 | 14.53 | 4 | 1.37 | ✅ Split (37% mean diff; different distances) |

### 3.2 Activities Pooled Across Resources (Justified)

| Activity | Resource | Mean | N | Resource | Mean | N | Mean Ratio | Decision |
|---|---|---|---|---|---|---|---|---|
| `/ov/burn` | ov_1 | 27.20 | 8 | ov_2 | 34.85 | 5 | 1.28 | ✅ Pooled (N too small to split reliably) |
| `/mm/deburr` | mm_1 | 14.49 | 8 | mm_2 | 14.24 | 1 | 1.02 | ✅ Pooled (negligible difference) |
| `/mm/mill` | mm_1 | 5.12 | 5 | mm_2 | 14.44 | 1 | 2.82 | ⚠️ Pooled (large diff but N=1 on mm_2) |
| `/mm/drill` | mm_1 | 20.91 | 1 | mm_2 | 12.29 | 3 | 1.70 | ⚠️ Pooled (moderate diff but N=1 on mm_1) |

**Risk note**: `/mm/mill` and `/mm/drill` show potentially significant resource heterogeneity but cannot be split due to N=1 on one resource. These are flagged for sensitivity analysis.

---

## 4. Arrival Process

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|---|---|---|---|---|---|---|---|
| `burst_size` | 7 | categorical({1:0.43, 2:0.29, 3:0.14, 8:0.14}) | 2.57 | 2.57 | — | — | ⚠️ N<30 |
| `intra_burst_iat` | 11 | empirical_quantiles | 1.59 | 1.59 | — | — | ⚠️ N<30 |
| `inter_burst_gap` | 6 | triang(93.41, 166.67, 799.96) | 377.46 | 377.46 | — | — | ⚠️ N<30 |

**Model**: `two_regime_bursts` — justified by gap-to-burst IAT ratio of 237.5 and log-separation of 0.932.

**Notes**:
- Only 7 bursts observed; burst size distribution has high variance.
- The burst of size 8 is a single observation — may be an outlier or real event. Retained per policy.
- Inter-burst gap triangular is bounded by observed min (93.4s) and max (799.96s).

---

## 5. Failure Probabilities

| Activity | Resource(s) | Failures | Attempts | p_fail |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 5 | 37 | 0.1351 |
| `/hbw/store_empty_bucket` | hbw_2 | 2 | 15 | 0.1333 |
| `/hbw/unload` | hbw_2 | 1 | 17 | 0.0588 |
| All other activities | — | 0 | — | 0.0 |

**Note**: The spec previously had `/hbw/unload` with p_fail=0.0. The fresh fit identifies 1 failure out of 17 attempts (p=0.0588). This has been corrected.

---

## 6. Summary of Changes

| Entry | Change | Reason |
|---|---|---|
| `/hbw/store_empty_bucket` | N: 12→13, quantiles updated, p_fail: 0.1429→0.1333 | Fresh fit includes additional observation |
| `/hbw/unload` | N: 14→16, quantiles updated, p_fail: 0.0→0.0588 | Fresh fit includes additional observations; 1 failure detected |
| `/ov/burn` | N: 12→13, quantiles updated | Fresh fit includes additional observation |

---

## 7. Low-Confidence Flags

The following activities have **N ≤ 3** and should be treated as low-confidence in simulation results:

1. `/pm/punch_gill` (N=1, constant)
2. `/dm/cylindrical_drill` (N=2, triangular)
3. `/dm/lower` (N=2, triangular)
4. `/mm/transport_from_to` (N=2, triangular)
5. `/pm/punch_recesses` (N=2, triangular)
6. `/pm/punch_ribbing` (N=2, triangular)
7. `/hbw/store` (N=3, triangular)
8. `/sm/sort` on sm_2 (N=2, triangular with extreme range)

Additionally, `/mm/mill` (N=6) and `/mm/drill` (N=4) are flagged for potential resource heterogeneity that cannot be resolved with current data.

---

## 8. Verification Checklist

- [x] All distributions have `source` set to `fit_activity_durations` (activities) or `extract_inter_arrival_times` (arrivals)
- [x] All distributions have `n` set to the actual sample size
- [x] Only one parametric fit (vgr_1 norm, N=32) passes the full gate
- [x] All other activities correctly use fallback distributions (empirical_quantiles or triangular)
- [x] No distribution is replaced by its mean — variability is preserved
- [x] Outliers retained (sm/sort on sm_2: 8.36s and 245.70s; hw/human_review: 0.44s and 62.25s)
- [x] Resource splits justified for vgr, wt, sm/sort, sm/transport
- [x] Pooling justified for ov/burn, mm/deburr (with notes on mm/mill, mm/drill)
- [x] Failure probabilities updated from fresh fit data
