# Distribution Fitting Report

## 1. Overview

This report documents the review and finalisation of all distributions in the simulation spec sections `activities` and `arrivals` for the Fischertechnik lab.

| Attribute | Value |
|---|---|
| Total activity instances | 192 (184 success, 8 failure) |
| Distinct activities | 20 |
| Cases excluded from estimation | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 |
| Duration unit | seconds |
| Failed attempts in duration fitting | Excluded (failure probability recorded separately) |
| Parametric fits passing gate | **0** (all activities use fallback distributions) |

---

## 2. Gate Criteria

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | Within 15% of empirical mean |
| Theoretical std | Within 25% of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 (not rejected) |

When any criterion fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for 10 ≤ N < 30
- **triang** (min, median, max) for N < 10
- **constant** for N = 1

---

## 3. Activities — Distribution Summary

All 20 activities use fallback distributions. No parametric fit passed the full gate.

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | ⚠️ 2 | triang | 23.99 | 23.99 | 2.86 | 1.07 | N/A | FALLBACK (N<10) |
| /dm/lower | ⚠️ 2 | triang | 14.01 | 14.01 | 0.19 | 0.07 | N/A | FALLBACK (N<10) |
| /hbw/get_empty_bucket | ⚠️ 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | N/A | FALLBACK (N<30) |
| /hbw/store | ⚠️ 3 | triang | 37.98 | 37.98 | 3.95 | 2.00 | N/A | FALLBACK (N<10) |
| /hbw/store_empty_bucket | ⚠️ 11 | empirical_quantiles | 38.65 | 38.65 | 7.55 | 7.55 | N/A | FALLBACK (N<30) |
| /hbw/unload | ⚠️ 13 | empirical_quantiles | 38.95 | 38.95 | 11.06 | 11.06 | N/A | FALLBACK (N<30) |
| /hw/human_review | ⚠️ 14 | empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | N/A | FALLBACK (N<30) |
| /mm/deburr | ⚠️ 9 | triang | 14.46 | 14.50 | 0.36 | 0.26 | N/A | FALLBACK (N<10) |
| /mm/drill | ⚠️ 4 | triang | 14.44 | 13.99 | 6.57 | 4.08 | N/A | FALLBACK (N<10) |
| /mm/mill | ⚠️ 6 | triang | 6.67 | 8.20 | 3.80 | 2.22 | N/A | FALLBACK (N<10) |
| /mm/transport_from_to | ⚠️ 2 | triang | 12.87 | 12.87 | 0.39 | 0.14 | N/A | FALLBACK (N<10) |
| /ov/burn | ⚠️ 12 | empirical_quantiles | 29.58 | 29.58 | 6.67 | 6.67 | N/A | FALLBACK (N<30) |
| /ov/temper | ⚠️ 5 | triang | 51.54 | 51.54 | 0.06 | 0.04 | N/A | FALLBACK (N<10) |
| /pm/punch_gill | ⚠️ 1 | constant | 27.48 | 27.48 | 0.00 | 0.00 | N/A | FALLBACK (N<10) |
| /pm/punch_recesses | ⚠️ 2 | triang | 23.64 | 23.64 | 0.27 | 0.10 | N/A | FALLBACK (N<10) |
| /pm/punch_ribbing | ⚠️ 2 | triang | 27.39 | 27.39 | 5.41 | 2.02 | N/A | FALLBACK (N<10) |
| /sm/sort | ⚠️ 6 | triang | 50.15 | 88.73 | 95.83 | 56.30 | N/A | FALLBACK (N<10) |
| /sm/transport | ⚠️ 9 | triang | 17.52 | 18.07 | 3.01 | 1.89 | N/A | FALLBACK (N<10) |
| /vgr/pick_up_and_transport | 48 | empirical_quantiles | 42.04 | 42.04 | 13.40 | 13.40 | N/A | FALLBACK (no parametric passed) |
| /wt/pick_up_and_transport | ⚠️ 14 | empirical_quantiles | 27.38 | 27.38 | 1.55 | 1.55 | N/A | FALLBACK (N<30) |

**Legend:** ⚠️ = N < 30 (small sample); N/A = not applicable for fallback distributions

### 3.1 VGR Transport — Largest Sample (N=48)

The `/vgr/pick_up_and_transport` activity has the largest sample (N=48, excluding failures). Despite N ≥ 30, **no parametric fit passed the bootstrap KS test**:

| Distribution | AIC | Mean rel. err | Std rel. err | KS p-value | Gate |
|---|---|---|---|---|---|
| norm | 444.58 | 0.0% | 0.9% | 0.02 | REJECTED (KS) |
| lognorm | 444.86 | 0.0% | 1.5% | 0.02 | REJECTED (KS) |
| gamma | 444.97 | 0.0% | 1.4% | 0.01 | REJECTED (KS) |
| triang | 455.14 | 12.6% | 25.8% | — | REJECTED (moments) |

The bimodal nature of VGR transport times (short routes ~13-20s, long routes ~40-88s) prevents any single parametric family from fitting well. The empirical_quantiles table preserves the observed bimodality.

### 3.2 Failure Probabilities

| Activity | Total attempts | Failures | Failure rate |
|---|---|---|---|
| /vgr/pick_up_and_transport | 53 | 5 | **9.4%** |
| /hbw/store_empty_bucket | 13 | 2 | **15.4%** |
| All other activities | 126 | 0 | 0.0% |

Failed attempts are excluded from duration fitting but included in failure rate calculation. Both status codes (401, 418) are treated as a unified retry mechanism.

---

## 4. Arrivals — Distribution Summary

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | ⚠️ 5 | categorical | 2.8 | 2.8 | — | — | N/A | FALLBACK (discrete) |
| intra_burst_iat | ⚠️ 9 | triang | 1.11 | 1.11 | 0.61 | 0.35 | N/A | FALLBACK (N<10) |
| inter_burst_gap | ⚠️ 4 | triang | 472.61 | 472.61 | 299.00 | 230.00 | N/A | FALLBACK (N<10) |

**Model: `two_regime_bursts`**

| Component | Values/Params | Mean | N |
|---|---|---|---|
| burst_size | values=[1, 2, 8], probs=[0.4, 0.4, 0.2] | 2.8 | 5 |
| intra_burst_iat | triang(loc=0.51, c=0.21, scale=1.85) | 1.11 | 9 |
| inter_burst_gap | triang(loc=139.11, c=0.51, scale=660.85) | 472.61 | 4 |

The two-regime burst model is appropriate:
- CV of overall IAT = 1.86 (far exceeds 1.0, indicating non-renewal process)
- Gap-to-burst ratio = 427× (clear separation between regimes)
- Log separation = 0.96 (strong bimodality)

---

## 5. Small Sample Flags (N < 5)

The following 8 activities have very small samples and are flagged for expert review:

| Activity | N | Distribution | Empirical values | Concern |
|---|---|---|---|---|
| /pm/punch_gill | 1 | constant(27.48) | 27.48 | Single observation; no variability captured |
| /dm/cylindrical_drill | 2 | triang | 21.97, 26.02 | Very small sample |
| /dm/lower | 2 | triang | 13.88, 14.14 | Very small sample |
| /mm/transport_from_to | 2 | triang | 12.59, 13.14 | Very small sample |
| /pm/punch_recesses | 2 | triang | 23.45, 23.83 | Very small sample |
| /pm/punch_ribbing | 2 | triang | 23.56, 31.22 | Very small sample |
| /hbw/store | 3 | triang | 34.64, 36.97, 42.34 | Small sample |
| /mm/drill | 4 | triang | 5.28, 15.52, 16.06, 20.91 | Small sample; high CV (0.45) |

**Recommendation:** These activities should be revisited with more data. The triangular fallbacks (min, median, max) are reasonable approximations but may not capture the true distribution shape.

---

## 6. Resource-Specific Observations

### 6.1 VGR Transport (vgr_1 vs vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 37 | 40.20 | 16.21 | 0.40 | 13.11 | 88.38 |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 |

**Observation:** vgr_1 serves diverse routes with high variability (CV=0.40), while vgr_2 serves a single route with very low variability (CV=0.09). Means are similar (~40s). The pooled empirical_quantiles distribution is used; resource-specific distributions are available for model refinement.

**Note:** vgr_1 alone (N=37) passed the bootstrap KS test with a triang fit (p=0.22), but vgr_2 (N=18) did not meet the N≥30 threshold. The pooled distribution is retained for simplicity.

### 6.2 Sort Activity (sm_1 vs sm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 4 | 11.70 | 2.28 | 0.20 | 8.58 | 13.95 |
| sm_2 | 2 | 127.03 | 167.82 | 1.32 | 8.36 | 245.70 |

**Observation:** Extreme difference between resources. sm_2 has one very long observation (245.7s) that dominates the pooled mean. The pooled triang fallback has a theoretical mean (88.73s) that is 77% higher than the empirical mean (50.15s) due to the extreme outlier. **This discrepancy should be flagged for expert review.**

### 6.3 Mill Activity (mm_1 vs mm_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 5 | 5.12 | 0.10 | 0.02 | 5.05 | 5.28 |
| mm_2 | 1 | 14.44 | 0.00 | — | 14.44 | 14.44 |

**Observation:** mm_1 is very consistent (~5.1s). The single mm_2 observation (14.44s) is much longer. The pooled triang fallback has a theoretical mean (8.20s) that is 23% higher than the empirical mean (6.67s). **This discrepancy should be flagged for expert review.**

### 6.4 Other Resource-Specific Notes

- **/ov/burn:** ov_1 (n=8, mean=27.2s) vs ov_2 (n=5, mean=34.8s). Moderate difference; pooled.
- **/sm/transport:** sm_1 (n=5, mean=19.9s) vs sm_2 (n=4, mean=14.5s). Different means; pooled.
- **/wt/pick_up_and_transport:** wt_1 (n=8, mean=26.1s) vs wt_2 (n=6, mean=29.1s). Different means; pooled.
- **/mm/deburr:** mm_1 (n=8, mean=14.5s) vs mm_2 (n=1, mean=14.2s). Consistent; pooled.

---

## 7. Spec Verification

### 7.1 Activities Section

| Check | Status |
|---|---|
| All 20 activities present | ✅ |
| All have `source` = "fit_activity_durations" | ✅ |
| All have `n` set | ✅ |
| All have valid family (triang, empirical_quantiles, constant) | ✅ |
| All have `failure_probability` set | ✅ |
| All have `on_failure` = "retry" | ✅ |
| All have `eligible_resources` set | ✅ |
| No parametric fit used without passing gate | ✅ |
| No distribution replaced by mean | ✅ |

### 7.2 Arrivals Section

| Check | Status |
|---|---|
| Model = "two_regime_bursts" | ✅ |
| burst_size has values, probs, mean, n, source | ✅ |
| intra_burst_iat has params, mean, n, source | ✅ |
| inter_burst_gap has params, mean, n, source | ✅ |
| No observed timestamps in spec (no trace replay) | ✅ |

---

## 8. Conclusions

1. **All distributions are confirmed as appropriate fallbacks.** No parametric fit passed the full gate (N≥30, moments, tail, bootstrap KS). This is expected given the small sample sizes (most activities have N < 15).

2. **The spec sections `activities` and `arrivals` are correct and require no changes.** All distributions use appropriate fallback families:
   - empirical_quantiles for 10 ≤ N < 30 (preserves observed variability)
   - triang (min, median, max) for N < 10
   - constant for N = 1

3. **8 activities have very small samples (N < 5)** and are flagged for expert review. These should be revisited with more data.

4. **Two activities have notable mean discrepancies** between empirical and theoretical means due to extreme outliers:
   - `/sm/sort`: theoretical mean (88.73s) is 77% higher than empirical (50.15s)
   - `/mm/mill`: theoretical mean (8.20s) is 23% higher than empirical (6.67s)

5. **The two-regime burst arrival model is appropriate** given the high CV (1.86) and clear separation between intra-burst IATs and inter-burst gaps.

6. **VGR transport (N=48)** is the only activity approaching the parametric threshold, but no parametric fit passed the bootstrap KS test due to bimodal route-dependent variability. The empirical_quantiles table is the correct choice.

---

## 9. Recommendations for Future Data Collection

1. **Priority activities for more data:** /pm/punch_gill (N=1), /dm/cylindrical_drill (N=2), /dm/lower (N=2), /mm/transport_from_to (N=2), /pm/punch_recesses (N=2), /pm/punch_ribbing (N=2), /hbw/store (N=3), /mm/drill (N=4).

2. **Resource-specific data:** Consider collecting more data for sm_2 (sort) and mm_2 (mill) to resolve the large discrepancies between resource pairs.

3. **VGR route analysis:** The bimodal VGR transport distribution suggests route-dependent variability. Consider stratifying by route if more data becomes available.
