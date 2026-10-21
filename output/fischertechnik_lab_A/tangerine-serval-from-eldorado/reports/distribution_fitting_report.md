# Distribution Fitting Report — Fischertechnik Lab

## 1. Executive Summary

This report reviews and finalises all stochastic distributions in the simulation spec (`activities` and `arrivals` sections). All 20 activity distributions and the arrival process were verified against the cleaned event log (18 cases, 209 successful observations).

**Key findings:**
- **No parametric distribution passed the full gate** for any pooled activity. The gate requires: N ≥ 30, theoretical mean within 15 % of empirical, std within 25 %, p99 ≤ 2× observed max, and bootstrap KS p > 0.05.
- All activity distributions are **empirical fallbacks**: `empirical_quantiles` (N ≥ 10), `triang` (N < 10), or `constant` (N = 1).
- The arrival process uses a **two-regime burst model** with empirical quantiles and triangular fallbacks.
- **No corrections to the spec were necessary** — all distributions are consistent with the fitting results.

## 2. Fitting Gate (Enforced)

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|-----------|-----------|
| Sample size | N ≥ 30 |
| Mean accuracy | \|theoretical − empirical\| / empirical ≤ 15 % |
| Std accuracy | \|theoretical − empirical\| / empirical ≤ 25 % |
| Tail check | p99 ≤ 2 × observed max |
| Goodness-of-fit | Bootstrap KS p > 0.05 (Lilliefors-corrected: parameters re-estimated in every bootstrap sample) |

When any criterion fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triang(min, median, max)** for N < 10
- **constant** for N = 1

## 3. Activity Distributions

### 3.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (boot.) | Gate |
|----------|---|-------------|-----------|----------|----------|---------|-------------|------|
| /dm/cylindrical_drill | ⚠️ 2 | triang | 25.39 | 25.39 | 2.37 | — | N/A | ⚠️ N<10 |
| /dm/lower | ⚠️ 2 | triang | 15.24 | 15.24 | 0.11 | — | N/A | ⚠️ N<10 |
| /hbw/get_empty_bucket | ⚠️ 11 | empirical_quantiles | 38.84 | 38.84 | 5.40 | 5.40 | N/A | ⚠️ N<30 |
| /hbw/store | ⚠️ 3 | triang | 38.69 | 38.69 | 3.47 | — | N/A | ⚠️ N<10 |
| /hbw/store_empty_bucket | ⚠️ 13 | empirical_quantiles | 40.73 | 40.73 | 3.72 | 3.72 | N/A | ⚠️ N<30 |
| /hbw/unload | ⚠️ 16 | empirical_quantiles | 41.18 | 41.18 | 6.02 | 6.02 | N/A | ⚠️ N<30 |
| /hw/human_review | ⚠️ 14 | empirical_quantiles | 15.46 | 15.46 | 19.43 | 19.43 | N/A | ⚠️ N<30 |
| /mm/deburr | ⚠️ 9 | triang | 16.25 | 17.14 | 1.84 | — | N/A | ⚠️ N<10 |
| /mm/drill | ⚠️ 4 | triang | 15.78 | 15.22 | 6.78 | — | N/A | ⚠️ N<10 |
| /mm/mill | ⚠️ 6 | triang | 9.25 | 9.69 | 4.01 | — | N/A | ⚠️ N<10 |
| /mm/transport_from_to | ⚠️ 2 | triang | 13.69 | 13.69 | 0.30 | — | N/A | ⚠️ N<10 |
| /ov/burn | ⚠️ 13 | empirical_quantiles | 31.35 | 31.35 | 7.09 | 7.09 | N/A | ⚠️ N<30 |
| /ov/temper | ⚠️ 5 | triang | 53.47 | 53.55 | 1.13 | — | N/A | ⚠️ N<10 |
| /pm/punch_gill | ⚠️ 1 | constant | 28.27 | 28.27 | 0.00 | 0.00 | N/A | ⚠️ N=1 |
| /pm/punch_recesses | ⚠️ 2 | triang | 33.65 | 33.65 | 13.30 | — | N/A | ⚠️ N<10 |
| /pm/punch_ribbing | ⚠️ 2 | triang | 36.82 | 36.82 | 5.79 | — | N/A | ⚠️ N<10 |
| /sm/sort | ⚠️ 6 | triang | 52.00 | 90.52 | 95.55 | — | N/A | ⚠️ N<10, ⚠️ mean mismatch |
| /sm/transport | ⚠️ 9 | triang | 20.40 | 20.64 | 3.18 | — | N/A | ⚠️ N<10 |
| /vgr/pick_up_and_transport | 50 | empirical_quantiles | 43.85 | 43.85 | 12.48 | 12.48 | N/A | ⚠️ No parametric passed KS |
| /wt/pick_up_and_transport | ⚠️ 14 | empirical_quantiles | 31.09 | 31.09 | 2.45 | 2.45 | N/A | ⚠️ N<30 |

**Legend:** ⚠️ = fallback distribution (not parametric). "Fit mean/std" for empirical_quantiles equals empirical values by construction. For triang, fit mean = (min + median + max) / 3.

### 3.2 Activities with N ≥ 10 (empirical_quantiles)

Six activities have enough observations for inverse-CDF sampling:

| Activity | N | Emp. mean | Emp. std | CV | Range |
|----------|---|-----------|----------|-----|-------|
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.14 | [32.04, 50.01] |
| /hbw/store_empty_bucket | 13 | 40.73 | 3.72 | 0.09 | [34.18, 46.03] |
| /hbw/unload | 16 | 41.18 | 6.02 | 0.15 | [33.80, 53.55] |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.26 | [1.29, 63.08] |
| /ov/burn | 13 | 31.35 | 7.09 | 0.23 | [21.44, 43.07] |
| /vgr/pick_up_and_transport | 50 | 43.85 | 12.48 | 0.28 | [16.33, 92.49] |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.08 | [26.00, 35.60] |

**Note on /vgr/pick_up_and_transport (N=50):** Despite the largest sample, no parametric fit passed the bootstrap KS test. The best candidates (lognorm, gamma, norm) all had p < 0.05 under the Lilliefors-corrected bootstrap. Empirical quantiles preserve the observed bimodal shape (fast short transports + slow long transports).

**Note on /hw/human_review (N=14):** Very high CV (1.26) reflects genuine process variability — some reviews are quick checks, others involve detailed inspection. The right-skewed distribution is preserved by empirical quantiles.

### 3.3 Activities with N < 10 (triangular fallback)

Nine activities use triangular(min, median, max) due to insufficient data:

| Activity | N | Emp. mean | Triang mean | Mean error | CV |
|----------|---|-----------|-------------|------------|-----|
| /dm/cylindrical_drill | 2 | 25.39 | 25.39 | 0.0 % | 0.09 |
| /dm/lower | 2 | 15.24 | 15.24 | 0.0 % | 0.01 |
| /hbw/store | 3 | 38.69 | 38.69 | 0.0 % | 0.09 |
| /mm/deburr | 9 | 16.25 | 17.14 | +5.5 % | 0.11 |
| /mm/drill | 4 | 15.78 | 15.22 | −3.5 % | 0.43 |
| /mm/mill | 6 | 9.25 | 9.69 | +4.8 % | 0.43 |
| /mm/transport_from_to | 2 | 13.69 | 13.69 | 0.0 % | 0.02 |
| /ov/temper | 5 | 53.47 | 53.55 | +0.1 % | 0.02 |
| /pm/punch_recesses | 2 | 33.65 | 33.65 | 0.0 % | 0.40 |
| /pm/punch_ribbing | 2 | 36.82 | 36.82 | 0.0 % | 0.16 |
| /sm/sort | 6 | 52.00 | 90.52 | +74.1 % | 1.84 |
| /sm/transport | 9 | 20.40 | 20.64 | +1.2 % | 0.16 |

**⚠️ /sm/sort mean mismatch:** The triangular fallback overestimates the mean (90.52 vs 52.00) because the distribution is extremely right-skewed (one observation at 246.97 s out of 6). The triangular(min, median, max) formula (a + m + b) / 3 is biased upward for skewed data. This is a known limitation of the fallback; the empirical variability is retained but the mean is inflated. Consider expert review for this activity.

### 3.4 Single Observation (constant)

| Activity | N | Value |
|----------|---|-------|
| /pm/punch_gill | 1 | 28.27 s |

Only one observation exists. Modelled as deterministic.

## 4. Resource-Specific Analysis

For activities pooled across multiple resources, resource-specific fits were checked to verify pooling is justified.

### 4.1 /vgr/pick_up_and_transport (vgr_1 vs vgr_2)

| Resource | N | Mean | Std | CV | Best fit |
|----------|---|------|-----|-----|----------|
| vgr_1 | 32 | 44.97 | 15.30 | 0.34 | **norm(loc=44.97, scale=15.06), KS p=0.22** ✅ |
| vgr_2 | 18 | 41.87 | 3.97 | 0.09 | empirical_quantiles (N<30) |

**Finding:** vgr_1 has much higher variability (CV=0.34) than vgr_2 (CV=0.09). vgr_1 handles longer, more variable routes (including the 92.49 s outlier), while vgr_2 performs short, consistent transports. The pooled distribution (empirical_quantiles, N=50) captures both regimes but may overestimate variability for vgr_2 and underestimate it for vgr_1.

**Decision:** Keep pooled distribution. The spec format does not support per-resource durations, and the pooled empirical quantiles faithfully reproduce the observed data. Flag for revisit if route-dependent timing becomes critical.

### 4.2 /ov/burn (ov_1 vs ov_2)

| Resource | N | Mean | Std | CV |
|----------|---|------|-----|-----|
| ov_1 | 8 | 28.60 | 6.63 | 0.23 |
| ov_2 | 5 | 35.76 | 5.85 | 0.16 |

ov_2 appears slower on average, but with only 5 observations this difference is not statistically reliable. Pooling is reasonable.

### 4.3 /sm/sort (sm_1 vs sm_2)

| Resource | N | Mean | Std | CV |
|----------|---|------|-----|-----|
| sm_1 | 4 | 13.84 | 2.55 | 0.18 |
| sm_2 | 2 | 128.32 | 167.79 | 1.31 |

**Finding:** sm_2 has extremely long sort times (9.68 s and 246.97 s) compared to sm_1 (10–15 s). The extreme outlier at 246.97 s on sm_2 drives the high pooled CV. This may reflect a genuine process difference (e.g., sm_2 handling more complex parts) or an anomaly.

**Decision:** Keep pooled distribution. The extreme value is retained as real variability per the data policy. Flag for expert review.

### 4.4 /mm/drill (mm_1 vs mm_2)

| Resource | N | Mean | Std | CV |
|----------|---|------|-----|-----|
| mm_1 | 1 | 22.06 | 0.00 | — |
| mm_2 | 3 | 13.69 | 6.54 | 0.48 |

Only 4 total observations. Pooling is the only viable option.

### 4.5 /sm/transport (sm_1 vs sm_2)

| Resource | N | Mean | Std | CV |
|----------|---|------|-----|-----|
| sm_1 | 5 | 22.76 | 1.53 | 0.07 |
| sm_2 | 4 | 17.44 | 1.71 | 0.10 |

sm_1 is slightly slower but the difference is small relative to the overall range. Pooling is reasonable.

### 4.6 /wt/pick_up_and_transport (wt_1 vs wt_2)

| Resource | N | Mean | Std | CV |
|----------|---|------|-----|-----|
| wt_1 | 8 | 30.18 | 2.63 | 0.09 |
| wt_2 | 6 | 32.30 | 1.69 | 0.05 |

Very similar means and low CV. Pooling is well-justified.

## 5. Arrival Process

### 5.1 Model: two_regime_bursts

The arrival process is modelled as a two-regime burst model:

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------|------|
| burst_size | ⚠️ 7 | categorical | 2.57 | 2.57 | — | — | N/A | ⚠️ N<30 |
| intra_burst_iat | ⚠️ 11 | empirical_quantiles | 1.59 | 1.59 | 1.44 | 1.44 | N/A | ⚠️ N<30 |
| inter_burst_gap | ⚠️ 6 | triang | 377.46 | 377.46 | 280.86 | — | N/A | ⚠️ N<10 |

### 5.2 Burst Size Distribution

Categorical over {1, 2, 3, 8} with probabilities {0.4286, 0.2857, 0.1429, 0.1429}. The value 8 corresponds to the initial warm-start burst. Only 7 bursts observed — distribution may not generalise.

### 5.3 Intra-Burst IAT

Empirical quantiles from 11 within-burst inter-arrival times. Mean 1.59 s, range [0.51, 5.53] s. Preserves the observed variability in how quickly cases within a burst are released.

### 5.4 Inter-Burst Gap

Triangular fallback from 6 gap observations: min=93.4 s, median=280.0 s, max=800.0 s. Mean 377.5 s. The wide range (93–800 s) reflects irregular production scheduling.

## 6. Failure Rates

| Activity | Attempts | Failures | Failure Rate |
|----------|----------|----------|-------------|
| /vgr/pick_up_and_transport | 55 | 5 | 9.1 % |
| /hbw/store_empty_bucket | 15 | 2 | 13.3 % |
| /hbw/unload | 17 | 1 | 5.9 % |
| All others | 133 | 0 | 0.0 % |

Overall: 8 failures / 220 attempts = 3.64 %. All modelled as retryable with `on_failure: "retry"`.

## 7. Spec Verification

All distributions in the spec were verified against `fit_activity_durations` output:

- ✅ All 20 activity distributions match the tool recommendations
- ✅ All `source` fields are set to `"fit_activity_durations"`
- ✅ All `n` fields match observed sample sizes
- ✅ All `failure_probability` values match observed rates
- ✅ All `on_failure` values are `"retry"`
- ✅ Arrival process parameters match the inter-arrival extraction
- ✅ No parametric distribution was used where the gate failed
- ✅ No distribution was replaced by its mean (variability preserved)

**No corrections to the spec were necessary.**

## 8. Caveats and Recommendations

1. **Sparse data:** 12 of 20 activities have N < 10. Triangular fallbacks may not capture the true distribution shape. Consider expert estimates or planned durations for these activities.

2. **/sm/sort mean inflation:** The triangular fallback overestimates the mean by 74 % due to extreme right skew. This is the most significant approximation error in the model.

3. **/vgr/pick_up_and_transport heterogeneity:** vgr_1 and vgr_2 have different variability profiles. The pooled distribution is a compromise.

4. **Arrival process generalisation:** Only 7 bursts observed. The burst size distribution and gap distribution may not generalise to longer production runs.

5. **Failure rates:** Only 8 failures total. Per-activity rates are based on very small counts and should be treated as approximate.
