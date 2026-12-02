# Distribution Fitting Report — Fischertechnik Manufacturing Simulation

## 1. Executive Summary

This report reviews all service-time and arrival distributions for the Fischertechnik simulation. **No parametric distribution passes the full gate** (N≥30, moment/tail checks, bootstrap KS p>0.05) for any pooled activity. All activities use empirical fallbacks:

| Category | Count |
|---|---|
| Activities with N≥30 | 1 (`/vgr/pick_up_and_transport`, N=50) |
| Activities with 10≤N<30 | 5 (empirical quantiles) |
| Activities with 5≤N<10 | 4 (triangular fallback) |
| Activities with N<5 | 10 (triangular or constant) |

**Corrections applied:**
- `/hbw/unload`: failure_probability corrected from 0.0 → 0.0588 (1 failure in 17 attempts)
- `/hbw/store_empty_bucket`: failure_probability corrected from 0.1429 → 0.1333 (2 failures in 15 attempts)
- `/vgr/pick_up_and_transport`: failure_probability corrected from 0.0926 → 0.0909 (5 failures in 55 attempts)
- Quantile tables updated from fresh `fit_activity_durations` run

## 2. Parametric Gate Criteria

A parametric family is accepted only when **ALL** conditions hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean error | \|theoretical − empirical\| / empirical ≤ 15% |
| Std error | \|theoretical − empirical\| / empirical ≤ 25% |
| Tail check | p99 ≤ 2 × observed max |
| Bootstrap KS | p > 0.05 (Lilliefors-corrected, B=99) |

When any condition fails, the recommendation is:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triangular(min, median, max)** for 3 ≤ N < 10
- **constant** for N = 1

## 3. Activity Service Times

### 3.1 Activities with N ≥ 30

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 50 | empirical_quantiles | 41.97 | — | 12.80 | — | norm: 0.01 | ❌ All parametric rejected |

**Detail:** norm (p=0.01), lognorm (p=0.01), gamma (p=0.01) all fail bootstrap KS. The distribution is bimodal (short local moves vs long cross-facility moves), which no single parametric family captures. Empirical quantiles preserve the observed shape.

**Resource split:** vgr_1 (N=32) passes norm (KS p=0.17, mean=42.64, std=15.56); vgr_2 (N=18) uses empirical. The extraction plan pools VGRs as identical hardware, so the pooled empirical is retained.

### 3.2 Activities with 10 ≤ N < 30 ⚠️

| Activity | N | Recommended | Emp. mean | Emp. std | Best alternative | Reason |
|---|---|---|---|---|---|---|
| `/hbw/unload` | 16 | empirical_quantiles | 39.29 | 5.80 | gamma (mean err 3.8%, std err 8.4%) | N<30 |
| `/hw/human_review` | 14 | empirical_quantiles | 14.00 | 19.21 | gamma (mean err 4.8%, std err 18.2%) | N<30; highly skewed |
| `/wt/pick_up_and_transport` | 14 | empirical_quantiles | 27.38 | 1.55 | weibull_min (mean err 2.9%, std err 184%) | N<30; very low CV |
| `/hbw/store_empty_bucket` | 13 | empirical_quantiles | 39.43 | 3.85 | uniform (mean err 1.7%, std err 8.4%) | N<30 |
| `/ov/burn` | 13 | empirical_quantiles | 30.14 | 6.67 | weibull_min (mean err 5.3%, std err 77.2%) | N<30 |
| `/hbw/get_empty_bucket` | 11 | empirical_quantiles | 37.06 | 5.04 | weibull_min (mean err 0.1%, std err 1.1%) | N<30 |

All use empirical quantiles because N < 30. The alternatives shown have reasonable moment matches but cannot be trusted without the bootstrap KS test at these sample sizes.

### 3.3 Activities with 5 ≤ N < 10 ⚠️ (Triangular Fallback)

| Activity | N | Recommended | Emp. mean | Triang mean | Emp. std | Triang std | Bias |
|---|---|---|---|---|---|---|---|
| `/mm/deburr` | 9 | triang | 14.46 | 14.50 | 0.36 | 0.34 | +0.3% |
| `/sm/transport` | 9 | triang | 17.52 | 18.07 | 3.01 | 2.64 | +3.1% |
| `/mm/mill` | 6 | triang | 6.67 | 8.20 | 3.80 | 3.19 | +22.9% ⚠️ |
| `/sm/sort` | 6 | triang | 50.15 | 88.73 | 95.83 | 71.00 | +76.9% ⚠️ |

**⚠️ `/sm/sort`**: The triangular fallback has severe mean bias (50.1s vs 88.7s) because the data contains an extreme outlier (245.7s among values of 8–14s). The triangular(min=8.36, median=12.14, max=245.7) is dominated by the max. This is a known limitation of the triangular fallback with outliers.

**⚠️ `/mm/mill`**: Similar issue — one outlier at 14.4s among five values near 5.1s inflates the triangular mean by 23%.

### 3.4 Activities with N < 5 ⚠️ (Very Low Confidence)

| Activity | N | Recommended | Emp. mean | Emp. std |
|---|---|---|---|---|
| `/mm/drill` | 4 | triang | 14.44 | 6.57 |
| `/ov/temper` | 5 | triang | 51.54 | 0.06 |
| `/hbw/store` | 3 | triang | 37.98 | 3.95 |
| `/dm/cylindrical_drill` | 2 | triang | 23.99 | 2.86 |
| `/dm/lower` | 2 | triang | 14.01 | 0.19 |
| `/mm/transport_from_to` | 2 | triang | 12.87 | 0.39 |
| `/pm/punch_recesses` | 2 | triang | 23.64 | 0.27 |
| `/pm/punch_ribbing` | 2 | triang | 27.39 | 5.41 |
| `/pm/punch_gill` | 1 | constant | 27.48 | 0.00 |

These distributions are based on very few observations and should be treated as provisional.

## 4. Resource-Specific Analysis

The extraction plan identifies activities performed on multiple resources. The `activity_resource` grouping reveals:

| Activity | Resource | N | Mean | Std | vs pooled |
|---|---|---|---|---|---|
| `/mm/mill` | mm_1 | 5 | 5.12 | 0.10 | Much lower than pooled (6.67) |
| `/mm/mill` | mm_2 | 1 | 14.44 | 0.00 | Single outlier |
| `/mm/drill` | mm_1 | 1 | 20.91 | 0.00 | Single observation |
| `/mm/drill` | mm_2 | 3 | 12.29 | 6.07 | Lower than pooled (14.44) |
| `/mm/deburr` | mm_1 | 8 | 14.49 | 0.38 | Similar to pooled (14.46) |
| `/mm/deburr` | mm_2 | 1 | 14.24 | 0.00 | Single observation |
| `/ov/burn` | ov_1 | 8 | 27.20 | 5.67 | Lower than pooled (30.14) |
| `/ov/burn` | ov_2 | 5 | 34.85 | 5.67 | Higher than pooled |
| `/sm/sort` | sm_1 | 4 | 11.70 | 2.28 | Much lower than pooled (50.15) |
| `/sm/sort` | sm_2 | 2 | 127.03 | 167.82 | Extreme outlier drives pooled |
| `/sm/transport` | sm_1 | 5 | 19.92 | 1.41 | Higher than pooled (17.52) |
| `/sm/transport` | sm_2 | 4 | 14.53 | 0.13 | Lower than pooled |
| `/vgr/pick_up_and_transport` | vgr_1 | 32 | 42.64 | 15.81 | Higher variance |
| `/vgr/pick_up_and_transport` | vgr_2 | 18 | 40.76 | 3.73 | Much lower variance |
| `/wt/pick_up_and_transport` | wt_1 | 8 | 26.09 | 0.18 | Lower than pooled (27.38) |
| `/wt/pick_up_and_transport` | wt_2 | 6 | 29.09 | 0.16 | Higher than pooled |

**Key findings:**
- `/sm/sort`: sm_1 (N=4, mean=11.7s) vs sm_2 (N=2, mean=127s) — the pooled distribution is dominated by sm_2 outliers. The resource-specific behavior is extreme.
- `/ov/burn`: ov_1 (mean=27.2s) vs ov_2 (mean=34.8s) — ~28% difference, but N too small to confirm.
- `/vgr/pick_up_and_transport`: vgr_1 has much higher variance (15.8 vs 3.7), suggesting different route types.

**Decision:** Keep pooled distributions as specified in the extraction plan. Resource-specific splits would require too many single-observation distributions. The pooled empirical quantiles are the most robust choice given the data.

## 5. Arrival Process

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | Gate |
|---|---|---|---|---|---|---|---|
| `burst_size` | 6 | categorical [1,2,8] | 2.50 | 2.50 | — | — | ⚠️ N<30 |
| `intra_burst_iat` | 9 | triang | 1.11 | 1.11 | 0.65 | 0.58 | ⚠️ N<30 |
| `inter_burst_gap` | 5 | triang | 396.77 | 396.77 | 353.28 | 280.00 | ⚠️ N<30 |

All arrival parameters use fallback distributions due to small sample sizes. The burst model structure (two_regime_bursts) is justified by the observed pattern: initial burst of 8, followed by smaller bursts (1–3 cases) separated by gaps of 93–800 seconds.

## 6. Failure Probabilities

| Activity | Attempts | Failures | p_fail | Source |
|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | 55 | 5 | 0.0909 | fit_activity_durations |
| `/hbw/store_empty_bucket` | 15 | 2 | 0.1333 | fit_activity_durations |
| `/hbw/unload` | 17 | 1 | 0.0588 | fit_activity_durations |
| All others | — | 0 | 0.0 | fit_activity_durations |

All failures are modeled as per-activity Bernoulli with immediate retry (`on_failure: "retry"`).

## 7. Summary of Corrections

| Field | Before | After | Reason |
|---|---|---|---|
| `/hbw/unload` failure_probability | 0.0 | 0.0588 | 1 failure observed in 17 attempts |
| `/hbw/store_empty_bucket` failure_probability | 0.1429 | 0.1333 | Recalculated: 2/15 = 0.1333 |
| `/vgr/pick_up_and_transport` failure_probability | 0.0926 | 0.0909 | Recalculated: 5/55 = 0.0909 |
| All quantile tables | Previous fit | Fresh fit | Updated from latest `fit_activity_durations` run |

## 8. Recommendations for Future Data Collection

1. **`/sm/sort`**: The extreme outlier (245.7s) vs typical values (8–14s) suggests a data quality issue or a fundamentally different process path. Investigate whether sm_2 has a different sorting mechanism.
2. **`/mm/mill`**: One outlier at 14.4s among five values near 5.1s. Verify whether mm_2 (single observation at 14.4s) has different parameters.
3. **`/ov/burn`**: ~28% mean difference between ov_1 and ov_2. Collect more data to confirm whether oven-specific distributions are needed.
4. **Low-N activities**: 10 activities have N < 5. These distributions are provisional and should be revisited with more data.
