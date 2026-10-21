# Distribution Fitting Report — Fischertechnik Lab C

**Date:** 2025-01-15  
**Source tool:** `fit_activity_durations` (group_by: activity, activity_resource)  
**Gate criteria:** N ≥ 30, theoretical mean within 15% and std within 25% of empirical, p99 ≤ 2× observed max, parametric-bootstrap KS p > 0.05 (B=99). Otherwise empirical quantile table (or triangular for N < 10).

---

## 1. Service Time Distributions

### 1.1 Activities — Final Selections

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /dm/cylindrical_drill | dm_2 | ⚠️2 | triang(min=39.08, c=0.5, scale=7.75) | 42.95 | 42.95 | 5.48 | — | — | ⚠️ N<10: triang fallback |
| /dm/drill | dm_2 | ⚠️4 | triang(min=15.81, c=0.37, scale=26.14) | 27.13 | 27.71 | 10.93 | — | — | ⚠️ N<10: triang fallback |
| /dm/lower | dm_2 | ⚠️4 | triang(min=13.83, c=0.97, scale=0.016) | 13.84 | 13.84 | 0.008 | — | — | ⚠️ N<10: triang fallback |
| /hbw/get_empty_bucket | hbw_1 | ⚠️14 | empirical_quantiles | 38.38 | 38.38 | 4.23 | 4.23 | — | ⚠️ N<30: empirical fallback |
| /hbw/store | hbw_1 | ⚠️13 | empirical_quantiles | 37.20 | 37.20 | 3.44 | 3.44 | — | ⚠️ N<30: empirical fallback |
| /hbw/store_empty_bucket | hbw_2 | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| /hbw/unload | hbw_2 | 35 | triang(loc=31.59, c=1e-06, scale=21.13) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| /hw/human_review | hw_1 | ⚠️15 | empirical_quantiles | 46.81 | 46.81 | 54.25 | 54.25 | — | ⚠️ N<30: empirical fallback |
| /mm/deburr | mm_1 | ⚠️14 | empirical_quantiles | 18.08 | 18.08 | 13.97 | 13.97 | — | ⚠️ N<30: empirical fallback |
| /mm/deburr | mm_2 | ⚠️5 | triang(min=14.09, c=0.82, scale=0.17) | 14.19 | 14.20 | 0.09 | — | — | ⚠️ N<10: triang fallback |
| /mm/drill | mm_2 | ⚠️8 | triang(min=5.08, c=0.36, scale=27.13) | 13.71 | 17.34 | 9.06 | — | — | ⚠️ N<10: triang fallback |
| /mm/mill | mm_1 | ⚠️7 | triang(min=5.08, c=0.16, scale=1.23) | 5.52 | 5.56 | 0.48 | — | — | ⚠️ N<10: triang fallback |
| /mm/mill | mm_2 | ⚠️4 | triang(min=14.02, c=0.82, scale=0.44) | 14.30 | 14.28 | 0.21 | — | — | ⚠️ N<10: triang fallback |
| /mm/transport_from_to | mm_1,mm_2 | ⚠️3 | triang(min=12.20, c=0.75, scale=0.25) | 12.35 | 12.35 | 0.13 | — | — | ⚠️ N<10: triang fallback |
| /ov/burn | ov_1 | ⚠️14 | empirical_quantiles | 27.29 | 27.29 | 5.54 | 5.54 | — | ⚠️ N<30: empirical fallback |
| /ov/burn | ov_2 | ⚠️18 | empirical_quantiles | 32.92 | 32.92 | 5.36 | 5.36 | — | ⚠️ N<30: empirical fallback |
| /ov/temper | ov_1 | ⚠️8 | triang(min=51.44, c=0.07, scale=1.56) | 51.72 | 51.99 | 0.52 | — | — | ⚠️ N<10: triang fallback |
| /pm/punch_gill | pm_1 | ⚠️4 | triang(min=23.86, c=0.91, scale=3.83) | 26.56 | 26.30 | 1.81 | — | — | ⚠️ N<10: triang fallback |
| /pm/punch_recesses | pm_1 | ⚠️2 | triang(min=23.67, c=0.5, scale=0.16) | 23.75 | 23.75 | 0.11 | — | — | ⚠️ N<10: triang fallback |
| /pm/punch_ribbing | pm_1 | ⚠️2 | triang(min=23.34, c=0.5, scale=0.45) | 23.57 | 23.57 | 0.32 | — | — | ⚠️ N<10: triang fallback |
| /sm/sort | sm_1,sm_2 | ⚠️13 | empirical_quantiles | 11.78 | 11.78 | 3.35 | 3.35 | — | ⚠️ N<30: empirical fallback |
| /sm/transport | sm_1 | ⚠️9 | triang(min=18.92, c=0.003, scale=39.41) | 23.62 | 32.09 | 13.02 | — | — | ⚠️ N<10: triang fallback |
| /sm/transport | sm_2 | ⚠️10 | empirical_quantiles | 14.69 | 14.69 | 0.27 | 0.27 | — | ⚠️ N<30: empirical fallback |
| /vgr/pick_up_and_transport | vgr_1 | 65 | empirical_quantiles | 34.23 | 34.23 | 14.23 | 14.23 | — | ⚠️ No parametric passed gate |
| /vgr/pick_up_and_transport | vgr_2 | 36 | empirical_quantiles | 39.96 | 39.96 | 4.18 | 4.18 | — | ⚠️ No parametric passed gate |
| /wt/pick_up_and_transport | wt_1 | ⚠️14 | empirical_quantiles | 26.00 | 26.00 | 0.08 | 0.08 | — | ⚠️ N<30: empirical fallback |
| /wt/pick_up_and_transport | wt_2 | ⚠️15 | empirical_quantiles | 29.32 | 29.32 | 0.13 | 0.13 | — | ⚠️ N<30: empirical fallback |

### 1.2 Gate Summary

| Gate outcome | Count | Activities |
|---|---|---|
| ✅ Parametric passed (N≥30, moments OK, KS p>0.05) | 2 | /hbw/store_empty_bucket (uniform), /hbw/unload (triang) |
| ⚠️ N<30 → empirical_quantiles fallback | 11 | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr(mm_1), /ov/burn(ov_1), /ov/burn(ov_2), /sm/sort, /sm/transport(sm_2), /wt/pick_up_and_transport(wt_1), /wt/pick_up_and_transport(wt_2) |
| ⚠️ N<10 → triangular fallback | 11 | /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/deburr(mm_2), /mm/drill, /mm/mill(mm_1), /mm/mill(mm_2), /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing, /sm/transport(sm_1) |
| ⚠️ N≥30 but no parametric passed gate | 2 | /vgr/pick_up_and_transport(vgr_1, vgr_2) |

### 1.3 Resource-Specific Splits

The following activities were split by resource because the activity_resource grouping revealed **clearly different distributions** per resource:

| Activity | Resource | N | Emp. mean | Emp. std | Reason for split |
|----------|----------|---|-----------|----------|------------------|
| /mm/deburr | mm_1 | 14 | 18.08 | 13.97 | High variability; outlier at 66.56s |
| /mm/deburr | mm_2 | 5 | 14.19 | 0.09 | Near-constant; very different from mm_1 |
| /mm/mill | mm_1 | 7 | 5.52 | 0.48 | Fast, near-constant |
| /mm/mill | mm_2 | 4 | 14.30 | 0.21 | ~3× slower than mm_1 |
| /sm/transport | sm_1 | 9 | 23.62 | 13.02 | High variability; outlier at 58.33s |
| /sm/transport | sm_2 | 10 | 14.69 | 0.27 | Near-constant; very different from sm_1 |

**/ov/burn** was also split (ov_1: mean 27.29s, ov_2: mean 32.92s) — already in spec.  
**/vgr/pick_up_and_transport** and **/wt/pick_up_and_transport** were already split in the original spec and confirmed by activity_resource fitting.

### 1.4 Failure Probabilities

| Activity | Resource | Failure rate | Notes |
|----------|----------|-------------|-------|
| /hbw/unload | hbw_2 | 5.41% (2/37) | Precondition failures (HTTP 418/401) |
| /vgr/pick_up_and_transport | vgr_1 | 4.41% (3/68) | Precondition failures |

---

## 2. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| burst_size | ⚠️12 | categorical(values=[1,2,3,5,9], probs=[0.333,0.25,0.083,0.25,0.083]) | 3.08 | 3.08 | — | — | — | ⚠️ Discrete; empirical CDF |
| intra_burst_iat | ⚠️25 | empirical_quantiles | 1.97 | 1.97 | — | — | — | ⚠️ N<30: empirical fallback |
| inter_burst_gap | ⚠️11 | empirical_quantiles | 418.83 | 418.83 | — | — | — | ⚠️ N<30: empirical fallback |

**Arrival model:** `two_regime_bursts` — 12 bursts observed over ~91 min with 37 case releases.

All three arrival parameters use empirical distributions due to small sample sizes (N < 30). The burst size is discrete and modeled as a categorical distribution over observed values.

---

## 3. Notes & Warnings

1. **Small samples dominate:** 22 of 27 service time groups have N < 30. Only 2 activities (/hbw/store_empty_bucket, /hbw/unload) have sufficient data for validated parametric fits.

2. **/vgr/pick_up_and_transport:** Despite N=65 (vgr_1) and N=36 (vgr_2), no parametric fit passed the full gate (moments + tail + KS). The bimodal nature of vgr_1 (fast local moves vs long cross-floor transports) prevents a single parametric family from fitting. Empirical quantile tables preserve the observed shape.

3. **/mm/mill split:** mm_1 (mean 5.5s) vs mm_2 (mean 14.3s) — a 3× difference. The pooled fit (mean 8.7s) would have been misleading.

4. **/sm/transport split:** sm_1 (mean 23.6s, high CV) vs sm_2 (mean 14.7s, near-constant). The pooled fit masked this difference.

5. **Triangular fallbacks:** For N < 10, triangular(min, median, max) is used. These are bounded empirical approximations — the theoretical mean may differ slightly from the empirical mean when the median is not centered.

6. **Variability preserved:** No distribution is replaced by its mean. All fallbacks (empirical quantiles, triangular) preserve the observed spread and range.

---

## 4. Verification Checklist

- [x] All distributions have `source` = "fit_activity_durations" or "extract_inter_arrival_times"
- [x] All distributions have `n` set to the sample size
- [x] Parametric fits only used when N ≥ 30 AND moments within tolerance AND KS p > 0.05
- [x] No distribution replaced by its mean
- [x] Resource-specific splits applied where activity_resource fitting revealed different behavior
- [x] Failure probabilities recorded for activities with observed failures
- [x] Empirical quantile tables include full quantile_probs array for inverse-CDF sampling
