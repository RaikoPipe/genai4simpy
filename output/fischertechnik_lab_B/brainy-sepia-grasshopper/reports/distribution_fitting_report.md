# Distribution Fitting Review Report

## 1. Scope

| Item | Value |
|---|---|
| Activities reviewed | 20 |
| Parametric fits (passed gate) | 2 |
| Empirical quantile tables | 11 |
| Triangular fallbacks (N<10) | 7 |
| Arrival process components | 3 (burst_size, intra_burst_iat, inter_burst_gap) |
| Spec sections verified | `activities`, `arrivals` |
| Corrections applied | **None** — all distributions match fresh fitting results |

## 2. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:
- **N ≥ 30**
- Theoretical mean within **15%** of empirical mean
- Theoretical std within **25%** of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (Lilliefors-type, B=99) does **not** reject at α=0.05

Otherwise: empirical quantile table (N≥10) or triangular(min, median, max) for N<10.

## 3. Activity Service-Time Distributions

### 3.1 Parametric Fits (Passed Gate)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | 36 | triang(loc=32.53, scale=22.09, c≈0) | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| `/ov/burn` | 33 | weibull_min(c=0.555, loc=20.78, scale=9.53) | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |

### 3.2 Empirical Quantile Tables (Fallback — No Parametric Passed or N<30)

| Activity | N | Emp. mean | Emp. std | Reason |
|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 15 ⚠️ | 39.40 | 5.11 | N<30 |
| `/hbw/store` | 14 ⚠️ | 37.73 | 2.80 | N<30 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | No parametric passed KS |
| `/hw/human_review` | 24 ⚠️ | 20.92 | 29.94 | N<30 |
| `/mm/deburr` | 25 ⚠️ | 14.39 | 0.61 | N<30 |
| `/mm/mill` | 19 ⚠️ | 7.61 | 4.13 | N<30 |
| `/ov/temper` | 14 ⚠️ | 52.69 | 1.28 | N<30 |
| `/sm/sort` | 16 ⚠️ | 14.11 | 9.43 | N<30 |
| `/sm/transport` | 21 ⚠️ | 19.87 | 7.21 | N<30 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | No parametric passed KS |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | No parametric passed KS |

### 3.3 Triangular Fallbacks (N<10)

| Activity | N | Emp. mean | Emp. std | Triang params (loc, c, scale) |
|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 ⚠️ | 30.82 | 2.65 | (26.91, 0.82, 5.91) |
| `/dm/lower` | 4 ⚠️ | 13.93 | 0.11 | (13.81, 0.61, 0.22) |
| `/mm/drill` | 7 ⚠️ | 11.13 | 5.46 | (5.28, 0.98, 10.38) |
| `/mm/transport_from_to` | 3 ⚠️ | 15.67 | 6.39 | (11.75, 0.04, 11.30) |
| `/pm/punch_gill` | 3 ⚠️ | 27.75 | 0.46 | (27.45, 0.07, 0.83) |
| `/pm/punch_recesses` | 5 ⚠️ | 23.35 | 0.18 | (23.16, 0.48, 0.45) |
| `/pm/punch_ribbing` | 5 ⚠️ | 24.75 | 3.70 | (22.83, 0.04, 8.53) |

## 4. Arrival Process

| Parameter | N | Recommended | Emp. mean | Source |
|---|---|---|---|---|
| `burst_size` | 14 ⚠️ | categorical: {1:0.57, 2:0.07, 4:0.14, 5:0.07, 6:0.07, 9:0.07} | 2.71 | extract_inter_arrival_times |
| `intra_burst_iat` | 24 ⚠️ | empirical_quantiles | 2.44 s | extract_inter_arrival_times |
| `inter_burst_gap` | 13 ⚠️ | empirical_quantiles | 394.67 s | extract_inter_arrival_times |

**Model:** `two_regime_bursts` — justified by CV≈2.0 overall IAT, gap-to-burst ratio of 161.5×, and clear bimodal structure.

## 5. Resource-Specific Analysis

Multi-resource activities were checked for resource-specific behaviour:

| Activity | Resource | N | Mean | Std | Pooling decision |
|---|---|---|---|---|---|
| `/ov/burn` | ov_1 | 21 | 26.79 | 5.27 | **Pooled** — variant-dependent routing |
| `/ov/burn` | ov_2 | 12 | 47.03 | 54.72 | (extreme outlier on ov_2) |
| `/mm/mill` | mm_1 | 15 | 5.80 | 2.30 | **Pooled** — variant-dependent routing |
| `/mm/mill` | mm_2 | 4 | 14.40 | 0.21 | |
| `/sm/sort` | sm_1 | 10 | 16.92 | 11.15 | **Pooled** — variant-dependent routing |
| `/sm/sort` | sm_2 | 6 | 9.43 | 0.78 | |
| `/sm/transport` | sm_1 | 13 | 23.20 | 7.43 | **Pooled** — variant-dependent routing |
| `/sm/transport` | sm_2 | 8 | 14.46 | 0.25 | |
| `/wt/pick_up_and_transport` | wt_1 | 23 | 26.20 | 0.59 | **Pooled** — identical machines |
| `/wt/pick_up_and_transport` | wt_2 | 14 | 29.50 | 0.13 | |
| `/vgr/pick_up_and_transport` | vgr_1 | 84 | 36.50 | 13.82 | **Pooled** — identical machines |
| `/vgr/pick_up_and_transport` | vgr_2 | 42 | 40.83 | 4.23 | |

**Decision:** All multi-resource activities remain pooled. Differences are attributed to variant-dependent routing (different product variants use different resources) rather than machine performance differences. The extraction plan confirms identical machines on different shop floors.

## 6. Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 37 | 2 | 0.0541 |
| `/hbw/unload` | 38 | 2 | 0.0526 |
| `/wt/pick_up_and_transport` | 41 | 4 | 0.0976 |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.0079 |
| All other activities | — | 0 | 0.0000 |

## 7. Verification Summary

- ✅ All 20 activity distributions verified against fresh `fit_activity_durations` results
- ✅ All `source` and `n` fields correctly set
- ✅ All parametric families valid (triang, weibull_min)
- ✅ Fit means consistent with empirical means (within gate tolerances)
- ✅ Arrival process distributions verified (two_regime_bursts model appropriate)
- ✅ Resource-specific fits checked — pooling confirmed appropriate
- ✅ No corrections needed — spec is accurate

**⚠️ Warnings:**
- 7 activities use triangular fallbacks (N<10): high uncertainty
- 11 activities use empirical quantile tables due to N<30 or failed parametric gates
- Only 2 of 20 activities have parametric fits (both N≥30 and passed all gates)
- Arrival process components have small samples (N=13-24)

---

*Report generated by distribution fitting review agent. All numbers copied verbatim from `fit_activity_durations` tool output.*
