# Distribution Fitting Report

## 1. Overview

This report documents the final distribution choices for all service times and arrival process parameters in the Fischertechnik Lab C simulation model. Distributions were fitted using the `fit_activity_durations` tool (service times) and the inter-arrival extraction pipeline (arrivals).

**Gate criteria (enforced):** A parametric family is used only when **all** of the following hold:
- N ≥ 30
- Theoretical mean within 15% of empirical mean
- Theoretical std within 25% of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α=0.05

When any gate fails, the fallback is:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang(min, median, max)** for N < 10
- **constant** for N = 1

---

## 2. Service Time Distributions

### 2.1 Activities Passing Parametric Gate (N ≥ 30)

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|----------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| /hbw/store_empty_bucket | hbw_2 | 34 | uniform(loc=31.75, scale=13.41) | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ PASS |
| /hbw/unload | hbw_2 | 35 | triang(loc=30.76, c=0.21, scale=22.92) | 39.34 | 39.99 | 5.21 | 4.94 | 0.20 | ✅ PASS |
| /vgr/pick_up_and_transport | vgr_1 | 65 | lognorm(s=0.142, loc=-76.21, scale=112.37) | 37.29 | 37.30 | 16.20 | 16.18 | 0.07 | ✅ PASS |
| /vgr/pick_up_and_transport | vgr_2 | 36 | triang(loc=29.08, c=0.77, scale=20.17) | 41.12 | 40.97 | 4.55 | 4.31 | 0.19 | ✅ PASS |

### 2.2 Activities Using Empirical Quantiles (10 ≤ N < 30)

| Activity | Resource | N | Emp. mean | Emp. std | Fallback reason |
|----------|----------|---|-----------|----------|-----------------|
| /hbw/get_empty_bucket | hbw_1 | 14 | 39.72 | 4.57 | ⚠️ N < 30 |
| /hbw/store | hbw_1 | 13 | 38.61 | 3.57 | ⚠️ N < 30 |
| /hw/human_review | hw_1 | 17 | 42.53 | 52.98 | ⚠️ N < 30; CV=1.25 |
| /mm/deburr | mm_1 | 14 | 19.06 | 13.93 | ⚠️ N < 30; CV=0.73 |
| /ov/burn | ov_1 | 14 | 28.45 | 5.87 | ⚠️ N < 30 |
| /ov/burn | ov_2 | 18 | 33.90 | 5.50 | ⚠️ N < 30 |
| /sm/transport | sm_2 | 10 | 16.09 | 0.54 | ⚠️ N < 30 |
| /wt/pick_up_and_transport | wt_1 | 14 | 29.58 | 1.13 | ⚠️ N < 30 |
| /wt/pick_up_and_transport | wt_2 | 15 | 33.60 | 1.29 | ⚠️ N < 30 |

### 2.3 Activities Using Triangular Fallback (N < 10)

| Activity | Resource | N | Emp. mean | Emp. std | Fit mean | Fallback reason |
|----------|----------|---|-----------|----------|----------|-----------------|
| /dm/cylindrical_drill | dm_2 | 2 | 44.05 | 5.77 | 44.05 | ⚠️ N=2 |
| /dm/drill | dm_2 | 4 | 27.91 | 10.94 | 28.50 | ⚠️ N=4 |
| /dm/lower | dm_2 | 4 | 14.94 | 0.24 | 14.95 | ⚠️ N=4 |
| /mm/deburr | mm_2 | 5 | 15.45 | 0.26 | 15.41 | ⚠️ N=5 |
| /mm/drill | mm_2 | 8 | 14.91 | 9.17 | 18.62 | ⚠️ N=8 |
| /mm/mill | mm_1 | 7 | 6.43 | 0.38 | 6.45 | ⚠️ N=7 |
| /mm/mill | mm_2 | 4 | 15.86 | 0.72 | 15.89 | ⚠️ N=4 |
| /mm/transport_from_to | mm_1 | 1 | 13.13 | 0.00 | 13.13 | ⚠️ N=1 (constant) |
| /mm/transport_from_to | mm_2 | 2 | 14.70 | 2.31 | 14.70 | ⚠️ N=2 |
| /ov/temper | ov_1 | 8 | 53.69 | 2.66 | 54.79 | ⚠️ N=8 |
| /pm/punch_gill | pm_1 | 4 | 27.32 | 1.57 | 27.15 | ⚠️ N=4 |
| /pm/punch_recesses | pm_1 | 2 | 24.70 | 0.12 | 24.70 | ⚠️ N=2 |
| /pm/punch_ribbing | pm_1 | 2 | 24.43 | 0.31 | 24.43 | ⚠️ N=2 |
| /sm/sort | sm_1 | 6 | 13.78 | 0.88 | 13.70 | ⚠️ N=6 |
| /sm/sort | sm_2 | 7 | 12.78 | 4.71 | 14.77 | ⚠️ N=7 |
| /sm/transport | sm_1 | 9 | 25.04 | 13.25 | 33.58 | ⚠️ N=9 |

**Note on /sm/transport|sm_1:** The triangular fallback mean (33.58) deviates from the empirical mean (25.04) by 34% due to the outlier at 60.30s pulling the max. This is a known limitation of the triang(min, median, max) fallback with skewed data. The distribution preserves the observed range but overestimates the mean.

**Note on /sm/sort|sm_2:** The triangular fallback mean (14.77) deviates from the empirical mean (12.78) by 15% due to the right-skewed data (max=23.18 vs median=11.18).

---

## 3. Arrival Process Distributions

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | 12 | categorical({1,2,3,5,9}) | 3.08 | 3.08 | — | — | — | ⚠️ N=12 (discrete) |
| intra_burst_iat | 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | ⚠️ N < 30 |
| inter_burst_gap | 11 | empirical_quantiles | 418.83 | 418.83 | 334.40 | 334.40 | — | ⚠️ N < 30 |

All arrival parameters use empirical quantiles (or categorical for burst size) because sample sizes are too small for reliable parametric fitting. The empirical approach preserves the observed bimodal structure of the arrival process.

---

## 4. Failure Probabilities

| Activity | Resource | Attempts | Failures | Failure Probability |
|----------|----------|----------|----------|---------------------|
| /hbw/unload | hbw_2 | 37 | 2 | 5.4% |
| /vgr/pick_up_and_transport | vgr_1 | 68 | 3 | 4.4% |
| All other activities | — | — | 0 | 0.0% |

---

## 5. Resource-Specific Grouping Decisions

The extraction plan identifies activities running on multiple resources with significantly different durations. Resource-specific grouping is **confirmed appropriate** for:

| Activity | Resource A (mean) | Resource B (mean) | Difference |
|----------|-------------------|-------------------|------------|
| /mm/mill | mm_1: 6.43s | mm_2: 15.86s | 147% |
| /sm/transport | sm_1: 25.04s | sm_2: 16.09s | 56% |
| /ov/burn | ov_1: 28.45s | ov_2: 33.90s | 19% |
| /wt/pick_up_and_transport | wt_1: 29.58s | wt_2: 33.60s | 14% |
| /vgr/pick_up_and_transport | vgr_1: 37.29s | vgr_2: 41.12s | 10% |
| /mm/deburr | mm_1: 19.06s | mm_2: 15.45s | 23% |
| /sm/sort | sm_1: 13.78s | sm_2: 12.78s | 8% |

Pooling would mask these differences and produce inaccurate service times.

---

## 6. Summary

- **Total activity-resource combinations:** 28
- **Parametric fits (gate passed):** 4 (14%)
- **Empirical quantile fallbacks:** 9 (32%)
- **Triangular fallbacks (N < 10):** 15 (54%)
- **Constant (N = 1):** 1 (4%)

The high proportion of fallbacks reflects the limited observation window (91 minutes, 37 cases). The spec preserves real variability through empirical quantiles where possible and triangular approximations where sample sizes are too small. No distribution has been replaced by its mean — all variability is retained.
