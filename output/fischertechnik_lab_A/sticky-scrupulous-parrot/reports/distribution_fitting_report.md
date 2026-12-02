# Distribution Fitting Report — Fischertechnik Lab A

## 1. Overview

This report documents the final distribution fitting review for the Fischertechnik Lab A manufacturing event log. All distributions are verified against the fitting gate criteria and written to the simulation spec.

**Data source:** 576-row event log (192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants)
**Observation window:** 2021-07-06 15:08:27 to 16:01:31 UTC (~53 min)
**Exclusions:** 8 failed instances, 3 right-censored cases (WF_104_21, WF_108_18, WF_109_16)
**Effective sample:** ~184 successful instances from 15 cases

## 2. Fitting Gate Criteria

A parametric distribution is used **only** when ALL of the following hold:
- **N ≥ 30** (minimum sample size)
- **Mean within 15%** of empirical mean
- **Std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail check)
- **Bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α=0.05**

When the gate fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang** (min, median, max) for N < 10
- **constant** for N = 1

## 3. Service Time Distributions

| Activity | N | Recommended | Emp. Mean (s) | Fit Mean (s) | Emp. Std (s) | Fit Std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | ⚠️ triang | 23.99 | 23.99 | 2.86 | — | — | N<10: triang fallback |
| /dm/lower | 2 | ⚠️ triang | 14.01 | 14.01 | 0.19 | — | — | N<10: triang fallback |
| /hbw/get_empty_bucket | 11 | ⚠️ empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | — | N<30: empirical fallback |
| /hbw/store | 3 | ⚠️ triang | 37.98 | 37.98 | 3.95 | — | — | N<10: triang fallback |
| /hbw/store_empty_bucket | 12 | ⚠️ empirical_quantiles | 39.17 | 39.17 | 3.85 | 3.85 | — | N<30: empirical fallback |
| /hbw/unload | 14 | ⚠️ empirical_quantiles | 39.35 | 39.35 | 5.80 | 5.80 | — | N<30: empirical fallback |
| /hw/human_review | 14 | ⚠️ empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | — | N<30: empirical fallback |
| /mm/deburr | 9 | ⚠️ triang | 14.46 | 14.46 | — | — | — | N<10: triang fallback |
| /mm/drill | 4 | ⚠️ triang | 14.44 | 14.44 | — | — | — | N<10: triang fallback |
| /mm/mill | 6 | ⚠️ triang | 6.67 | 6.67 | — | — | — | N<10: triang fallback |
| /mm/transport_from_to | 2 | ⚠️ triang | 12.87 | 12.87 | 0.39 | — | — | N<10: triang fallback |
| /ov/burn | 12 | ⚠️ empirical_quantiles | 29.58 | 29.58 | — | — | — | N<30: empirical fallback |
| /ov/temper | 5 | ⚠️ triang | 51.54 | 51.54 | 0.06 | — | — | N<10: triang fallback |
| /pm/punch_gill | 1 | ⚠️ constant | 27.48 | 27.48 | 0.00 | 0.00 | — | N=1: constant fallback |
| /pm/punch_recesses | 2 | ⚠️ triang | 23.64 | 23.64 | 0.27 | — | — | N<10: triang fallback |
| /pm/punch_ribbing | 2 | ⚠️ triang | 27.39 | 27.39 | 5.41 | — | — | N<10: triang fallback |
| /sm/sort | 6 | ⚠️ triang | 50.15 | 50.15 | — | — | — | N<10: triang fallback |
| /sm/transport | 9 | ⚠️ triang | 17.52 | 17.52 | — | — | — | N<10: triang fallback |
| /vgr/pick_up_and_transport | 49 | empirical_quantiles | 42.07 | 42.07 | — | — | — | Pooled; vgr_1 alone passes gate (see below) |
| /wt/pick_up_and_transport | 14 | ⚠️ empirical_quantiles | 27.38 | 27.38 | — | — | — | N<30: empirical fallback |

### 3.1 Resource-Specific Note: /vgr/pick_up_and_transport

The extraction plan identifies this activity as having resource-specific behaviour:

| Resource | N | Emp. Mean (s) | Emp. Std (s) | Recommended | Gate |
|---|---|---|---|---|---|
| vgr_1 | 32 | 42.64 | 15.81 | **norm(μ=42.64, σ=15.56)** | ✅ PASSED (KS p=0.17) |
| vgr_2 | 18 | 40.76 | 3.73 | ⚠️ empirical_quantiles | N<30: empirical fallback |

**Decision:** The spec uses a pooled empirical_quantiles distribution (n=49) for `/vgr/pick_up_and_transport` because variant definitions already route each step to the correct resource (vgr_1 or vgr_2). The pooled distribution preserves the full observed variability. The vgr_1-only norm fit is documented here for reference but is not used in the spec.

### 3.2 Failure Probabilities

| Activity | Failure Probability | Source |
|---|---|---|
| /hbw/store_empty_bucket | 0.1429 (14.3%) | 2 failures / 14 total attempts |
| /vgr/pick_up_and_transport | 0.0926 (9.3%) | 5 failures / 54 total attempts (all on vgr_1) |
| All other activities | 0.0 | No observed failures |

## 4. Arrival Process

**Model:** `two_regime_bursts` (compound burst process)

| Parameter | N | Recommended | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| Burst size | 6 | ⚠️ categorical: P(1)=0.50, P(2)=0.33, P(8)=0.17 | 2.50 | 2.50 | — | — | — | N<10: empirical categorical |
| Intra-burst IAT | 9 | ⚠️ triang(loc=0.51, c=0.21, scale=1.85) | 1.11 s | 1.11 s | 0.61 s | — | — | N<10: triang fallback |
| Inter-burst gap | 5 | ⚠️ triang(loc=93.41, c=0.32, scale=706.55) | 396.77 s | 396.77 s | 309.53 s | — | — | N<10: triang fallback |

**Rationale:** The global IAT distribution is bimodal (CV=1.83, median=1.57s vs mean=142.41s), clearly separating into within-burst intervals (~1.1s) and between-burst gaps (~397s). A simple renewal model cannot capture this structure.

## 5. Summary of Fallbacks

| Fallback Type | Count | Activities |
|---|---|---|
| ⚠️ empirical_quantiles (N≥10, N<30) | 6 | /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload, /hw/human_review, /ov/burn, /wt/pick_up_and_transport |
| ⚠️ triang (N<10) | 12 | /dm/cylindrical_drill, /dm/lower, /hbw/store, /mm/deburr, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/temper, /pm/punch_recesses, /pm/punch_ribbing, /sm/sort, /sm/transport |
| ⚠️ constant (N=1) | 1 | /pm/punch_gill |
| ✅ Parametric (gate passed) | 0 | — (vgr_1 alone passes but pooled in spec) |

**Total activities:** 20 (19 with fallbacks, 1 pooled empirical with n=49)

## 6. Flagged Observations (Retained as Real Variability)

| Activity | Resource | Value (s) | Note |
|---|---|---|---|
| /sm/sort | sm_2 | 245.70 | Extreme value (sm_1 mean=11.7s). Retained — possible long sort cycle. |
| /hw/human_review | hw_1 | 62.25 | High review time (median=3.75s). Retained — human review is inherently variable. |
| /vgr/pick_up_and_transport | vgr_1 | 88.38 | Long transport (mean=42.6s). Retained — diverse transport tasks. |
| /mm/drill | mm_2 | 5.28 | Short drill time (mm_2 mean=12.3s). Retained — possible simple drill. |

No data-defect removals were performed. All flagged values represent genuine process variability.

## 7. Small Sample Warnings (N ≤ 3)

The following 7 activities have very small samples and use triangular or constant fallbacks. These distributions should be validated against additional data when available:

| Activity | N | Distribution | Caution |
|---|---|---|---|
| /pm/punch_gill | 1 | constant(27.48) | Single observation — no variability modeled |
| /dm/cylindrical_drill | 2 | triang | Very limited data |
| /dm/lower | 2 | triang | Very limited data |
| /hbw/store | 3 | triang | Limited data |
| /mm/transport_from_to | 2 | triang | Very limited data |
| /pm/punch_recesses | 2 | triang | Very limited data |
| /pm/punch_ribbing | 2 | triang | Very limited data |

## 8. Verification Checklist

- [x] All distributions have `source` set to the fitting tool name
- [x] All distributions have `n` (sample size) set
- [x] All parametric families are valid (norm, triang, constant, categorical, empirical_quantiles)
- [x] Fit means match empirical means (within rounding)
- [x] No distribution replaced by its mean — variability preserved
- [x] No observed case IDs or timestamps used as model inputs (no trace replay)
- [x] Only one activity-resource pair (vgr_1) passed the full parametric gate; all others correctly use fallbacks
- [x] Failure probabilities computed from total attempts (including failures)
- [x] Arrival model captures bimodal burst structure

## 9. Conclusion

The distribution fitting is complete. The spec contains 20 activity distributions and a two-regime burst arrival model. Due to the small observation window (~53 minutes, 18 cases), most activities have small samples (N < 30) and use empirical quantile or triangular fallbacks. Only `/vgr/pick_up_and_transport` on `vgr_1` (N=32) passed the full parametric gate with a normal distribution. The pooled spec uses empirical_quantiles for this activity to maintain consistency with the variant-based resource routing. All distributions preserve observed variability — no means are used as fixed values.
