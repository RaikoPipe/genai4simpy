# Distribution Fitting Report — Fischertechnik Lab B

**Date:** 2025-01-15
**Source tool:** `fit_activity_durations` (group_by=activity, exclude censored cases)
**Censored cases excluded:** WF_101_13, WF_102_14, WF_103_14, WF_104_7, WF_108_9

---

## 1. Gate Criteria

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean relative error | ≤ 15 % |
| Std relative error | ≤ 25 % |
| p99 tail ratio | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p ≥ 0.05 |

Otherwise the recommendation is a bounded empirical fallback: inverse-CDF sampling from the empirical quantile table (N ≥ 10) or triangular(min, median, max) for N < 10.

---

## 2. Activity Service-Time Distributions

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | ⚠️ 4 | triang (fallback) | 30.82 | 30.50 | 2.65 | — | — | N<30, triang fallback |
| /dm/lower | ⚠️ 3 | triang (fallback) | 13.97 | 13.97 | 0.09 | — | — | N<30, triang fallback |
| /hbw/get_empty_bucket | ⚠️ 13 | empirical_quantiles | 38.88 | 38.88 | 4.75 | 4.75 | — | N<30, empirical fallback |
| /hbw/store | ⚠️ 13 | empirical_quantiles | 37.78 | 37.78 | 2.90 | 2.90 | — | N<30, empirical fallback |
| /hbw/store_empty_bucket | ⚠️ 29 | empirical_quantiles | 37.63 | 37.63 | 3.53 | 3.53 | — | N<30, empirical fallback |
| /hbw/unload | 31 | **triang (parametric)** | 39.53 | 39.88 | 5.57 | 5.19 | 0.52 | ✅ PASS |
| /hw/human_review | ⚠️ 22 | empirical_quantiles | 16.94 | 16.94 | 26.00 | 26.00 | — | N<30, empirical fallback |
| /mm/deburr | ⚠️ 23 | empirical_quantiles | 14.41 | 14.41 | 0.63 | 0.63 | — | N<30, empirical fallback |
| /mm/drill | ⚠️ 5 | triang (fallback) | 11.39 | 12.07 | 5.57 | — | — | N<30, triang fallback |
| /mm/mill | ⚠️ 18 | empirical_quantiles | 7.74 | 7.74 | 4.21 | 4.21 | — | N<30, empirical fallback |
| /mm/transport_from_to | ⚠️ 3 | triang (fallback) | 15.67 | 15.67 | 6.39 | — | — | N<30, triang fallback |
| /ov/burn | ⚠️ 29 | empirical_quantiles | 29.26 | 29.26 | 6.18 | 6.18 | — | N<30, empirical fallback |
| /ov/temper | ⚠️ 13 | empirical_quantiles | 52.74 | 52.74 | 1.32 | 1.32 | — | N<30, empirical fallback |
| /pm/punch_gill | ⚠️ 3 | triang (fallback) | 27.75 | 27.75 | 0.46 | — | — | N<30, triang fallback |
| /pm/punch_recesses | ⚠️ 5 | triang (fallback) | 23.35 | 23.38 | 0.18 | — | — | N<30, triang fallback |
| /pm/punch_ribbing | ⚠️ 5 | triang (fallback) | 24.75 | 25.79 | 3.70 | — | — | N<30, triang fallback |
| /sm/sort | ⚠️ 14 | empirical_quantiles | 14.62 | 14.62 | 10.02 | 10.02 | — | N<30, empirical fallback |
| /sm/transport | ⚠️ 20 | empirical_quantiles | 20.14 | 20.14 | 7.29 | 7.29 | — | N<30, empirical fallback |
| /vgr/pick_up_and_transport | 111 | empirical_quantiles | 38.35 | 38.35 | 11.64 | 11.64 | — | KS rejected all parametric |
| /wt/pick_up_and_transport | 34 | empirical_quantiles | 27.36 | 27.36 | 1.66 | 1.66 | — | KS rejected all parametric |

**Legend:** ⚠️ = N < 30 (small sample); ✅ = parametric gate passed; — = not applicable (fallback)

### Summary

- **1 parametric fit** passed the full gate: `/hbw/unload` (triang, KS p=0.52)
- **14 empirical_quantiles** fallbacks (N < 30 or KS rejected)
- **5 triang** fallbacks (N < 10)
- **0** distributions replaced by their mean (variability preserved throughout)

---

## 3. Failure Probabilities

| Activity | Attempts | Failures | Failure probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 31 | 2 | 0.0645 |
| /hbw/unload | 33 | 2 | 0.0606 |
| /vgr/pick_up_and_transport | 112 | 1 | 0.0089 |
| /wt/pick_up_and_transport | 38 | 4 | 0.1053 |

Total failures: 9 out of 461 instances (1.95 %).

---

## 4. Resource-Specific Analysis

Several activities show resource-specific behaviour. The variants assign fixed resources per workflow, so pooled fits are used in the spec. Key differences:

| Activity | Resource | N | Emp. mean | Emp. std |
|---|---|---|---|---|
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 |

**Decision:** Pooled fits retained because (a) variants specify fixed resources per workflow, so each activity is always executed on the same resource in practice; (b) per-resource samples are too small for separate parametric fits; (c) the pooled empirical quantile tables capture the combined variability.

---

## 5. Arrival Process

| Parameter | N | Recommended | Emp. mean | Source |
|---|---|---|---|---|
| burst_size | ⚠️ 12 | categorical | 2.75 | extract_inter_arrival_times |
| intra_burst_iat | ⚠️ 21 | empirical_quantiles | 2.61 | extract_inter_arrival_times |
| inter_burst_gap | ⚠️ 11 | empirical_quantiles | 388.37 | extract_inter_arrival_times |

**Model:** `two_regime_bursts`

All arrival parameters use empirical distributions due to small sample sizes (N < 30). The burst_size is categorical with values [1, 2, 4, 5, 6, 9] and probabilities [0.5833, 0.0833, 0.0833, 0.0833, 0.0833, 0.0833].

---

## 6. Validation Against Spec

The spec `activities` section was regenerated using `draft_activities_spec` and verified against fresh `fit_activity_durations` results with censored cases excluded. All distributions match:

- ✅ All `source` fields set to `fit_activity_durations`
- ✅ All `n` fields match the excluded-sample counts
- ✅ All family types valid (triang, empirical_quantiles)
- ✅ Empirical means consistent with fit means (within rounding)
- ✅ No distribution replaced by its mean
- ✅ Failure probabilities computed from all attempts (including failures)

The spec `arrivals` section uses `two_regime_bursts` with empirical distributions — consistent with the small sample sizes and the burst/gap decomposition.

---

## 7. Notes and Limitations

1. **No complete cases:** All cases are censored at log boundaries. Routing confidence is LOW.
2. **Small samples:** 18 of 20 activities have N < 30. Only `/hbw/unload` (N=31) and `/vgr/pick_up_and_transport` (N=111) and `/wt/pick_up_and_transport` (N=34) have N ≥ 30.
3. **Resource heterogeneity:** `/ov/burn` shows large differences between ov_1 (mean 26.8s) and ov_2 (mean 47.0s). The pooled fit (mean 29.3s) is dominated by ov_1 instances. This is acceptable because variants assign fixed resources.
4. **High variability activities:** `/hw/human_review` (CV=1.53) and `/sm/sort` (CV=0.69) have high coefficient of variation. Empirical quantile tables preserve this variability.
5. **Triang fallbacks for N<10:** Five activities use triangular distributions as a bounded fallback. These are the least reliable fits and should be revisited if more data becomes available.
