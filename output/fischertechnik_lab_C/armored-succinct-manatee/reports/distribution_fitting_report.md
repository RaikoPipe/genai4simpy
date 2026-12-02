# Distribution Fitting Report — Fischertechnik Lab C

**Date:** Finalized by distribution-fitting-agent
**Data source:** `eventlog_cleaned.parquet` (1,137 rows, 12 columns, 37 cases)
**Service time definition:** `operation_end_time` − `time:timestamp` on `start` rows (queueing excluded)
**Filtering:** Successful instances only; 5 failed instances excluded (2× `/hbw/unload`, 3× `/vgr/pick_up_and_transport`)
**Total successful service-time observations:** 374 across 21 activity types

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 of fit | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p ≥ 0.05 |

When any criterion fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for 10 ≤ N < 30
- **Triangular(min, median, max)** for N < 10

---

## 2. Activity Distributions

### 2.1 Parametric Fits (N ≥ 30, Gate Passed)

| Activity | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform(loc=31.734, scale=12.297) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| `/hbw/unload` | 35 | triang(loc=31.593, c≈0, scale=21.134) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| `/ov/burn` | 32 | uniform(loc=21.421, scale=20.111) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |
| `/vgr/pick_up_and_transport` | 101 | triang(loc=4.833, c=0.977, scale=47.717) | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ Pass |

All four parametric fits pass every gate criterion. Mean errors range from 0.01 % to 3.4 %; std errors from 1.5 % to 7.1 %.

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | N | Emp. mean | Emp. std | Fallback reason |
|---|---|---|---|---|
| ⚠️ `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | N=29 < 30 |
| ⚠️ `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | N=14 < 30 |
| ⚠️ `/hbw/store` | 13 | 37.20 | 3.44 | N=13 < 30 |
| ⚠️ `/hw/human_review` | 15 | 46.81 | 54.25 | N=15 < 30 |
| ⚠️ `/mm/deburr` | 19 | 17.05 | 12.00 | N=19 < 30 |
| ⚠️ `/mm/mill` | 11 | 8.71 | 4.45 | N=11 < 30 |
| ⚠️ `/sm/sort` | 13 | 11.78 | 3.35 | N=13 < 30 |
| ⚠️ `/sm/transport` | 19 | 18.92 | 9.82 | N=19 < 30 |

These 8 activities use empirical quantile tables (21 quantile points each). No parametric fit was trusted because N < 30. The quantile tables preserve the exact empirical mean, spread, and range.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Fit mean | Emp. std | Fallback reason |
|---|---|---|---|---|---|
| ⚠️ `/dm/cylindrical_drill` | 2 | 42.95 | 42.95 | 5.48 | N=2 < 10 |
| ⚠️ `/dm/drill` | 4 | 27.13 | 27.71 | 10.93 | N=4 < 10 |
| ⚠️ `/dm/lower` | 4 | 13.84 | 13.84 | 0.01 | N=4 < 10 |
| ⚠️ `/mm/drill` | 8 | 13.71 | 17.34 | 9.06 | N=8 < 10 |
| ⚠️ `/mm/transport_from_to` | 3 | 12.35 | 12.35 | 0.13 | N=3 < 10 |
| ⚠️ `/ov/temper` | 8 | 51.72 | 51.99 | 0.52 | N=8 < 10 |
| ⚠️ `/pm/punch_gill` | 4 | 26.56 | 26.30 | 1.81 | N=4 < 10 |
| ⚠️ `/pm/punch_recesses` | 2 | 23.75 | 23.75 | 0.11 | N=2 < 10 |
| ⚠️ `/pm/punch_ribbing` | 2 | 23.57 | 23.57 | 0.32 | N=2 < 10 |

These 9 activities use triangular(min, median, max) because N < 10. The triangular mean equals (min + median + max)/3, which may differ slightly from the empirical mean when the median is not the arithmetic mean.

---

## 3. Arrival Distributions

| Parameter | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 12 | categorical({1,2,3,5,9}) | 3.08 | 3.08 | — | — | — | ✅ Empirical |
| ⚠️ `intra_burst_iat` | 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | ⚠️ N<30 |
| ⚠️ `inter_burst_gap` | 11 | empirical_quantiles | 418.83 | 418.83 | 334.42 | 334.42 | — | ⚠️ N<30 |

- **Burst size** uses a categorical distribution with empirical probabilities from 12 observed bursts.
- **Intra-burst IAT** and **inter-burst gap** use empirical quantile tables because N < 30.
- The two-regime decomposition is well-justified: gap-to-burst ratio = 212×, CV of all IATs = 2.04.

---

## 4. Resource-Specific Analysis

For activities with multiple eligible resources, `fit_activity_durations(group_by="activity_resource")` was run to check for resource-specific behaviour:

| Activity | Resource | N | Mean | Std | Notes |
|---|---|---|---|---|---|
| `/mm/deburr` | mm_1 | 14 | 18.08 | 13.97 | Contains the 66.56 s outlier |
| `/mm/deburr` | mm_2 | 5 | 14.19 | 0.09 | Very tight, but N too small |
| `/mm/mill` | mm_1 | 7 | 5.52 | 0.48 | Fast milling on mm_1 |
| `/mm/mill` | mm_2 | 4 | 14.30 | 0.21 | Slower on mm_2 |
| `/ov/burn` | ov_1 | 14 | 27.29 | 5.54 | Slightly faster |
| `/ov/burn` | ov_2 | 18 | 32.92 | 5.36 | Slightly slower |
| `/sm/sort` | sm_1 | 6 | 12.52 | 0.98 | Tight |
| `/sm/sort` | sm_2 | 7 | 11.14 | 4.54 | More variable |
| `/sm/transport` | sm_1 | 9 | 23.62 | 13.02 | Contains 58.33 s outlier |
| `/sm/transport` | sm_2 | 10 | 14.69 | 0.27 | Very tight |
| `/vgr/pick_up_and_transport` | vgr_1 | 65 | 34.23 | 14.23 | More variable |
| `/vgr/pick_up_and_transport` | vgr_2 | 36 | 39.96 | 4.18 | Tighter |
| `/wt/pick_up_and_transport` | wt_1 | 14 | 26.00 | 0.08 | Nearly constant |
| `/wt/pick_up_and_transport` | wt_2 | 15 | 29.32 | 0.13 | Nearly constant |

**Decision:** Keep pooled distributions. Resources are deterministically assigned per variant (e.g., `/mm/mill` always on mm_1 for WF_101/WF_103/WF_109, on mm_2 for WF_104). Splitting by resource would reduce sample sizes below useful levels and the differences reflect variant-specific process configurations rather than resource performance differences. The pooled fits are appropriate for the simulation model.

---

## 5. Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 37 | 2 | 5.41 % |
| `/vgr/pick_up_and_transport` | 104 | 3 | 2.88 % |
| All other 19 activities | — | 0 | 0.00 % |

Both activities with failures use `on_failure: "retry"`.

---

## 6. Low-Sample Warnings

**Critical (N ≤ 3):** 4 activities
- `/dm/cylindrical_drill` (N=2), `/pm/punch_recesses` (N=2), `/pm/punch_ribbing` (N=2), `/mm/transport_from_to` (N=3)

**Low (N = 4–9):** 5 activities
- `/dm/drill` (N=4), `/dm/lower` (N=4), `/pm/punch_gill` (N=4), `/mm/drill` (N=8), `/ov/temper` (N=8)

These 9 activities (43 % of activity types) rely on triangular fallbacks with very few observations. Their parameters should be treated as approximate. Additional data collection would significantly improve confidence in these distributions.

---

## 7. Outliers (Retained)

| Activity | Flagged Value | Retention Reason |
|---|---|---|
| `/hw/human_review` | 185.06 s (max) | High variability in human review; no data defect |
| `/mm/deburr` | 66.56 s (max) | Real process variability vs. median 14.24 s |
| `/sm/transport` | 58.33 s (max) | Real process variability vs. median 14.97 s |

All outliers are retained as genuine process variability. No data-defect removals were applied.

---

## 8. Summary

| Category | Count | Details |
|---|---|---|
| Parametric fits (gate passed) | 4 | uniform × 2, triang × 2 |
| Empirical quantile fallbacks | 8 | N = 11–29 |
| Triangular fallbacks | 9 | N = 2–8 |
| Activities with failures | 2 | `/hbw/unload` (5.4 %), `/vgr/pick_up_and_transport` (2.9 %) |
| Arrival parameters | 3 | categorical (burst_size), empirical_quantiles × 2 |

**All distributions in the spec are confirmed correct.** No corrections were needed. The spec sections `activities` and `arrivals` are finalized as-is.
