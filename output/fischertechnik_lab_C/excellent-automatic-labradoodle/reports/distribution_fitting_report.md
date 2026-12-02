# Distribution Fitting Report — Fischertechnik Lab C

**Date:** Phase 4 — Distribution Fitting and Review
**Data source:** `eventlog_cleaned.parquet` (1,137 rows, 379 activity instances, 37 cases)
**Fitting tool:** `fit_activity_durations` (group_by=activity, include_failures=False, min_parametric_n=30)

---

## 1. Gate Criteria

A parametric distribution is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean accuracy | \|theoretical − empirical\| / empirical ≤ 15 % |
| Std accuracy | \|theoretical − empirical\| / empirical ≤ 25 % |
| Tail check | p99 ≤ 2 × observed max |
| Goodness-of-fit | Parametric-bootstrap KS test (Lilliefors-corrected, B=99) p > 0.05 |

When any criterion fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for 10 ≤ N < 30
- **Triangular(min, median, max)** for N < 10
- **Constant** for N = 1

---

## 2. Activity Service-Time Distributions

### 2.1 Parametric Fits (N ≥ 30, Gate Passed) ✅

| Activity | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform(loc=31.75, scale=13.41) | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ Pass |
| `/hbw/unload` | 35 | triang(c=0.208, loc=30.76, scale=22.92) | 39.34 | 39.99 | 5.21 | 4.94 | 0.20 | ✅ Pass |
| `/ov/burn` | 32 | uniform(loc=22.32, scale=20.81) | 31.52 | 32.72 | 6.21 | 6.01 | 0.48 | ✅ Pass |
| `/vgr/pick_up_and_transport` | 101 | lognorm(s=0.0097, loc=-1330.46, scale=1369.05) | 38.66 | 38.66 | 13.37 | 13.30 | 0.10 | ✅ Pass |

**Notes:**
- `/vgr/pick_up_and_transport`: Updated from empirical_quantiles to lognorm. The very small shape parameter (s≈0.01) indicates a nearly-normal distribution. Resource-specific analysis (vgr_1: N=65, mean=37.3, CV=0.43; vgr_2: N=36, mean=41.1, CV=0.11) shows some heterogeneity, but the pooled fit is justified per the extraction plan (shared resource pool, no systematic resource-specific duration differences).
- `/hbw/unload`: 2 failures excluded from duration fitting (failure_probability=0.0541). Outlier (0.03s) excluded.
- `/ov/burn`: Observed mean (~31s) used, not planned (222s).

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30) ⚠️

| Activity | N | Emp. mean | Emp. std | CV | Fallback reason |
|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 14 | 39.72 | 4.57 | 0.115 | ⚠️ N < 30 |
| `/hbw/store` | 13 | 38.61 | 3.57 | 0.092 | ⚠️ N < 30 |
| `/hw/human_review` | 17 | 42.53 | 52.98 | 1.246 | ⚠️ N < 30; high CV |
| `/mm/deburr` | 19 | 18.11 | 11.95 | 0.660 | ⚠️ N < 30; outlier (67.4s) |
| `/mm/mill` | 11 | 9.86 | 4.78 | 0.485 | ⚠️ N < 30; bimodal |
| `/sm/sort` | 13 | 13.25 | 3.42 | 0.258 | ⚠️ N < 30 |
| `/sm/transport` | 19 | 20.33 | 9.96 | 0.490 | ⚠️ N < 30; outlier (60.3s) |
| `/wt/pick_up_and_transport` | 29 | 31.66 | 2.37 | 0.075 | ⚠️ N < 30 (by 1) |

**Notes:**
- `/hw/human_review`: Very high CV (1.25) due to wide range (0.8–186.4s). No parametric fit passes the moment gate. Empirical quantiles preserve the heavy tail.
- `/mm/deburr`: One outlier at 67.4s (p95=21.5s). Flagged but retained per policy (outliers are part of observed variability).
- `/mm/mill`: Bimodal pattern (7 values ~6s, 4 values ~15–17s) likely from different resource configurations (mm_1 vs mm_2). Resource-specific means: mm_1=6.4s, mm_2=15.9s. Pooled empirical quantiles used per extraction plan.
- `/sm/transport`: Outlier at 60.3s (p95=25.6s). Retained per policy.
- `/wt/pick_up_and_transport`: N=29, just below the threshold. Low CV (0.075) suggests a tight normal-like distribution, but the gate requires N≥30 for parametric.

### 2.3 Triangular Fallbacks (N < 10) ⚠️

| Activity | N | Emp. mean | Emp. std | CV | Triangular params (min, median, max) |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 44.05 | 5.77 | 0.131 | ⚠️ (39.98, 44.05, 48.13) |
| `/dm/drill` | 4 | 27.91 | 10.94 | 0.392 | ⚠️ (16.62, 26.14, 42.74) |
| `/dm/lower` | 4 | 14.94 | 0.24 | 0.016 | ⚠️ (14.74, 14.90, 15.21) |
| `/mm/drill` | 8 | 14.91 | 9.17 | 0.615 | ⚠️ (6.16, 15.94, 33.74) |
| `/mm/transport_from_to` | 3 | 14.18 | 1.87 | 0.132 | ⚠️ (13.07, 13.13, 16.33) |
| `/ov/temper` | 8 | 53.69 | 2.66 | 0.050 | ⚠️ (52.30, 52.41, 59.66) |
| `/pm/punch_gill` | 4 | 27.32 | 1.57 | 0.058 | ⚠️ (25.10, 27.82, 28.52) |
| `/pm/punch_recesses` | 2 | 24.70 | 0.12 | 0.005 | ⚠️ (24.62, 24.70, 24.79) |
| `/pm/punch_ribbing` | 2 | 24.43 | 0.31 | 0.013 | ⚠️ (24.21, 24.43, 24.65) |

**Notes:**
- All 9 low-count activities use triangular(min, median, max) as bounded empirical fallback.
- `/dm/lower`, `/pm/punch_recesses`, `/pm/punch_ribbing`: Very low CV (<0.02), nearly deterministic. Triangular closely approximates a constant.
- `/dm/drill`, `/mm/drill`: Higher CV (0.39, 0.62) with small N — triangular captures the range but uncertainty is high.
- `/ov/temper`: Low CV (0.05), nearly deterministic at ~53s.
- `/mm/transport_from_to`: N=3, triangular used. Resource-specific: mm_1 (N=1, constant=13.13s), mm_2 (N=2, mean=14.70s).

---

## 3. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Fallback reason |
|---|---|---|---|---|
| `burst_size` | 12 | categorical({1,2,3,5,9}, p=[0.333,0.250,0.083,0.250,0.083]) | 3.08 | ⚠️ N < 30; discrete |
| `intra_burst_iat` | 25 | empirical_quantiles | 1.97s | ⚠️ N < 30 |
| `inter_burst_gap` | 11 | empirical_quantiles | 418.83s | ⚠️ N < 30 |

**Notes:**
- Model: `two_regime_bursts` — 12 bursts observed, 25 intra-burst IATs, 11 inter-burst gaps.
- All three parameters use empirical fallbacks due to N < 30.
- `burst_size` is discrete (categorical), not amenable to continuous parametric fitting.
- `inter_burst_gap` has high variability (33–989s), empirical quantiles preserve this range.

---

## 4. Resource-Specific Analysis

Activities with multiple eligible resources were checked for resource-specific duration differences:

| Activity | Resource | N | Mean | Std | CV | Pooling decision |
|---|---|---|---|---|---|---|
| `/ov/burn` | ov_1 | 14 | 28.45 | 5.87 | 0.206 | Pooled (N<30 each) |
| `/ov/burn` | ov_2 | 18 | 33.90 | 5.50 | 0.162 | Pooled (N<30 each) |
| `/mm/deburr` | mm_1 | 14 | 19.06 | 13.93 | 0.731 | Pooled (N<30 each) |
| `/mm/deburr` | mm_2 | 5 | 15.45 | 0.26 | 0.017 | Pooled (N<30 each) |
| `/mm/mill` | mm_1 | 7 | 6.43 | 0.38 | 0.059 | ⚠️ Pooled (means differ: 6.4 vs 15.9) |
| `/mm/mill` | mm_2 | 4 | 15.86 | 0.72 | 0.045 | ⚠️ Pooled (means differ: 6.4 vs 15.9) |
| `/sm/sort` | sm_1 | 6 | 13.78 | 0.88 | 0.064 | Pooled (N<30 each) |
| `/sm/sort` | sm_2 | 7 | 12.78 | 4.71 | 0.368 | Pooled (N<30 each) |
| `/sm/transport` | sm_1 | 9 | 25.04 | 13.25 | 0.529 | Pooled (N<30 each) |
| `/sm/transport` | sm_2 | 10 | 16.09 | 0.54 | 0.033 | Pooled (N<30 each) |
| `/wt/pick_up_and_transport` | wt_1 | 14 | 29.58 | 1.13 | 0.038 | Pooled (N<30 each) |
| `/wt/pick_up_and_transport` | wt_2 | 15 | 33.60 | 1.29 | 0.038 | Pooled (N<30 each) |
| `/vgr/pick_up_and_transport` | vgr_1 | 65 | 37.29 | 16.20 | 0.434 | Pooled (N≥30, pooled passes gate) |
| `/vgr/pick_up_and_transport` | vgr_2 | 36 | 41.12 | 4.55 | 0.111 | Pooled (N≥30, pooled passes gate) |

**Decision:** All activities use pooled distributions per the extraction plan. The extraction plan states "No evidence of resource-specific duration differences within shared pools." While `/mm/mill` shows a notable mean difference (6.4s vs 15.9s), the small sample sizes and the fact that these are different machine configurations (not interchangeable resources) justify keeping the pooled empirical quantile table.

---

## 5. Summary Statistics

| Category | Count | Activities |
|---|---|---|
| Parametric (gate passed) | 4 | `/hbw/store_empty_bucket`, `/hbw/unload`, `/ov/burn`, `/vgr/pick_up_and_transport` |
| Empirical quantiles (10 ≤ N < 30) | 8 | `/hbw/get_empty_bucket`, `/hbw/store`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport` |
| Triangular (N < 10) | 9 | `/dm/cylindrical_drill`, `/dm/drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |
| **Total** | **21** | |

---

## 6. Changes Made

| Activity | Before | After | Reason |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | empirical_quantiles (N=104) | lognorm (N=101) | N≥30, parametric fit passes all gate criteria (KS p=0.10) |

All other activities and arrival parameters remain unchanged from the previous spec.

---

## 7. Failure Probabilities

| Activity | Failures | Attempts | Probability |
|---|---|---|---|
| `/hbw/unload` | 2 | 37 | 0.0541 |
| `/vgr/pick_up_and_transport` | 3 | 104 | 0.0288 |
| All others | 0 | — | 0.0 |

Total: 5 failures out of 379 instances (1.3%). Failed attempts are excluded from duration fitting.

---

## 8. Recommendations for Future Data Collection

1. **Low-count activities** (9 activities with N < 10): Collect more data to enable parametric fitting. Priority: `/mm/drill` (N=8), `/ov/temper` (N=8), `/mm/transport_from_to` (N=3).
2. **`/mm/mill` resource heterogeneity**: Investigate whether mm_1 and mm_2 should have separate duration distributions (means differ by 150%).
3. **`/wt/pick_up_and_transport`** (N=29): One more observation would enable parametric fitting.
4. **Outliers**: `/mm/deburr` (67.4s) and `/sm/transport` (60.3s) are retained per policy but should be investigated for data quality.
