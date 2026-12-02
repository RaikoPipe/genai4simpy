# Distribution Fitting Report — Fischertechnik Lab A

**Project:** Fischertechnik Lab A
**Phase:** 4c — Distribution Fitting Review
**Unit:** All durations in **seconds**

## 1. Fitting Gate (Enforced)

A parametric family is used **only if ALL** of the following hold:

| Gate Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 of fit | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 (not rejected) |

Otherwise the recommendation is a **bounded empirical fallback**:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triangular(min, median, max)** for N < 10
- **constant** for N = 1

**No distribution is replaced by its mean — variability is preserved.**

## 2. Activity Distributions

### 2.1 Processing Activities

| Activity | Resources | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | ⚠️ triang | 25.39 | 25.39 | 2.37 | — | — | N<10: triang fallback |
| /dm/lower | dm_2 | 2 | ⚠️ triang | 15.24 | 15.24 | 0.11 | — | — | N<10: triang fallback |
| /hbw/get_empty_bucket | hbw_1 | 11 | ⚠️ empirical_quantiles | 38.84 | 38.84 | 5.40 | 5.40 | — | N<30: empirical fallback |
| /hbw/store | hbw_1 | 3 | ⚠️ triang | 38.69 | 38.69 | 3.47 | — | — | N<10: triang fallback |
| /hbw/store_empty_bucket | hbw_2 | 13 | ⚠️ empirical_quantiles | 40.73 | 40.73 | 3.72 | 3.72 | — | N<30: empirical fallback |
| /hbw/unload | hbw_2 | 16 | ⚠️ empirical_quantiles | 41.18 | 41.18 | 6.02 | 6.02 | — | N<30: empirical fallback |
| /hw/human_review | hw_1 | 14 | ⚠️ empirical_quantiles | 15.46 | 15.46 | 19.43 | 19.43 | — | N<30; CV=1.26: empirical fallback |
| /mm/deburr | mm_1, mm_2 | 9 | ⚠️ triang | 16.25 | 17.14 | 1.84 | — | — | N<10: triang fallback |
| /mm/drill | mm_1, mm_2 | 4 | ⚠️ triang | 15.78 | 15.22 | 6.78 | — | — | N<10: triang fallback |
| /mm/mill | mm_1, mm_2 | 6 | ⚠️ triang | 9.25 | 9.69 | 4.01 | — | — | N<10: triang fallback |
| /mm/transport_from_to | mm_2 | 2 | ⚠️ triang | 13.69 | 13.69 | 0.30 | — | — | N<10: triang fallback |
| /ov/burn | ov_1, ov_2 | 13 | ⚠️ empirical_quantiles | 31.35 | 31.35 | 7.09 | 7.09 | — | N<30: empirical fallback |
| /ov/temper | ov_1 | 5 | ⚠️ triang | 53.47 | 53.55 | 1.13 | — | — | N<10: triang fallback |
| /pm/punch_gill | pm_1 | 1 | ⚠️ constant | 28.27 | 28.27 | 0.00 | 0.00 | — | N=1: constant |
| /pm/punch_recesses | pm_1 | 2 | ⚠️ triang | 33.65 | 33.65 | 13.30 | — | — | N<10: triang fallback |
| /pm/punch_ribbing | pm_1 | 2 | ⚠️ triang | 36.82 | 36.82 | 5.79 | — | — | N<10: triang fallback |
| /sm/sort | sm_1, sm_2 | 6 | ⚠️ triang | 52.00 | 90.52 | 95.55 | — | — | N<10; extreme CV=1.84: triang fallback |
| /sm/transport | sm_1, sm_2 | 9 | ⚠️ triang | 20.40 | 20.64 | 3.18 | — | — | N<10: triang fallback |

### 2.2 Transport Activities (Per-Resource — Not Pooled)

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 32 | **norm(μ=44.97, σ=15.06)** | 44.97 | 44.97 | 15.30 | 15.06 | **0.22** | ✅ **PASSED** |
| /vgr/pick_up_and_transport | vgr_2 | 18 | ⚠️ empirical_quantiles | 41.87 | 41.87 | 3.97 | 3.97 | — | N<30: empirical fallback |
| /wt/pick_up_and_transport | wt_1 | 8 | ⚠️ triang | 30.18 | 30.53 | 2.63 | — | — | N<10: triang fallback |
| /wt/pick_up_and_transport | wt_2 | 6 | ⚠️ triang | 32.30 | 31.88 | 1.69 | — | — | N<10: triang fallback |

### 2.3 Gate Pass Summary

**Only 1 of 22 activity distributions passed the full parametric gate:**

| Activity | Resource | N | Family | KS p-value | Mean err | Std err | Tail ratio |
|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 32 | norm | 0.22 | 0.0 % | 1.6 % | 0.87 |

All other activities have N < 30 and use empirical fallbacks (quantile tables or triangular).

## 3. Arrival Distributions

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| burst_size | 5 | ⚠️ categorical {1:0.4, 2:0.4, 8:0.2} | 2.8 | 2.8 | — | — | — | N=5: discrete empirical |
| intra_burst_iat | 9 | ⚠️ triang(a=0.51, c=0.72, b=2.36) | 1.11 | 1.11 | 0.61 | — | — | N<10: triang fallback |
| inter_burst_gap | 4 | ⚠️ triang(a=139.1, c=479.9, b=800.0) | 472.61 | 472.61 | 299.00 | — | — | N<10: triang fallback |

**Model:** `two_regime_bursts` — justified by CV=1.86 of raw IATs and clear log-space separation between intra-burst (mean 1.1 s) and inter-burst (mean 473 s) regimes.

## 4. Failure Probabilities

| Activity | Resource(s) | Total Attempts | Failures | Failure Probability |
|---|---|---|---|---|
| /hbw/store_empty_bucket | hbw_2 | 15 | 2 | 0.1333 |
| /hbw/unload | hbw_2 | 17 | 1 | 0.0588 |
| /vgr/pick_up_and_transport | vgr_1 | 37 | 5 | 0.1351 |
| All other activities | — | — | 0 | 0.0000 |

**Total failures observed:** 8 events (error codes 418 and 401). All treated as unified retry mechanism. Failed attempts excluded from duration estimation.

## 5. Corrections Applied

The following entries were corrected during this review (fresh fit vs. previous spec):

| Activity | Correction | Reason |
|---|---|---|
| /hbw/unload | n: 13→16; updated quantiles; added failure_probability=0.0588 | Fresh fit found 16 samples (not 13); 1 failure detected |
| /hbw/store_empty_bucket | n: 11→13; updated quantiles; failure: 0.1538→0.1333 | Fresh fit found 13 samples (not 11); 2/15 failures |
| /ov/burn | n: 12→13; updated quantiles | Fresh fit found 13 samples (not 12) |
| /vgr/pick_up_and_transport (vgr_2) | n: 16→18; updated quantiles | Fresh fit found 18 samples (not 16) |

## 6. Resource-Specific Decisions

### /sm/sort — Pooled Despite Resource Differences

| Resource | N | Mean | Std | CV |
|---|---|---|---|---|
| sm_1 | 4 | 13.84 | 2.55 | 0.18 |
| sm_2 | 2 | 128.32 | 167.79 | 1.31 |
| **Pooled** | **6** | **52.00** | **95.55** | **1.84** |

The extraction plan specifies pooling sm_1 and sm_2 as identical hardware. The extreme sm_2 values (9.68 s and 246.97 s) dominate the pooled distribution. The triangular fallback (min=9.68, median=14.91, max=246.97) captures the full range but has very high variance. **Flag for modeling stage:** consider whether sm_2 values reflect equipment issues or operator-dependent variability.

### /mm/drill — Pooled Despite Sparse Data

| Resource | N | Mean | Std |
|---|---|---|---|
| mm_1 | 1 | 22.06 | 0.00 |
| mm_2 | 3 | 13.69 | 6.54 |
| **Pooled** | **4** | **15.78** | **6.78** |

Extraction plan specifies pooling. Triangular fallback used (N=4 < 10).

### /vgr/pick_up_and_transport — Not Pooled (Different Roles)

Per extraction plan: vgr_2 handles first transport from hbw_2 only (single route, low variability); vgr_1 handles all subsequent transports (diverse routes, high variability). Different statistical profiles justify separate distributions.

### /wt/pick_up_and_transport — Not Pooled (Different Lines)

Per extraction plan: wt_1 and wt_2 serve different lines with different distances. Separate distributions maintained.

## 7. Data Quality Notes

1. **Extreme sparsity:** 14 of 22 activity distributions have N ≤ 9. Triangular fallbacks are conservative but may not capture true distribution shapes.
2. **No data-defect removals:** All flagged outliers retained as real process variability.
3. **Right-censored cases excluded:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 excluded from all estimation.
4. **sm/sort anomaly:** The 246.97 s observation on sm_2 is ~25× the sm_1 mean. Retained but warrants investigation.
5. **hw/human_review:** CV=1.26 indicates extreme variability (1.29 s to 63.08 s). Empirical quantiles preserve this spread.

## 8. Summary

| Category | Total | Parametric (gate passed) | Empirical quantiles | Triangular | Constant |
|---|---|---|---|---|---|
| Activities | 22 | 1 | 6 | 14 | 1 |
| Arrivals | 3 | 0 | 0 | 2 | 1 |

**Conclusion:** The extreme data sparsity (only 18 cases, 4 excluded) means that only one activity distribution (vgr_1 transport, N=32) passes the full parametric gate. All other distributions are empirical fallbacks that preserve observed variability without assuming a parametric shape. This is the correct conservative approach for sparse data.
