# Distribution Fitting Report — Fischertechnik Lab C

## 1. Overview

| Parameter | Value |
|---|---|
| Dataset | `eventlog_cleaned.parquet` (379 activity instances, 37 cases) |
| Duration computation | `operation_end_time` − `time:timestamp` from **start rows only** |
| Unit | seconds |
| Total activity groups | 23 (21 activities, `/vgr/pick_up_and_transport` split by resource) |
| Failed instances excluded | 5 (3× `/vgr/pick_up_and_transport` HTTP 418, 2× `/hbw/unload` HTTP 401) |
| Data-error outliers removed | 0 (the 0.03s `/hbw/unload` outlier is a failed instance, already excluded) |
| Early exit cases | **Included** (real scrap, not censoring) |

## 2. Fitting Gate Criteria

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15% of empirical mean |
| Theoretical std | within 25% of empirical std |
| p99 tail | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 (B=99) |

When any criterion fails:
- **10 ≤ N < 30**: empirical quantile table (inverse-CDF sampling)
- **N < 10**: triangular(min, median, max)
- **N = 1**: constant

## 3. Service Time Distributions

### 3.1 Parametric Fits (N ≥ 30, Gate Passed)

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/hbw/store_empty_bucket` | hbw_2 | 34 | uniform(loc=31.73, scale=12.30) | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ PASS |
| `/hbw/unload` | hbw_2 | 35 | triang(loc=31.59, c≈0, scale=21.13) | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ PASS |
| `/ov/burn` | ov_1, ov_2 | 32 | uniform(loc=21.42, scale=20.11) | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ PASS |

**Notes:**
- `/hbw/unload`: triang with c≈0 is effectively uniform-like; weibull_min also passed but had higher AIC.
- `/ov/burn`: observed mean ~30.5s (not planned 222s). Uniform best fits the bounded range [21.4, 41.5].
- All three parametric fits have mean_rel_err < 4% and std_rel_err < 5%.

### 3.2 Empirical Quantile Fallbacks (10 ≤ N < 30, or N ≥ 30 but no parametric passed)

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|---|
| ⚠️ `/vgr/pick_up_and_transport` | vgr_1 | 65 | empirical_quantiles | 34.23 | 34.23 | 14.23 | 14.23 | — | ⚠️ No parametric passed KS |
| ⚠️ `/vgr/pick_up_and_transport` | vgr_2 | 36 | empirical_quantiles | 39.96 | 39.96 | 4.18 | 4.18 | — | ⚠️ No parametric passed KS |
| ⚠️ `/wt/pick_up_and_transport` | wt_1, wt_2 | 29 | empirical_quantiles | 27.72 | 27.72 | 1.69 | 1.69 | — | ⚠️ N=29 < 30 |
| ⚠️ `/hbw/get_empty_bucket` | hbw_1 | 14 | empirical_quantiles | 38.38 | 38.38 | 4.23 | 4.23 | — | ⚠️ N=14 < 30 |
| ⚠️ `/hbw/store` | hbw_1 | 13 | empirical_quantiles | 37.20 | 37.20 | 3.44 | 3.44 | — | ⚠️ N=13 < 30 |
| ⚠️ `/hw/human_review` | hw_1 | 15 | empirical_quantiles | 46.81 | 46.81 | 54.25 | 54.25 | — | ⚠️ N=15 < 30 |
| ⚠️ `/mm/deburr` | mm_1, mm_2 | 19 | empirical_quantiles | 17.05 | 17.05 | 12.00 | 12.00 | — | ⚠️ N=19 < 30 |
| ⚠️ `/mm/mill` | mm_1, mm_2 | 11 | empirical_quantiles | 8.71 | 8.71 | 4.45 | 4.45 | — | ⚠️ N=11 < 30 |
| ⚠️ `/sm/sort` | sm_1, sm_2 | 13 | empirical_quantiles | 11.78 | 11.78 | 3.35 | 3.35 | — | ⚠️ N=13 < 30 |
| ⚠️ `/sm/transport` | sm_1, sm_2 | 19 | empirical_quantiles | 18.92 | 18.92 | 9.82 | 9.82 | — | ⚠️ N=19 < 30 |

**Notes:**
- `/vgr/pick_up_and_transport` (vgr_1, N=65): bimodal distribution (short moves ~11-26s and long moves ~38-52s). No single parametric family could capture this shape. Triang and uniform both failed KS (p=0.03, p=0.01). Empirical quantiles preserve the bimodality.
- `/vgr/pick_up_and_transport` (vgr_2, N=36): tight distribution but with a left tail. Triang failed KS (p=0.02). Empirical quantiles used.
- `/hw/human_review`: extreme variability (CV=1.16, range 0.33–185s). No parametric fit could capture this tail. Empirical quantiles preserve full range.
- `/mm/deburr`: outlier at 66.56s retained (real process variability). Empirical quantiles preserve this.
- `/sm/transport`: outlier at 58.33s retained. Empirical quantiles preserve this.

### 3.3 Triangular Fallbacks (N < 10)

| Activity | Resource | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|---|---|---|---|---|---|---|---|---|
| ⚠️ `/dm/cylindrical_drill` | dm_2 | 2 | triang(loc=39.08, c=0.5, scale=7.75) | 42.95 | 42.95 | 5.48 | — | ⚠️ N=2 |
| ⚠️ `/dm/drill` | dm_2 | 4 | triang(loc=15.81, c=0.37, scale=26.14) | 27.13 | 27.71 | 10.93 | — | ⚠️ N=4 |
| ⚠️ `/dm/lower` | dm_2 | 4 | triang(loc=13.83, c=0.97, scale=0.016) | 13.84 | 13.84 | 0.01 | — | ⚠️ N=4 |
| ⚠️ `/mm/drill` | mm_2 | 8 | triang(loc=5.08, c=0.36, scale=27.13) | 13.71 | 17.34 | 9.06 | — | ⚠️ N=8 |
| ⚠️ `/mm/transport_from_to` | mm_1, mm_2 | 3 | triang(loc=12.20, c=0.75, scale=0.25) | 12.35 | 12.35 | 0.13 | — | ⚠️ N=3 |
| ⚠️ `/ov/temper` | ov_1 | 8 | triang(loc=51.44, c=0.07, scale=1.56) | 51.72 | 51.99 | 0.52 | — | ⚠️ N=8 |
| ⚠️ `/pm/punch_gill` | pm_1 | 4 | triang(loc=23.86, c=0.91, scale=3.83) | 26.56 | 26.30 | 1.81 | — | ⚠️ N=4 |
| ⚠️ `/pm/punch_recesses` | pm_1 | 2 | triang(loc=23.67, c=0.5, scale=0.16) | 23.75 | 23.75 | 0.11 | — | ⚠️ N=2 |
| ⚠️ `/pm/punch_ribbing` | pm_1 | 2 | triang(loc=23.34, c=0.5, scale=0.45) | 23.57 | 23.57 | 0.32 | — | ⚠️ N=2 |

**Notes:**
- Triangular distributions use (min, median, max) as parameters. Fit mean = (min + median + max) / 3.
- `/mm/drill`: fit mean (17.34) differs from empirical mean (13.71) due to small N and skewed data. Triangular is the best available approximation.
- `/dm/drill`: similar small-sample issue; fit mean (27.71) vs empirical (27.13).
- All other triangular fits have fit mean within 1% of empirical mean.

## 4. Resource-Specific Splits

### 4.1 `/vgr/pick_up_and_transport`

Split by resource as confirmed by the extraction plan:

| Resource | N | Mean (s) | Std (s) | CV | Distribution |
|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | empirical_quantiles |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | empirical_quantiles |

**Justification:** vgr_1 handles Track 1 (shorter distances, bimodal distribution), vgr_2 handles Track 2 (longer, consistent distances). Mean difference ~5.7s and CV difference (0.42 vs 0.10) justify separate distributions.

### 4.2 `/hbw/store_empty_bucket`

All 34 instances run on `hbw_2` only. No split needed.

### 4.3 Other Activities with Multiple Resources

| Activity | Resources | N | Decision |
|---|---|---|---|
| `/ov/burn` | ov_1 (14), ov_2 (18) | 32 | Pooled (both ovens, similar process) |
| `/mm/deburr` | mm_1 (14), mm_2 (5) | 19 | Pooled (mm_2 too small for separate fit) |
| `/mm/mill` | mm_1 (7), mm_2 (4) | 11 | Pooled (both too small for separate fits) |
| `/mm/drill` | mm_2 only | 8 | Single resource |
| `/mm/transport_from_to` | mm_1 (1), mm_2 (2) | 3 | Pooled (too small to split) |
| `/sm/sort` | sm_1 (6), sm_2 (7) | 13 | Pooled (both too small for separate fits) |
| `/sm/transport` | sm_1 (9), sm_2 (10) | 19 | Pooled (both too small for separate fits) |
| `/wt/pick_up_and_transport` | wt_1 (14), wt_2 (15) | 29 | Pooled (both too small for separate fits) |

**Note on `/ov/burn` resource split:** When split by resource, ov_1 (N=14, mean=27.3s) and ov_2 (N=18, mean=32.9s) show different means. However, the pooled fit (N=32, uniform) passes the gate and is used. The variants section already routes specific variants to specific ovens, so the pooled distribution is applied to both.

## 5. Arrival Process

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 12 | categorical({1:0.333, 2:0.250, 3:0.083, 5:0.250, 9:0.083}) | 3.08 | 3.08 | — | — | — | ✅ Discrete |
| ⚠️ `intra_burst_iat` | 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | ⚠️ N=25 < 30 |
| ⚠️ `inter_burst_gap` | 11 | empirical_quantiles | 418.83 | 418.83 | 334.40 | 334.40 | — | ⚠️ N=11 < 30 |

**Notes:**
- Model: `two_regime_bursts` (confirmed by CV=2.04 of global IATs, gap-to-burst ratio 212×)
- Burst sizes are discrete; categorical distribution uses observed frequencies
- Intra-burst IATs: N=25 < 30, empirical quantiles preserve the right-skewed distribution
- Inter-burst gaps: N=11 < 30, empirical quantiles preserve the wide range (33–989s)

## 6. Failure Probabilities

| Activity | Resource | Failures | Total attempts | Failure probability |
|---|---|---|---|---|
| `/hbw/unload` | hbw_2 | 2 | 37 | 0.0541 |
| `/vgr/pick_up_and_transport` | vgr_1 | 3 | 68 | 0.0441 |
| `/vgr/pick_up_and_transport` | vgr_2 | 0 | 36 | 0.000 |

All other activities: 0 failures observed.

## 7. Spec Verification Summary

| Section | Status | Notes |
|---|---|---|
| `activities` | ✅ Verified | 21 activities, 23 groups. All distributions match fresh fitting results. |
| `arrivals` | ✅ Verified | Two-regime bursts model. All parameters match extraction. |
| `variants` | ✅ Consistent | Resource routing matches activity eligible_resources. |
| `resources` | ✅ Consistent | 15 resources, all referenced by activities. |

**No corrections needed.** The spec sections are consistent with the fresh fitting results.

## 8. Summary Statistics

| Category | Count | Details |
|---|---|---|
| Parametric fits (gate passed) | 3 | uniform (2), triang (1) |
| Empirical quantile fallbacks | 10 | N=11–65, no parametric passed or N<30 |
| Triangular fallbacks | 9 | N=2–8 |
| Total activity groups | 23 | 21 activities, 1 split by resource |
| Arrival parameters | 3 | burst_size, intra_burst_iat, inter_burst_gap |
| Activities with failures | 2 | `/hbw/unload` (5.4%), `/vgr/pick_up_and_transport` vgr_1 (4.4%) |

## 9. Known Limitations

1. **Small samples (N < 10):** 9 activities use triangular approximations. These are the best available given the data but may not capture the true distribution shape.
2. **Bimodal `/vgr/pick_up_and_transport` (vgr_1):** Empirical quantiles preserve the bimodality but cannot extrapolate beyond observed range.
3. **`/ov/burn` resource heterogeneity:** ov_1 and ov_2 have different means (27.3s vs 32.9s) but are pooled. The pooled uniform distribution is a reasonable approximation.
4. **Arrival process:** Only 11 inter-burst gaps and 12 bursts observed. The empirical quantile tables for gaps and burst sizes are based on limited data.
