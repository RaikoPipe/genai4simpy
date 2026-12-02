# Distribution Fitting Report — Fischertechnik Lab C

**Date:** Finalized by distribution-fitting-agent
**Data source:** Event log (37 cases, 379 activity instances, 21 activities, ~91 min observation window)
**Exclusions:** 5 failure instances excluded from duration estimation; `/hbw/unload` 0.03s outlier excluded (data error)

---

## 1. Fitting Gate Criteria

A parametric distribution is used **only** when ALL of the following hold:
- **N ≥ 30** (minimum sample size for parametric recommendation)
- **Theoretical mean within 15%** of empirical mean
- **Theoretical std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail gate)
- **Parametric-bootstrap KS test** (Lilliefors-corrected, B=99) does **not reject at α = 0.05**

When any gate fails: **empirical quantile table** (inverse-CDF sampling) for N ≥ 10, or **triangular(min, median, max)** for N < 10.

---

## 2. Activity Service Times

### 2.1 Parametric Fits (N ≥ 30, passed all gates)

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform(loc=31.75, scale=13.41) | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ PASS |
| /hbw/unload | 35 | triang(c=0.21, loc=30.76, scale=22.92) | 39.34 | 39.99 | 5.21 | 4.94 | 0.20 | ✅ PASS |
| /ov/burn | 32 | uniform(loc=22.32, scale=20.81) | 31.52 | 32.72 | 6.21 | 6.01 | 0.48 | ✅ PASS |
| /vgr/pick_up_and_transport | 101 | lognorm(s=0.0097, loc=-1330.46, scale=1369.05) | 38.66 | 38.66 | 13.37 | 13.30 | 0.10 | ✅ PASS |

**Notes on parametric fits:**
- `/vgr/pick_up_and_transport`: The lognorm shape parameter s=0.0097 is near-zero, making the distribution nearly deterministic around the mean. This is the only family passing the bootstrap KS test (norm, weibull_min, and gamma all rejected at p=0.01). The unusual loc/scale values are a numerical artifact of the near-degenerate shape but produce correct samples. ⚠️ Monitor with more data.
- `/ov/burn`: Actual observed mean ~31.5s (not planned 222s). Uniform fit is appropriate for the bounded, relatively flat distribution.
- `/hbw/unload`: Triangular chosen by lowest AIC among valid fits. Weibull_min (AIC=211.76) and gamma (AIC=211.91) also passed but with higher AIC.

### 2.2 Empirical Quantile Tables (10 ≤ N < 30)

| Activity | N | Emp. mean | Emp. std | CV | Gate |
|---|---|---|---|---|---|
| /hbw/get_empty_bucket | 14 | 39.72 | 4.57 | 0.12 | ⚠️ Fallback (N<30) |
| /hbw/store | 13 | 38.61 | 3.57 | 0.09 | ⚠️ Fallback (N<30) |
| /hw/human_review | 17 | 42.53 | 52.98 | 1.25 | ⚠️ Fallback (N<30, high CV) |
| /mm/deburr | 19 | 18.11 | 11.95 | 0.66 | ⚠️ Fallback (N<30) |
| /mm/mill | 11 | 9.86 | 4.78 | 0.48 | ⚠️ Fallback (N<30) |
| /sm/sort | 13 | 13.25 | 3.42 | 0.26 | ⚠️ Fallback (N<30) |
| /sm/transport | 19 | 20.33 | 9.96 | 0.49 | ⚠️ Fallback (N<30) |
| /wt/pick_up_and_transport | 29 | 31.66 | 2.37 | 0.07 | ⚠️ Fallback (N<30) |

**Notes:**
- `/hw/human_review`: Very high CV (1.25) with range 0.8–186.4s. Reflects operator-dependent review times. Empirical quantile table preserves this heavy-tailed distribution.
- `/mm/deburr`: Outlier at 67.4s (median 15.4s). Retained as real process variability.
- `/sm/transport`: Outlier at 60.3s (median 17.4s). Retained as real process variability.
- `/wt/pick_up_and_transport`: N=29, one observation short of parametric threshold. Low CV (0.07) suggests a tight distribution.

### 2.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. mean | Triang mean | Mean rel. err | Emp. std | Gate |
|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 44.05 | 44.05 | 0.0% | 5.77 | ⚠️ Fallback (N<10) |
| /dm/drill | 4 | 27.91 | 28.50 | 2.1% | 10.94 | ⚠️ Fallback (N<10) |
| /dm/lower | 4 | 14.94 | 14.95 | 0.1% | 0.24 | ⚠️ Fallback (N<10) |
| /mm/drill | 8 | 14.91 | 18.62 | 24.9% | 9.17 | ⚠️ Fallback (N<10, mean mismatch) |
| /mm/transport_from_to | 3 | 14.18 | 14.18 | 0.0% | 1.87 | ⚠️ Fallback (N<10) |
| /ov/temper | 8 | 53.69 | 54.79 | 2.0% | 2.66 | ⚠️ Fallback (N<10) |
| /pm/punch_gill | 4 | 27.32 | 27.15 | 0.6% | 1.57 | ⚠️ Fallback (N<10) |
| /pm/punch_recesses | 2 | 24.70 | 24.70 | 0.0% | 0.12 | ⚠️ Fallback (N<10) |
| /pm/punch_ribbing | 2 | 24.43 | 24.43 | 0.0% | 0.31 | ⚠️ Fallback (N<10) |

**Notes:**
- `/mm/drill`: Triangular mean (18.62) deviates 24.9% from empirical mean (14.91) due to left-skewed data (median 15.94 > mean 14.91). With N=8, triang is the best available bounded fallback. ⚠️ High uncertainty.
- All other triangular fallbacks have mean errors < 3%.

---

## 3. Arrival Process

**Model:** `two_regime_bursts` (confirmed by bimodal IAT distribution, CV=2.04, gap-to-burst ratio 212×)

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 12 | categorical({1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08}) | 3.08 | 3.08 | — | — | — | ⚠️ Fallback (discrete, N<30) |
| intra_burst_iat | 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | ⚠️ Fallback (N<30) |
| inter_burst_gap | 11 | empirical_quantiles | 418.83 | 418.83 | 334.4 | 334.4 | — | ⚠️ Fallback (N<30) |

**Notes:**
- All arrival parameters use empirical fallbacks due to small sample sizes (N=11–25).
- The categorical burst size distribution is the exact empirical distribution (12 bursts observed).
- Intra-burst IAT range: 0.51–16.25s (median 1.08s).
- Inter-burst gap range: 33.3–989.3s (median 416.8s).

---

## 4. Failure Probabilities

| Activity | Failures | Total attempts | Failure probability | on_failure |
|---|---|---|---|---|
| /hbw/unload | 2 | 37 | 0.0541 (5.4%) | retry |
| /vgr/pick_up_and_transport | 3 | 104 | 0.0288 (2.9%) | retry |

---

## 5. Spec Verification Summary

**Activities section:** ✅ All 21 activity distributions verified against fresh `fit_activity_durations` results. Every family, parameter, mean, n, and source field matches. No corrections needed.

**Arrivals section:** ✅ All three arrival parameters (burst_size, intra_burst_iat, inter_burst_gap) verified against `extract_inter_arrival_times` results. No corrections needed.

**No spec changes were required.** The existing spec is consistent with the data and fitting gate criteria.

---

## 6. Caveats and Recommendations

1. **9 activities with N < 10** use triangular fallbacks with high uncertainty. These should be revisited with more data.
2. **`/vgr/pick_up_and_transport` lognorm** has a near-degenerate shape parameter (s=0.0097). While it passes all gates, the parameterization is numerically unusual. Consider re-fitting with more data.
3. **`/mm/drill` triangular mean** deviates 24.9% from empirical mean due to skew. The triangular(min, median, max) approximation is imperfect for this left-skewed distribution.
4. **Arrival process** has only 11–25 observations per component. The empirical quantile tables are the best available but carry significant sampling uncertainty.
5. **Outliers retained:** `/hw/human_review` (186.4s), `/mm/deburr` (67.4s), `/sm/transport` (60.3s) are retained as real process variability per policy.
