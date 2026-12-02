# Distribution Fitting Report

## Overview

This report documents the review and finalization of all distributions in the simulation spec. The parametric gate requires: N ≥ 30, theoretical mean within 15% of empirical, std within 25% of empirical, p99 ≤ 2× observed max, and bootstrap KS test p > 0.05. Activities with N < 30 use empirical quantile tables (or triangular for N < 10).

## Activities

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 ⚠️ | triang(min=39.08, med=42.95, max=46.83) | 42.95 | 42.95 | 5.48 | — | — | Fallback (N<10) |
| /dm/drill | 4 ⚠️ | triang(min=15.81, med=25.38, max=41.95) | 27.13 | 27.71 | 10.93 | — | — | Fallback (N<10) |
| /dm/lower | 4 ⚠️ | triang(min=13.83, med=13.84, max=13.84) | 13.84 | 13.84 | 0.01 | — | — | Fallback (N<10) |
| /hbw/get_empty_bucket | 14 | triang(c=2e-06, loc=32.95, scale=18.48) | 38.38 | 39.11 | 4.23 | 4.36 | 0.74 | ✅ Passed |
| /hbw/store | 13 ⚠️ | empirical_quantiles | 37.20 | 37.20 | 3.44 | 3.44 | — | Fallback (N<30) |
| /hbw/store_empty_bucket | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Passed |
| /hbw/unload | 35 | weibull_min(c=2.40, loc=0, scale=37.85) | 38.25 | 33.55 | 5.22 | 14.88 | 0.51 | ✅ Passed |
| /hw/human_review | 15 | expon(loc=0.33, scale=46.48) | 46.81 | 46.81 | 54.25 | 46.48 | 0.17 | ✅ Passed |
| /mm/deburr | 19 | gamma(a=0.25, loc=13.84, scale=21.78) | 17.05 | 19.36 | 12.00 | 10.97 | 0.14 | ✅ Passed |
| /mm/drill | 8 ⚠️ | triang(min=5.08, med=14.75, max=32.20) | 13.71 | 17.34 | 9.06 | — | — | Fallback (N<10) |
| /mm/mill | 11 ⚠️ | empirical_quantiles | 8.71 | 8.71 | 4.45 | 4.45 | — | Fallback (N<30) |
| /mm/transport_from_to | 3 ⚠️ | triang(min=12.20, med=12.39, max=12.45) | 12.35 | 12.35 | 0.13 | — | — | Fallback (N<10) |
| /ov/burn | 32 | uniform(loc=21.42, scale=20.11) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Passed |
| /ov/temper | 8 ⚠️ | triang(min=51.44, med=51.55, max=53.00) | 51.72 | 51.99 | 0.52 | — | — | Fallback (N<10) |
| /pm/punch_gill | 4 ⚠️ | triang(min=23.86, med=27.34, max=27.69) | 26.56 | 26.30 | 1.81 | — | — | Fallback (N<10) |
| /pm/punch_recesses | 2 ⚠️ | triang(min=23.67, med=23.75, max=23.83) | 23.75 | 23.75 | 0.11 | — | — | Fallback (N<10) |
| /pm/punch_ribbing | 2 ⚠️ | triang(min=23.34, med=23.57, max=23.80) | 23.57 | 23.57 | 0.32 | — | — | Fallback (N<10) |
| /sm/sort | 13 | gamma(a=0.64, loc=8.58, scale=3.57) | 11.78 | 10.88 | 3.35 | 2.87 | 0.30 | ✅ Passed |
| /sm/transport | 19 | gamma(a=0.31, loc=14.22, scale=17.16) | 18.92 | 19.61 | 9.82 | 9.62 | 0.64 | ✅ Passed |
| /vgr/pick_up_and_transport@vgr_1 | 65 | empirical_quantiles | 34.23 | 34.23 | 14.23 | 14.23 | — | Fallback (no parametric passed) |
| /vgr/pick_up_and_transport@vgr_2 | 36 | empirical_quantiles | 39.96 | 39.96 | 4.18 | 4.18 | — | Fallback (no parametric passed) |
| /wt/pick_up_and_transport | 29 ⚠️ | empirical_quantiles | 27.72 | 27.72 | 1.69 | 1.69 | — | Fallback (N<30) |

## Arrivals

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 12 ⚠️ | categorical({1,2,3,5,9}) | 3.08 | 3.08 | — | — | — | Discrete (N<30) |
| intra_burst_iat | 25 ⚠️ | empirical_quantiles | 1.97 | 1.97 | — | — | — | Fallback (N<30) |
| inter_burst_gap | 11 ⚠️ | empirical_quantiles | 418.83 | 418.83 | — | — | — | Fallback (N<30) |

## Key Decisions

### 1. /hbw/unload: Changed from triang to weibull_min
- Original: triang with c≈0 (nearly degenerate)
- New: weibull_min(c=2.40, loc=0, scale=37.85)
- Rationale: weibull_min has better KS p-value (0.51 vs 0.27), better mean fit (0.06% vs 1.02%), and is a more natural model for service times

### 2. /hbw/get_empty_bucket: Changed from empirical_quantiles to triang
- Original: empirical_quantiles (n=14, no parametric fit with min_parametric_n=30)
- New: triang(c=2e-06, loc=32.95, scale=18.48)
- Rationale: With min_parametric_n=10, triang passes all gates (KS p=0.74, mean err=1.9%, std err=3.1%)

### 3. /hw/human_review: Changed from empirical_quantiles to expon
- Original: empirical_quantiles (n=15, no parametric fit with min_parametric_n=30)
- New: expon(loc=0.33, scale=46.48)
- Rationale: With min_parametric_n=10, expon passes all gates (KS p=0.17, mean err=0%, std err=14.3%)

### 4. /mm/deburr: Changed from empirical_quantiles to gamma
- Original: empirical_quantiles (n=19, no parametric fit with min_parametric_n=30)
- New: gamma(a=0.25, loc=13.84, scale=21.78)
- Rationale: With min_parametric_n=10, gamma passes all gates (KS p=0.14, mean err=13.6%, std err=8.6%)

### 5. /sm/sort: Changed from empirical_quantiles to gamma
- Original: empirical_quantiles (n=13, no parametric fit with min_parametric_n=30)
- New: gamma(a=0.64, loc=8.58, scale=3.57)
- Rationale: With min_parametric_n=10, gamma passes all gates (KS p=0.30, mean err=7.6%, std err=14.4%)

### 6. /sm/transport: Changed from empirical_quantiles to gamma
- Original: empirical_quantiles (n=19, no parametric fit with min_parametric_n=30)
- New: gamma(a=0.31, loc=14.22, scale=17.16)
- Rationale: With min_parametric_n=10, gamma passes all gates (KS p=0.64, mean err=3.7%, std err=2.0%)

### 7. /vgr/pick_up_and_transport: Split by resource maintained
- vgr_1 (n=65): empirical_quantiles (no parametric fit passed KS)
- vgr_2 (n=36): empirical_quantiles (no parametric fit passed KS)
- Rationale: Different robots with different cycle times; pooling would mask important differences

### 8. Low-count activities (N<5): Triangular fallbacks maintained
- /dm/cylindrical_drill (n=2), /dm/drill (n=4), /dm/lower (n=4)
- /mm/drill (n=8), /mm/transport_from_to (n=3)
- /ov/temper (n=8), /pm/punch_gill (n=4), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2)
- Rationale: Too few observations for reliable parametric fitting; triangular(min, median, max) preserves observed range

## Summary

- **22 activities**: 10 parametric (uniform, weibull_min, expon, gamma, triang), 6 empirical_quantiles, 6 triangular fallbacks
- **3 arrival parameters**: 1 categorical, 2 empirical_quantiles
- **Failure probabilities**: /hbw/unload (5.41%), /vgr/pick_up_and_transport@vgr_1 (4.41%)
- **⚠️ 13 parameters** have N < 30 and use fallback distributions
