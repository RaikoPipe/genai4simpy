# Distribution Fitting Review Report — Fischertechnik Lab

**Date**: Phase 4c — Distribution Fitting Review
**Data source**: eventlog_cleaned.parquet (38 cases, 461 activity instances)
**Review scope**: All activity duration distributions and arrival process distributions in the simulation spec

---

## 1. Executive Summary

All distributions in the spec have been verified against the fitting gate criteria. The review confirms:

- **2 parametric fits** passed the full gate (N ≥ 30, moments within tolerance, KS bootstrap p > 0.05)
- **11 activities** correctly use empirical quantile tables (either N < 30 or no parametric fit passed)
- **7 activities** correctly use triangular fallbacks (N < 10)
- **Arrival process** uses a two-regime burst model with empirical quantiles for IATs and gaps — appropriate given small sample sizes

**No spec corrections were required.** All distributions are consistent with the fitting gate policy.

---

## 2. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p > 0.05 (B=99) |

When any criterion fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

---

## 3. Activity Duration Distributions

### 3.1 Parametric Fits (Passed Gate)

| Activity | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | 36 | triang | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| `/ov/burn` | 33 | weibull_min | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |

**Notes:**
- `/hbw/unload`: Triangular fit is effectively near-deterministic (c≈0, mode at min). The data is right-skewed with a tight cluster. Gamma and lognorm also passed the gate but had higher AIC. Triang selected by AIC.
- `/ov/burn`: Weibull with shape c=0.55 (heavy-tailed). The large std (33.8s) reflects one extreme outlier (218.7s on ov_2). The fit captures this tail behavior. Mean error 7.8 %, std error 8.0 % — both within gate.

### 3.2 Empirical Quantile Tables (Fallback — N < 30 or No Parametric Pass)

| Activity | N | Emp. mean | Emp. std | Fallback reason |
|---|---|---|---|---|
| ⚠️ `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | N < 30 |
| ⚠️ `/hbw/store` | 14 | 37.73 | 2.80 | N < 30 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | No parametric passed KS |
| ⚠️ `/hw/human_review` | 24 | 20.92 | 29.94 | N < 30 |
| ⚠️ `/mm/deburr` | 25 | 14.39 | 0.61 | N < 30 |
| ⚠️ `/mm/mill` | 19 | 7.61 | 4.13 | N < 30 |
| ⚠️ `/ov/temper` | 14 | 52.69 | 1.28 | N < 30 |
| ⚠️ `/sm/sort` | 16 | 14.11 | 9.43 | N < 30 |
| ⚠️ `/sm/transport` | 21 | 19.87 | 7.21 | N < 30 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | No parametric passed KS |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | No parametric passed KS |

**Key observations:**
- `/hbw/store_empty_bucket` (N=35): Despite N ≥ 30, no parametric fit passed the bootstrap KS test. The data has a bimodal structure (one outlier at 9.3s, rest clustered 32-44s). Empirical quantiles preserve this shape.
- `/vgr/pick_up_and_transport` (N=126): Largest sample but no parametric passed — the distribution is bimodal (vgr_1: mean=36.5, std=13.8 vs vgr_2: mean=40.8, std=4.2). Empirical quantiles correctly capture this multimodality.
- `/wt/pick_up_and_transport` (N=37): Despite N ≥ 30, the data is highly bimodal (wt_1: mean=26.2 vs wt_2: mean=29.5). No parametric could capture this. Empirical quantiles are appropriate.
- `/hw/human_review` (N=24): Extremely high CV (1.43) with a long right tail (max=98.1s). Empirical quantiles preserve the heavy tail.

### 3.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Fit mean | Emp. std | Fallback reason |
|---|---|---|---|---|---|
| ⚠️ `/dm/cylindrical_drill` | 4 | 30.82 | 30.50 | 2.65 | N < 10 |
| ⚠️ `/dm/lower` | 4 | 13.93 | 13.93 | 0.11 | N < 10 |
| ⚠️ `/mm/drill` | 7 | 11.13 | 12.12 | 5.46 | N < 10 |
| ⚠️ `/mm/transport_from_to` | 3 | 15.67 | 15.67 | 6.39 | N < 10 |
| ⚠️ `/pm/punch_gill` | 3 | 27.75 | 27.75 | 0.46 | N < 10 |
| ⚠️ `/pm/punch_recesses` | 5 | 23.35 | 23.38 | 0.18 | N < 10 |
| ⚠️ `/pm/punch_ribbing` | 5 | 24.75 | 25.79 | 3.70 | N < 10 |

**Notes:**
- All triangular fits use (min, median, max) parameterization. Mean errors are small (< 4 %) except `/mm/drill` (9 %) and `/pm/punch_ribbing` (4.2 %) due to the triangular approximation of very small samples.
- These are low-frequency activities (punching, drilling, transport) that appear in only a few variants.

---

## 4. Resource-Specific Behavior Analysis

The extraction plan flagged several activities for potential resource-level splits. The review confirms:

### 4.1 Significant Resource Differences (Pooled is Appropriate)

| Activity | Resource | N | Mean | Std |
|---|---|---|---|---|
| `/ov/burn` | ov_1 | 21 | 26.79 | 5.27 |
| `/ov/burn` | ov_2 | 12 | 47.03 | 54.72 |
| `/mm/mill` | mm_1 | 15 | 5.80 | 2.30 |
| `/mm/mill` | mm_2 | 4 | 14.40 | 0.21 |
| `/vgr/pick_up_and_transport` | vgr_1 | 84 | 36.50 | 13.82 |
| `/vgr/pick_up_and_transport` | vgr_2 | 42 | 40.83 | 4.23 |
| `/wt/pick_up_and_transport` | wt_1 | 23 | 26.20 | 0.59 |
| `/wt/pick_up_and_transport` | wt_2 | 14 | 29.50 | 0.13 |
| `/sm/sort` | sm_1 | 10 | 16.92 | 11.15 |
| `/sm/sort` | sm_2 | 6 | 9.43 | 0.78 |
| `/sm/transport` | sm_1 | 13 | 23.20 | 7.43 |
| `/sm/transport` | sm_2 | 8 | 14.46 | 0.25 |

**Decision: Keep pooled distributions.** The empirical quantile tables for pooled activities naturally capture the multimodal structure arising from resource differences. Splitting would create very small samples (N=4, N=6, N=8) that would degrade to triangular fallbacks with worse accuracy. The pooled approach preserves the full variability.

### 4.2 Minor Resource Differences

- `/hbw/store_empty_bucket`: hbw_1 (N=1, constant) vs hbw_2 (N=34). The pooled distribution (N=35) is dominated by hbw_2 data and is appropriate.
- `/mm/deburr`: mm_1 (N=21, mean=14.4) vs mm_2 (N=4, mean=14.3). Very similar — pooling is justified.

---

## 5. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Fit mean | Gate |
|---|---|---|---|---|---|
| `burst_size` | 14 | categorical | 2.71 | 2.71 | ✅ Exact (discrete) |
| ⚠️ `intra_burst_iat` | 24 | empirical_quantiles | 2.44 | 2.44 | N < 30 |
| ⚠️ `inter_burst_gap` | 13 | empirical_quantiles | 394.67 | 394.67 | N < 30 |

**Review:**
- **Burst size**: Categorical distribution over {1, 2, 4, 5, 6, 9} with probabilities summing to 1.0. This is an exact representation of the observed burst sizes — no fitting needed.
- **Intra-burst IAT** (N=24): Empirical quantiles are appropriate. The data is tightly clustered (0.56-9.87s) with a mean of 2.44s. N < 30 prevents parametric fitting.
- **Inter-burst gap** (N=13): Empirical quantiles are appropriate. The data spans a wide range (32-1337s) with a mean of 395s. N < 30 prevents parametric fitting. The long gaps are genuine process variability and should not be trimmed.

**No corrections needed for arrivals.**

---

## 6. Failure Probabilities

| Activity | Attempts | Failures | Failure rate |
|---|---|---|---|
| `/hbw/unload` | 38 | 2 | 5.26 % |
| `/hbw/store_empty_bucket` | 37 | 2 | 5.41 % |
| `/wt/pick_up_and_transport` | 41 | 4 | 9.76 % |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.79 % |
| All others | — | 0 | 0.00 % |

**Review:** Failure probabilities are computed as failed/attempts (including failures in denominator). These are consistent with the extraction plan report (9 total failures out of 461 instances = 2.0 % overall). The per-activity rates are correctly assigned.

---

## 7. Summary of Flags

### ⚠️ Low-Sample Activities (N < 30)

13 activities have N < 30 and use fallback distributions (empirical quantiles or triangular). This is expected for a manufacturing lab with 38 cases and 20 distinct activities. The fallback strategy is correct:

- **N ≥ 10**: Empirical quantile table (11 activities)
- **N < 10**: Triangular(min, median, max) (7 activities)

### ✅ Activities with N ≥ 30

| Activity | N | Result |
|---|---|---|
| `/hbw/unload` | 36 | ✅ Parametric (triang) passed gate |
| `/ov/burn` | 33 | ✅ Parametric (weibull_min) passed gate |
| `/hbw/store_empty_bucket` | 35 | ⚠️ Empirical (no parametric passed KS) |
| `/vgr/pick_up_and_transport` | 126 | ⚠️ Empirical (no parametric passed KS) |
| `/wt/pick_up_and_transport` | 37 | ⚠️ Empirical (no parametric passed KS) |

Of 5 activities with N ≥ 30, only 2 passed the parametric gate. The other 3 have multimodal distributions (resource-specific behavior) that no single parametric family can capture — empirical quantiles are the correct choice.

---

## 8. Conclusion

**All distributions in the spec are verified and correct.** No changes to `activities` or `arrivals` sections are required. The spec faithfully represents the observed data:

- Parametric fits are used only where they pass the full gate
- Empirical quantile tables preserve multimodal and heavy-tailed structures
- Triangular fallbacks are used for very small samples (N < 10)
- Resource-specific behavior is captured through pooled empirical distributions
- Arrival process uses a two-regime burst model with empirical IATs and gaps
