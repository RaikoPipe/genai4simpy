# Distribution Fitting Report — Fischertechnik Lab B

**Date:** Finalised during Phase 4d (Distribution Review)
**Data:** 38 cases, 461 activity instances (452 successful), observation span ~86.5 min

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p ≥ 0.05 |

If any criterion fails, the **empirical quantile table** (inverse-CDF sampling) is used as fallback. For N < 10, a **triangular** distribution (min, median, max) is used.

---

## 2. Activity Service-Time Distributions

### 2.1 Parametric Fits (Passed Gate)

| Activity | N | Family | Parameters | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| /hbw/unload | 36 | triang | c=1e-06, loc=32.53, scale=22.09 | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| /ov/burn | 33 | weibull_min | c=0.555, loc=20.78, scale=9.53 | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |

**Notes:**
- `/hbw/unload`: Triangular with c≈0 (mode at max). Mean error 0.06 %, std error 9.4 %. KS p=0.48.
- `/ov/burn`: Weibull with shape < 1 (decreasing hazard). Mean error 7.8 %, std error 8.0 %. KS p=0.48. ⚠️ Resource-specific differences noted (see §3).

### 2.2 Empirical Quantile Fallbacks (N ≥ 10, No Parametric Fit Passed)

| Activity | N | Emp. mean | Emp. std | CV | Fallback reason |
|---|---|---|---|---|---|
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.130 | ⚠️ N=15 < 30 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.074 | ⚠️ N=14 < 30 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.86 | 0.159 | No parametric passed KS |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.431 | ⚠️ N=24 < 30 |
| /mm/deburr | 25 | 14.39 | 0.61 | 0.042 | ⚠️ N=25 < 30 |
| /mm/mill | 19 | 7.61 | 4.13 | 0.543 | ⚠️ N=19 < 30 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.024 | ⚠️ N=14 < 30 |
| /sm/sort | 16 | 14.11 | 9.43 | 0.668 | ⚠️ N=16 < 30 |
| /sm/transport | 21 | 19.87 | 7.21 | 0.363 | ⚠️ N=21 < 30 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.70 | 0.308 | No parametric passed KS |
| /wt/pick_up_and_transport | 37 | 27.45 | 1.69 | 0.061 | No parametric passed KS |

**Notes on notable fallbacks:**
- `/hbw/store_empty_bucket` (N=35): norm and gamma both failed bootstrap KS (p=0.01). The outlier at 9.30 s (one very fast instance) creates a bimodal shape that parametric families cannot capture.
- `/hw/human_review` (N=24): Extremely high CV (1.43). Median 5.6 s but max 98.1 s. Reflects variable human attention.
- `/vgr/pick_up_and_transport` (N=126): Largest sample. norm (mean error 0 %, std error 0.4 %) and triang (mean error 2.6 %, std error 7.0 %) both failed bootstrap KS (p=0.01). The distribution is bimodal (vgr_1 vs vgr_2 have different means: 36.5 vs 40.8 s).
- `/wt/pick_up_and_transport` (N=37): Bimodal due to wt_1 (mean 26.2 s) vs wt_2 (mean 29.5 s). No parametric fit captured this.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Min | Median | Max | Emp. mean | Fit mean | Fallback reason |
|---|---|---|---|---|---|---|---|
| /mm/transport_from_to | 3 | 11.75 | 12.22 | 23.05 | 15.67 | 15.67 | ⚠️ N=3 < 10 |
| /pm/punch_gill | 3 | 27.45 | 27.51 | 28.28 | 27.75 | 27.75 | ⚠️ N=3 < 10 |
| /dm/cylindrical_drill | 4 | 26.91 | 31.77 | 32.81 | 30.82 | 30.50 | ⚠️ N=4 < 10 |
| /dm/lower | 4 | 13.81 | 13.95 | 14.03 | 13.93 | 13.93 | ⚠️ N=4 < 10 |
| /pm/punch_recesses | 5 | 23.16 | 23.38 | 23.61 | 23.35 | 23.38 | ⚠️ N=5 < 10 |
| /pm/punch_ribbing | 5 | 22.83 | 23.19 | 31.36 | 24.75 | 25.79 | ⚠️ N=5 < 10 |
| /mm/drill | 7 | 5.28 | 15.43 | 15.66 | 11.13 | 12.12 | ⚠️ N=7 < 10 |

**Notes:**
- All triangular distributions use (min, median, max) as (a, c, b). Theoretical mean = (a + c + b) / 3.
- `/mm/drill` (N=7): High CV (0.49) with one short observation (5.28 s) and two long ones (~15.5 s). Triangular may not capture this bimodality well.
- `/pm/punch_ribbing` (N=5): Fit mean (25.79) differs from empirical (24.75) by 4.2 % due to the max outlier (31.36 s).

---

## 3. Resource-Specific Analysis

Several activities show significant resource-specific differences. Resource assignment is **deterministic per variant step**, so pooled distributions are used (splitting would leave many groups with N < 10).

### Significant Resource Differences

| Activity | Resource | N | Mean | Std | CV |
|---|---|---|---|---|---|
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.20 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.16 |
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.40 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.01 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.66 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.08 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.32 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.02 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 | 0.02 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.004 |

**Decision:** Pooled distributions retained. The empirical quantile tables for pooled data capture bimodal shapes where resources differ. For `/ov/burn`, the pooled weibull_min fit passes the gate and provides a reasonable average (mean error 7.8 %).

---

## 4. Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 37 | 2 | 5.41 % |
| /hbw/unload | 38 | 2 | 5.26 % |
| /vgr/pick_up_and_transport | 127 | 1 | 0.79 % |
| /wt/pick_up_and_transport | 41 | 4 | 9.76 % |
| **Total** | **243** | **9** | **3.70 %** |

All failures modelled as `on_failure: "retry"`.

---

## 5. Arrival Process

**Model:** `two_regime_bursts`

| Component | N | Family | Emp. mean | Notes |
|---|---|---|---|---|
| burst_size | 14 | categorical | 2.71 cases | ⚠️ Low N; size=1 dominates (57 %) |
| intra_burst_iat | 24 | empirical_quantiles | 2.44 s | ⚠️ N=24 < 30 |
| inter_burst_gap | 13 | empirical_quantiles | 394.67 s | ⚠️ N=13 < 30 |

**Justification for two-regime model:**
- Overall CV = 2.00 (far above 1.0, inconsistent with renewal process)
- Gap-to-burst ratio: 161.5× (clear bimodal separation)
- Classification threshold: 17.85 s (data-driven, log-space separation = 0.88)
- 14 bursts over 38 cases in ~86.5 min

**Burst size distribution:**

| Size | Count | Probability |
|---|---|---|
| 1 | 8 | 0.571 |
| 2 | 1 | 0.071 |
| 4 | 2 | 0.143 |
| 5 | 1 | 0.071 |
| 6 | 1 | 0.071 |
| 9 | 1 | 0.071 |

⚠️ **Low confidence:** Only 14 bursts observed. The categorical distribution is sparse — sizes 2, 5, 6, 9 each appear only once.

---

## 6. Summary

| Category | Count | Details |
|---|---|---|
| Parametric (passed gate) | 2 | /hbw/unload (triang), /ov/burn (weibull_min) |
| Empirical quantile (N ≥ 10) | 11 | No parametric fit passed gate |
| Triangular (N < 10) | 7 | Too few observations for quantiles |
| **Total activities** | **20** | |

### Warnings

1. ⚠️ **18 of 20 activities** use empirical/triangular fallbacks (only 2 parametric fits). This is expected given the small dataset (38 cases, 461 instances).
2. ⚠️ **7 activities** have N < 10 (triangular fallbacks). These are low-confidence estimates.
3. ⚠️ **Resource-specific differences** are significant for /ov/burn, /mm/mill, /sm/sort, /sm/transport, and /wt/pick_up_and_transport but are absorbed into pooled distributions.
4. ⚠️ **Arrival process** has low N for all components (13–24 observations). The two-regime structure is well-supported, but parameter estimates have high uncertainty.

### No Changes Required

All distributions in the spec are verified:
- ✅ Every distribution has `source` and `n` set
- ✅ All families are valid (triang, empirical_quantiles, weibull_min, categorical)
- ✅ Parametric fits pass all gate criteria (mean within 15 %, std within 25 %, p99 ≤ 2×max, KS p ≥ 0.05)
- ✅ Empirical quantile tables preserve observed means exactly
- ✅ Triangular fallbacks use (min, median, max) for N < 10
- ✅ No observed case IDs or timestamps used as model inputs
