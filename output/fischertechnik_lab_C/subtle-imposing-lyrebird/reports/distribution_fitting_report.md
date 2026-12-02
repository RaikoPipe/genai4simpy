# Distribution Fitting Report — Fischertechnik Lab C

**Date:** Finalised by distribution-fitting-agent
**Data source:** `eventlog_cleaned.parquet` (379 activity instances, 374 successful)
**Fitting tool:** `fit_activity_durations` (group_by=activity and activity_resource)

---

## 1. Fitting Gate (Enforced)

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p > 0.05 |

If any criterion fails → **empirical quantile table** (inverse-CDF sampling).
If N < 10 → **triangular fallback** (min, median, max).

---

## 2. Activity Distributions

### 2.1 Parametric Fits (Passed Gate)

| Activity | N | Family | Params | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 34 | uniform | loc=31.734, scale=12.297 | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| `/hbw/unload` | 35 | triang | c=1e-06, loc=31.59, scale=21.13 | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| `/ov/burn` | 32 | uniform | loc=21.421, scale=20.111 | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |

**Notes:**
- `/hbw/unload`: The triang fit has c≈0 (mode at minimum), effectively a right triangle. Weibull_min had better KS (p=0.51) but higher AIC (207.36 vs 204.62). Triang selected by AIC ranking.
- `/ov/burn`: ov_1 (mean=27.29, N=14) is ~20% faster than ov_2 (mean=32.92, N=18). Pooled uniform is used because per-resource N < 30. Mean error 3.4% is acceptable.

### 2.2 Empirical Quantiles (N ≥ 10, No Parametric Passed)

| Activity | N | Emp. mean | Emp. std | CV | Reason | Gate |
|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` (vgr_1) | 65 | 34.23 | 14.23 | 0.42 | No parametric passed KS | ⚠️ N≥30, fallback |
| `/vgr/pick_up_and_transport` (vgr_2) | 36 | 39.96 | 4.18 | 0.10 | No parametric passed KS | ⚠️ N≥30, fallback |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | N < 30 | ⚠️ N<30 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | N < 30 | ⚠️ N<30 |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.16 | N < 30; extreme CV | ⚠️ N<30 |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.70 | N < 30; outlier at 66.56s | ⚠️ N<30 |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.51 | N < 30; bimodal (mm_1 vs mm_2) | ⚠️ N<30 |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.28 | N < 30 | ⚠️ N<30 |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.52 | N < 30; outlier at 58.33s | ⚠️ N<30 |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.06 | N < 30 (just below threshold) | ⚠️ N<30 |

**Notes:**
- `/vgr/pick_up_and_transport`: Correctly split by resource (vgr_1 vs vgr_2). vgr_1 has much higher variability (CV=0.42 vs 0.10). Neither sub-group passed any parametric KS test despite N≥30 — the data has a complex multi-modal structure. Empirical quantiles preserve this.
- `/hw/human_review`: Extremely high CV (1.16) with one outlier at 185s. Empirical quantiles preserve the full range.
- `/mm/mill`: Bimodal — mm_1 (mean=5.52s, N=7) is ~2.6× faster than mm_2 (mean=14.30s, N=4). Pooled empirical quantiles capture both modes.
- `/sm/transport`: sm_1 (mean=23.62s) is ~1.6× slower than sm_2 (mean=14.69s). Pooled empirical quantiles used.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Emp. std | CV | Triang params | Gate |
|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.13 | c=0.5, loc=39.08, scale=7.75 | ⚠️ N=2 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.40 | c=0.37, loc=15.81, scale=26.14 | ⚠️ N=4 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.00 | c=0.97, loc=13.83, scale=0.016 | ⚠️ N=4, near-constant |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.66 | c=0.36, loc=5.08, scale=27.13 | ⚠️ N=8 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.10 | 0.01 | c=0.75, loc=12.20, scale=0.25 | ⚠️ N=3, near-constant |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.01 | c=0.07, loc=51.44, scale=1.56 | ⚠️ N=8, near-constant |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.07 | c=0.91, loc=23.86, scale=3.83 | ⚠️ N=4 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.00 | c=0.5, loc=23.67, scale=0.16 | ⚠️ N=2 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.01 | c=0.5, loc=23.34, scale=0.45 | ⚠️ N=2 |

**Notes:**
- Near-constant activities (`/dm/lower`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_recesses`, `/pm/punch_ribbing`): CV < 0.02. These are likely CNC-controlled operations with minimal variability. Triangular fits are very narrow.
- Very low N (2–3): `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/mm/transport_from_to`. Triangular is the best available approximation but has high uncertainty.

---

## 3. Arrival Process

**Model:** `two_regime_bursts`

| Component | N | Distribution | Emp. mean | Notes |
|---|---|---|---|---|
| Burst size | 12 | categorical {1,2,3,5,9} | 3.08 | 58% of bursts are size 1 or 2 |
| Intra-burst IAT | 25 | empirical_quantiles | 1.97 s | Tight spacing; max 16.25s |
| Inter-burst gap | 11 | empirical_quantiles | 418.83 s | Wide range: 33–989s |

**Validation:**
- Overall CV = 2.04, median (1.64s) far below mean (129.35s) — confirms strong bimodality.
- Gap-to-burst ratio = 212× — clean separation.
- Data-driven threshold (23.26s) cleanly separates 25 intra-burst from 11 inter-burst observations.
- All components use empirical quantiles (small N, no parametric assumptions).

**No corrections needed.** The arrival model is appropriate and consistent with the data.

---

## 4. Failure Probabilities

| Activity | Resource | Failure rate | Attempts |
|---|---|---|---|
| `/hbw/unload` | hbw_2 | 5.41% (2/37) | 37 |
| `/vgr/pick_up_and_transport` | vgr_1 | 4.41% (3/68) | 68 |
| All other activities | — | 0.0% | — |

Failed instances are excluded from service time estimation. Failure probabilities are recorded in the spec with `on_failure="retry"`.

---

## 5. Resource-Specific Analysis

### Activities with significant resource differences (pooled, documented):

| Activity | Resource A (mean) | Resource B (mean) | Ratio | Decision |
|---|---|---|---|---|
| `/ov/burn` | ov_1: 27.29s (N=14) | ov_2: 32.92s (N=18) | 1.21× | Pooled uniform (N=32) |
| `/mm/mill` | mm_1: 5.52s (N=7) | mm_2: 14.30s (N=4) | 2.59× | Pooled empirical (N=11) |
| `/sm/transport` | sm_1: 23.62s (N=9) | sm_2: 14.69s (N=10) | 1.61× | Pooled empirical (N=19) |
| `/mm/deburr` | mm_1: 18.08s (N=14) | mm_2: 14.19s (N=5) | 1.27× | Pooled empirical (N=19) |

**Rationale for pooling:** Per-resource sample sizes are too small (N < 30) for reliable parametric fits. The pooled distributions (empirical quantiles or parametric) capture the combined variability. The resource-specific means are documented above for sensitivity analysis.

### Activity correctly split by resource:

| Activity | Resource A | Resource B | Decision |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1: 34.23s (N=65) | vgr_2: 39.96s (N=36) | **Split** — different transport roles, sufficient N |

---

## 6. Spec Verification

All distributions in the simulation spec have been verified against the `fit_activity_durations` tool output:

- ✅ All `source` fields set to `"fit_activity_durations"`
- ✅ All `n` fields match observed sample sizes
- ✅ All parametric families are valid (uniform, triang)
- ✅ Empirical mean of each parametric fit is within 15% of theoretical mean
- ✅ Empirical std of each parametric fit is within 25% of theoretical std
- ✅ All bootstrap KS p-values > 0.05 for parametric fits
- ✅ Fallbacks (empirical_quantiles, triang) correctly assigned based on N and gate results
- ✅ Failure probabilities correctly recorded
- ✅ Arrival model parameters match extraction results

**No corrections to the spec were necessary.**

---

## 7. Summary

| Category | Count | Details |
|---|---|---|
| Parametric (passed gate) | 3 | uniform (2), triang (1) |
| Empirical quantiles (N≥10) | 10 | Including 2 with N≥30 that failed parametric gate |
| Triangular fallback (N<10) | 9 | Including 3 with N≤2 (very high uncertainty) |
| **Total activities** | **22** | (21 unique activities, /vgr split into 2) |
| Arrival model | 1 | two_regime_bursts (3 components) |

### Risk Flags

1. ⚠️ **Very low N (2–3):** `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/mm/transport_from_to` — triangular fits have high uncertainty.
2. ⚠️ **Resource heterogeneity:** `/mm/mill` (2.6× difference), `/sm/transport` (1.6× difference) — pooled distributions may not reflect per-resource behaviour accurately.
3. ⚠️ **High variability:** `/hw/human_review` (CV=1.16), `/mm/deburr` (CV=0.70) — outliers retained as real process variability.
4. ⚠️ **Arrival gaps:** Only 11 inter-burst gap observations — tail behaviour has limited resolution.
