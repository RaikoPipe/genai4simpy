# Distribution Fitting Report — Fischertechnik Lab B

## 1. Overview

This report documents the final distribution fitting decisions for the Fischertechnik Lab B simulation. All distributions are recorded in the simulation spec (`activities` and `arrivals` sections).

**Data source:** `eventlog_cleaned.parquet` (1383 rows, 461 activity instances, 38 cases)
**Service times:** 452 successful instances (9 failures excluded)
**Arrivals:** 38 case releases over ~99 minutes (5943.7 s window)

**Fitting gate (enforced):** A parametric family is used only when ALL of the following hold:
- N ≥ 30
- Theoretical mean within 15% of empirical mean
- Theoretical std within 25% of empirical std
- p99 ≤ 2 × observed max (tail ratio)
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α=0.05

Otherwise, the empirical quantile table (inverse-CDF sampling) is used for N ≥ 10, or triangular(min, median, max) for N < 10.

---

## 2. Activity Service Times

### 2.1 Summary

| Category | Count | Activities |
|---|---|---|
| Parametric (gate passed) | 2 | /hbw/unload, /ov/burn |
| Empirical quantiles (N ≥ 10) | 11 | /hbw/get_empty_bucket, /hbw/store, /hbw/store_empty_bucket, /hw/human_review, /mm/deburr, /mm/mill, /ov/temper, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport |
| Triangular fallback (N < 10) | 7 | /dm/cylindrical_drill, /dm/lower, /mm/drill, /mm/transport_from_to, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |

### 2.2 Detailed Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | ⚠️ 4 | triang (fallback) | 30.82 | 30.50 | 2.65 | — | — | N<10 |
| /dm/lower | ⚠️ 4 | triang (fallback) | 13.93 | 13.93 | 0.11 | — | — | N<10 |
| /hbw/get_empty_bucket | ⚠️ 15 | empirical_quantiles | 39.40 | 39.40 | 5.11 | 5.11 | — | N<30 |
| /hbw/store | ⚠️ 14 | empirical_quantiles | 37.73 | 37.73 | 2.80 | 2.80 | — | N<30 |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 36.82 | 36.82 | 5.86 | 5.86 | — | No parametric passed |
| /hbw/unload | 36 | **triang** | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASSED |
| /hw/human_review | ⚠️ 24 | empirical_quantiles | 20.92 | 20.92 | 29.94 | 29.94 | — | N<30 |
| /mm/deburr | ⚠️ 25 | empirical_quantiles | 14.39 | 14.39 | 0.61 | 0.61 | — | N<30 |
| /mm/drill | ⚠️ 7 | triang (fallback) | 11.13 | 12.12 | 5.46 | — | — | N<10 |
| /mm/mill | ⚠️ 19 | empirical_quantiles | 7.61 | 7.61 | 4.13 | 4.13 | — | N<30 |
| /mm/transport_from_to | ⚠️ 3 | triang (fallback) | 15.67 | 15.67 | 6.39 | — | — | N<10 |
| /ov/burn | 33 | **weibull_min** | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASSED |
| /ov/temper | ⚠️ 14 | empirical_quantiles | 52.69 | 52.69 | 1.28 | 1.28 | — | N<30 |
| /pm/punch_gill | ⚠️ 3 | triang (fallback) | 27.75 | 27.75 | 0.46 | — | — | N<10 |
| /pm/punch_recesses | ⚠️ 5 | triang (fallback) | 23.35 | 23.38 | 0.18 | — | — | N<10 |
| /pm/punch_ribbing | ⚠️ 5 | triang (fallback) | 24.75 | 25.79 | 3.70 | — | — | N<10 |
| /sm/sort | ⚠️ 16 | empirical_quantiles | 14.11 | 14.11 | 9.43 | 9.43 | — | N<30 |
| /sm/transport | ⚠️ 21 | empirical_quantiles | 19.87 | 19.87 | 7.21 | 7.21 | — | N<30 |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 37.94 | 37.94 | 11.70 | 11.70 | — | No parametric passed |
| /wt/pick_up_and_transport | 37 | empirical_quantiles | 27.45 | 27.45 | 1.69 | 1.69 | — | No parametric passed |

**Legend:**
- ⚠️ = N < 30 (low-sample warning)
- ✅ PASSED = parametric fit passed all gate criteria
- "No parametric passed" = N ≥ 30 but no candidate family passed the moment/tail gate + bootstrap KS test
- "—" = not applicable (empirical quantile table is the data itself; triangular fallback has no KS test)

### 2.3 Parametric Fits (Gate Passed)

#### /hbw/unload (N=36) — triang
- **Parameters:** c=1e-06, loc=32.53, scale=22.09 (effectively near-uniform)
- **Mean error:** 0.06% | **Std error:** 9.37% | **Tail ratio:** 1.00
- **KS p-value:** 0.48 (bootstrap, B=99)
- **Gate:** ✅ All criteria met. Mean within 15%, std within 25%, tail ≤ 2×max, KS not rejected.
- **Note:** gamma and lognorm also passed the gate but triang has the lowest AIC (217.16 vs 219.34 vs 226.17).

#### /ov/burn (N=33) — weibull_min
- **Parameters:** c=0.55, loc=20.78, scale=9.53
- **Mean error:** 7.75% | **Std error:** 7.97% | **Tail ratio:** 0.78
- **KS p-value:** 0.48 (bootstrap, B=99)
- **Gate:** ✅ All criteria met. Mean within 15%, std within 25%, tail ≤ 2×max, KS not rejected.
- **Note:** Heavy tail driven by ov_2 outlier (max=218.69s). Only weibull_min passed; lognorm failed std gate (52.85% error), expon failed std gate (26.4% error), triang failed mean gate (144.8% error).

### 2.4 Activities Where N ≥ 30 but No Parametric Passed

Three activities had sufficient samples but no parametric fit passed the full gate:

| Activity | N | Best candidate | Reason for rejection |
|---|---|---|---|
| /hbw/store_empty_bucket | 35 | norm (KS p=0.01) | Bootstrap KS rejected at α=0.05 |
| /vgr/pick_up_and_transport | 126 | triang (KS p=0.01) | Bootstrap KS rejected at α=0.05 |
| /wt/pick_up_and_transport | 37 | weibull_min | Failed std gate (186.6% error) |

All three use empirical quantile tables to preserve observed variability.

### 2.5 Low-Sample Activities (N < 10)

Seven activities use triangular(min, median, max) fallbacks:

| Activity | N | min | median | max | CV | Variant(s) |
|---|---|---|---|---|---|---|
| /mm/transport_from_to | 3 | 11.75 | 12.22 | 23.05 | 0.41 | WF_1107 |
| /pm/punch_gill | 3 | 27.45 | 27.51 | 28.28 | 0.02 | WF_104 |
| /dm/cylindrical_drill | 4 | 26.91 | 31.77 | 32.81 | 0.09 | WF_1106 |
| /dm/lower | 4 | 13.81 | 13.95 | 14.03 | 0.01 | WF_102 |
| /pm/punch_recesses | 5 | 23.16 | 23.38 | 23.61 | 0.01 | WF_103 |
| /pm/punch_ribbing | 5 | 22.83 | 23.19 | 31.36 | 0.15 | WF_109, WF_1107 |
| /mm/drill | 7 | 5.28 | 15.43 | 15.66 | 0.49 | WF_102, WF_108 |

These are rare-variant activities. The triangular fallback preserves the observed range and central tendency. Revisit with more data if simulation results are sensitive to these activities.

---

## 3. Resource-Specific Analysis

The extraction plan flagged several activities with potential resource-specific differences. The `fit_activity_durations(group_by="activity_resource")` results are summarized below.

### 3.1 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| ov_1 | 21 | 26.79 | 5.27 | 0.20 |
| ov_2 | 12 | 47.03 | 54.72 | 1.16 |

ov_2 is ~1.8× slower with extreme variability (max=218.69s). The pooled weibull_min fit captures this bimodal behavior through its heavy tail. The pooled distribution is retained because: (1) the variant spec routes each case to a specific resource, (2) the pooled fit passes the gate, and (3) splitting would leave ov_2 with N=12 (triangular fallback), losing the heavy-tail information.

### 3.2 /mm/mill (mm_1 vs mm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| mm_1 | 15 | 5.80 | 2.30 | 0.40 |
| mm_2 | 4 | 14.40 | 0.21 | 0.01 |

mm_2 is ~2.5× slower. The pooled empirical quantile table captures both modes. Splitting would leave mm_2 with N=4 (triangular fallback). Pooled distribution retained.

### 3.3 /mm/deburr (mm_1 vs mm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| mm_1 | 21 | 14.41 | 0.67 | 0.05 |
| mm_2 | 4 | 14.32 | 0.12 | 0.01 |

Means are nearly identical. Pooled distribution is appropriate.

### 3.4 /sm/sort (sm_1 vs sm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| sm_1 | 10 | 16.92 | 11.15 | 0.66 |
| sm_2 | 6 | 9.43 | 0.78 | 0.08 |

sm_1 is ~1.8× slower with high variability. The pooled empirical quantile table captures both modes. Splitting would leave sm_2 with N=6 (triangular fallback). Pooled distribution retained.

### 3.5 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| sm_1 | 13 | 23.20 | 7.43 | 0.32 |
| sm_2 | 8 | 14.46 | 0.25 | 0.02 |

sm_1 is ~1.6× slower. Pooled empirical quantile table captures both modes. Pooled distribution retained.

### 3.6 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| wt_1 | 23 | 26.20 | 0.59 | 0.02 |
| wt_2 | 14 | 29.50 | 0.13 | 0.00 |

wt_2 is ~1.1× slower. Both are very consistent. The pooled empirical quantile table captures the bimodal structure. Pooled distribution retained.

### 3.7 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| vgr_1 | 84 | 36.50 | 13.82 | 0.38 |
| vgr_2 | 42 | 40.83 | 4.23 | 0.10 |

vgr_2 is ~1.1× slower but much more consistent. The pooled empirical quantile table captures the full range. Pooled distribution retained.

### 3.8 Decision: Pooled vs Resource-Specific

**Decision: All activities use pooled (per-activity) distributions.**

Rationale:
1. The variant spec already routes each case to specific resources, so the simulation correctly assigns work.
2. Splitting by resource would leave many groups with N < 10, degrading to triangular fallbacks and losing tail information.
3. The pooled empirical quantile tables naturally capture bimodal behavior where resource differences exist.
4. Resource-specific differences are documented in assumptions.

---

## 4. Arrival Process

### 4.1 Model: two_regime_bursts

The arrival process is modeled as a compound burst process with three components:

| Component | N | Distribution | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|---|---|---|---|---|---|---|---|
| burst_size | ⚠️ 14 | categorical {1,2,4,5,6,9} | 2.71 | 2.71 | — | — | Empirical (discrete) |
| intra_burst_iat | ⚠️ 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | N<30 |
| inter_burst_gap | ⚠️ 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | N<30 |

### 4.2 Justification

- **Regime decomposition:** Clear bimodal IAT distribution (CV ≈ 2.0, median=3.19s vs mean=140.25s). Log-separation=0.882, gap-to-burst ratio=161.5.
- **Burst size:** 14 bursts observed. Over half are single-case (size=1). Larger bursts (4–9) account for the remaining half. Categorical distribution preserves the exact observed frequencies.
- **Intra-burst IAT:** 24 observations, mean=2.44s, CV≈1.0. Empirical quantiles preserve the observed spacing.
- **Inter-burst gap:** 13 observations, mean=394.67s, CV≈0.9. Range: 32s to 1337s. Empirical quantiles preserve the full gap distribution.

All three components use empirical representations to avoid parametric assumptions on small samples.

---

## 5. Failure Probabilities

| Activity | Failures | Total attempts | Failure probability |
|---|---|---|---|
| /wt/pick_up_and_transport | 4 | 41 | 0.0976 |
| /hbw/store_empty_bucket | 2 | 37 | 0.0541 |
| /hbw/unload | 2 | 38 | 0.0526 |
| /vgr/pick_up_and_transport | 1 | 127 | 0.0079 |

All other 16 activities had 0 failures. Failure probabilities are empirical rates (failed / total attempts) and are recorded in the `activities` section.

---

## 6. Spec Verification

### 6.1 Activities Section

All 20 activities in the spec have been verified against the authoritative `fit_activity_durations` output:

- ✅ All distributions have `source` = "fit_activity_durations"
- ✅ All distributions have `n` set correctly
- ✅ Parametric fits (/hbw/unload, /ov/burn) pass all gate criteria
- ✅ Empirical quantile tables have 21 quantile points (0.0 to 1.0 in 0.05 steps)
- ✅ Triangular fallbacks use (min, median, max) for N < 10
- ✅ Failure probabilities match the empirical rates
- ✅ `on_failure` = "retry" for all activities
- ✅ Eligible resources match the variant routing

### 6.2 Arrivals Section

- ✅ Model: `two_regime_bursts`
- ✅ burst_size: categorical with 6 values, probabilities sum to 1.0
- ✅ intra_burst_iat: empirical_quantiles with 21 quantile points
- ✅ inter_burst_gap: empirical_quantiles with 21 quantile points
- ✅ All components have `source` and `n` set

### 6.3 No Corrections Required

The spec is consistent with the fitting results. No corrections were made.

---

## 7. Assumptions and Limitations

1. **Low-sample activities (7 activities, N < 10):** Triangular fallbacks are used. These are rare-variant activities. Simulation results may be sensitive to these distributions; revisit with more data.
2. **Resource-specific differences:** Pooled distributions are used for all activities. Resource-specific means differ for /ov/burn (ov_1: 26.8s vs ov_2: 47.0s), /mm/mill (mm_1: 5.8s vs mm_2: 14.4s), /sm/sort (sm_1: 16.9s vs sm_2: 9.4s), /sm/transport (sm_1: 23.2s vs sm_2: 14.5s), /wt/pick_up_and_transport (wt_1: 26.2s vs wt_2: 29.5s), and /vgr/pick_up_and_transport (vgr_1: 36.5s vs vgr_2: 40.8s). The pooled distributions capture the combined variability.
3. **Outliers retained:** Extreme values (e.g., /ov/burn max=218.69s, /hw/human_review max=98.14s) are kept as real process variability.
4. **Arrival process:** Only 14 bursts and 13 gaps observed. The empirical quantile tables may not generalize well beyond the observed range.
5. **Failure probabilities:** Based on very small counts (1–4 failures per activity). These are empirical rates and may not be stable.

---

## 8. Final Status

| Section | Status | Notes |
|---|---|---|
| activities | ✅ Finalized | 2 parametric, 11 empirical, 7 triangular |
| arrivals | ✅ Finalized | two_regime_bursts, all empirical |

**No corrections to the spec were required.** All distributions are consistent with the fitting gate and the authoritative `fit_activity_durations` output.
