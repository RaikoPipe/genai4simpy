# Distribution Fitting Report — Fischertechnik Lab B (Miniature Artificial Pillbug)

## 1. Overview

This report documents the final review and validation of all service-time and arrival distributions used in the simulation model. Distributions were fitted using the `fit_activity_durations` tool with a strict gate: parametric families are only used when N ≥ 30, theoretical mean within 15% and std within 25% of empirical moments, p99 ≤ 2× observed max, and the parametric-bootstrap KS test (Lilliefors-type, B=99) does not reject at α=0.05. Otherwise, empirical quantile tables (inverse-CDF sampling) or triangular fallbacks (N < 10) are used.

| Metric | Value |
|---|---|
| Total activity instances | 461 |
| Failed instances excluded | 9 |
| Valid instances used | 452 |
| Distinct activities | 20 |
| Parametric fits (passed gate) | 2 |
| Empirical quantile fallbacks | 11 |
| Triangular fallbacks (N < 10) | 7 |

---

## 2. Gate Criteria (Enforced)

A parametric distribution is used **only** when ALL of the following hold:

| Check | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean relative error | ≤ 15% |
| Std relative error | ≤ 25% |
| Tail ratio (p99 / max) | ≤ 2.0 |
| Bootstrap KS p-value | > 0.05 (B=99, parameters re-estimated per sample) |

When any check fails, the recommendation falls back to:
- **Empirical quantiles** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

---

## 3. Service Time Distributions

### 3.1 Parametric Fits (Passed Gate)

| Activity | N | Family | Params | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|---|
| `/ov/burn` | 33 | weibull_min | c=0.555, loc=20.78, scale=9.53 | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ Pass |
| `/hbw/unload` | 36 | triang | c=1e-06, loc=32.53, scale=22.09 | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ Pass |

**Notes:**
- `/ov/burn`: The weibull_min fit has shape c < 1 (heavy-tailed), reflecting the extreme value at 218.69s. Mean error is 7.75% (within 15% gate). Only parametric fit to pass the full gate.
- `/hbw/unload`: Triangular is the best AIC among valid fits (gamma and lognorm also passed but with higher AIC). The near-zero c parameter (1e-06) indicates the mode is at the minimum, consistent with right-skewed data.

### 3.2 Empirical Quantile Fallbacks (Parametric Gate Failed)

| Activity | N | Emp. Mean | Emp. Std | CV | Reason |
|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | 0.130 | ⚠️ N < 30 |
| `/hbw/store` | 14 | 37.73 | 2.80 | 0.074 | ⚠️ N < 30 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | 0.159 | KS rejected (norm p=0.01, gamma p=0.01) |
| `/hw/human_review` | 24 | 20.92 | 29.94 | 1.431 | ⚠️ N < 30; extreme CV |
| `/mm/deburr` | 25 | 14.39 | 0.61 | 0.042 | ⚠️ N < 30 |
| `/mm/mill` | 19 | 7.61 | 4.13 | 0.543 | ⚠️ N < 30; bimodal |
| `/ov/temper` | 14 | 52.69 | 1.28 | 0.024 | ⚠️ N < 30 |
| `/sm/sort` | 16 | 14.11 | 9.43 | 0.668 | ⚠️ N < 30 |
| `/sm/transport` | 21 | 19.87 | 7.21 | 0.363 | ⚠️ N < 30 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | 0.308 | KS rejected (all families) |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | 0.061 | KS rejected (all families) |

**Notable cases:**
- `/hbw/store_empty_bucket` (N=35): Despite adequate sample size, no parametric fit passed the bootstrap KS test. The extreme low value (9.30s) creates a bimodal pattern that standard families cannot capture.
- `/vgr/pick_up_and_transport` (N=126): Largest sample but no parametric fit passed. The data has a complex shape with a cluster near 11-21s and another near 32-55s, likely reflecting different transport distances.
- `/wt/pick_up_and_transport` (N=37): Bimodal pattern (cluster at ~26s and ~29.5s) prevents parametric fits from passing KS.
- `/hw/human_review` (N=24): Extremely high CV (1.43) with many short reviews and a few very long ones. Median is 5.63s vs mean of 20.92s.

### 3.3 Triangular Fallbacks (N < 10)

| Activity | N | Emp. Mean | Emp. Std | CV | Min | Median | Max |
|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | 0.086 | 26.91 | 31.77 | 32.81 |
| `/dm/lower` | 4 | 13.93 | 0.11 | 0.008 | 13.81 | 13.95 | 14.03 |
| `/mm/drill` | 7 | 11.13 | 5.46 | 0.491 | 5.28 | 15.43 | 15.66 |
| `/mm/transport_from_to` | 3 | 15.67 | 6.39 | 0.408 | 11.75 | 12.22 | 23.05 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | 0.017 | 27.45 | 27.51 | 28.28 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | 0.008 | 23.16 | 23.38 | 23.61 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | 0.150 | 22.83 | 23.19 | 31.36 |

All triangular distributions use the form Triangular(min, median, max), which preserves the observed range and central tendency. These activities are variant-specific and appear infrequently.

---

## 4. Resource-Specific Analysis

Seven activities span multiple resources. The extraction plan pools observations across resources due to small per-resource sample sizes. Resource-specific analysis reveals:

| Activity | Resource | N | Mean | Std | Pooled Mean | Difference |
|---|---|---|---|---|---|---|
| `/ov/burn` | ov_1 | 21 | 26.79 | 5.27 | 34.15 | -21.6% |
| `/ov/burn` | ov_2 | 12 | 47.03 | 54.72 | 34.15 | +37.7% |
| `/vgr/pick_up_and_transport` | vgr_1 | 84 | 36.50 | 13.82 | 37.94 | -3.8% |
| `/vgr/pick_up_and_transport` | vgr_2 | 42 | 40.83 | 4.23 | 37.94 | +7.6% |
| `/wt/pick_up_and_transport` | wt_1 | 23 | 26.20 | 0.59 | 27.45 | -4.6% |
| `/wt/pick_up_and_transport` | wt_2 | 14 | 29.50 | 0.13 | 27.45 | +7.5% |
| `/mm/mill` | mm_1 | 15 | 5.80 | 2.30 | 7.61 | -23.8% |
| `/mm/mill` | mm_2 | 4 | 14.40 | 0.21 | 7.61 | +89.4% |
| `/mm/deburr` | mm_1 | 21 | 14.41 | 0.67 | 14.39 | +0.1% |
| `/mm/deburr` | mm_2 | 4 | 14.32 | 0.12 | 14.39 | -0.5% |
| `/sm/sort` | sm_1 | 10 | 16.92 | 11.15 | 14.11 | +20.0% |
| `/sm/sort` | sm_2 | 6 | 9.43 | 0.78 | 14.11 | -33.2% |
| `/sm/transport` | sm_1 | 13 | 23.20 | 7.43 | 19.87 | +16.8% |
| `/sm/transport` | sm_2 | 8 | 14.46 | 0.25 | 19.87 | -27.2% |

**Decision:** Despite notable differences for `/ov/burn`, `/mm/mill`, `/sm/sort`, and `/sm/transport`, the pooled fits are retained because:
1. Per-resource sample sizes are too small (often ≤5) for reliable separate fits
2. The variants specify which resource each case uses, so the pooled distribution is applied to the correct resource
3. The extraction plan explicitly decided to pool based on insufficient evidence of systematic resource differences

**Recommendation for future data collection:** If more data becomes available, consider separate fits for `/ov/burn` (ov_1 vs ov_2 differ by 75%), `/mm/mill` (mm_1 vs mm_2 differ by 150%), and `/sm/transport` (sm_1 vs sm_2 differ by 60%).

---

## 5. Arrival Process

### 5.1 Model: Two-Regime Bursts

| Parameter | N | Recommended | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 14 | categorical {1,2,4,5,6,9} | 2.71 | 2.71 | — | — | — | ✅ Empirical |
| `intra_burst_iat` | 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | ⚠️ N < 30 |
| `inter_burst_gap` | 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | ⚠️ N < 30 |

**Rationale:**
- Burst size is modeled as a categorical distribution over observed values (1, 2, 4, 5, 6, 9) with empirical probabilities. 57% of bursts are single-case.
- Both IAT distributions use empirical quantiles due to small sample sizes (N=24 and N=13 respectively). Parametric fitting is not attempted for N < 30.
- The two-regime decomposition is well-supported: gap-to-burst ratio of 161.5× and log-separation of 0.882.

---

## 6. Failure Probabilities

| Activity | Failed | Total | Failure Probability |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 41 | 0.098 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.054 |
| `/hbw/unload` | 2 | 38 | 0.053 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.008 |
| All other activities | 0 | — | 0.000 |

All failure probabilities are consistent with the observed data. The highest failure rate (9.8% for `/wt/pick_up_and_transport`) is concentrated on `wt_1` (4/27 = 14.8%). All activities use `on_failure: retry`.

---

## 7. Comparison with Planned Durations

| Activity | Empirical Mean | Planned Mean | Deviation | Within 30%? |
|---|---|---|---|---|
| `/dm/cylindrical_drill` | 30.82 | 30.00 | +2.7% | ✅ |
| `/dm/lower` | 13.93 | 14.00 | -0.5% | ✅ |
| `/hbw/get_empty_bucket` | 39.40 | 40.00 | -1.5% | ✅ |
| `/hbw/store` | 37.73 | 40.00 | -5.7% | ✅ |
| `/hbw/store_empty_bucket` | 36.82 | 40.00 | -8.0% | ✅ |
| `/hbw/unload` | 39.87 | 40.00 | -0.3% | ✅ |
| `/hw/human_review` | 20.92 | 30.00 | -30.3% | ⚠️ |
| `/mm/deburr` | 14.39 | 15.00 | -4.1% | ✅ |
| `/mm/drill` | 11.13 | 15.00 | -25.8% | ✅ |
| `/mm/mill` | 7.61 | 10.00 | -24.1% | ✅ |
| `/mm/transport_from_to` | 15.67 | 15.00 | +4.5% | ✅ |
| `/ov/burn` | 34.15 | 30.00 | +13.8% | ✅ |
| `/ov/temper` | 52.69 | 50.00 | +5.4% | ✅ |
| `/pm/punch_gill` | 27.75 | 30.00 | -7.5% | ✅ |
| `/pm/punch_recesses` | 23.35 | 25.00 | -6.6% | ✅ |
| `/pm/punch_ribbing` | 24.75 | 25.00 | -1.0% | ✅ |
| `/sm/sort` | 14.11 | 15.00 | -5.9% | ✅ |
| `/sm/transport` | 19.87 | 20.00 | -0.7% | ✅ |
| `/vgr/pick_up_and_transport` | 37.94 | 40.00 | -5.2% | ✅ |
| `/wt/pick_up_and_transport` | 27.45 | 30.00 | -8.5% | ✅ |

**Notable deviations:**
- `/hw/human_review`: Empirical mean (20.92s) is 30% below planned (30s). This is driven by a highly right-skewed distribution (CV=1.43) with many very short reviews (median 5.63s) and a few long ones (max 98.14s). The empirical distribution is retained as it reflects actual process behavior.
- `/mm/drill` and `/mm/mill`: Both show bimodal patterns suggesting setup vs. run-time differences. Empirical distributions are retained.

---

## 8. Outlier Flags (Retained)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but are **retained** in the fitting:

| Activity | Flagged Value (s) | Reason |
|---|---|---|
| `/ov/burn` | 218.69 | Extreme upper value; retained as genuine variability |
| `/hw/human_review` | 98.14 | Extreme upper value; retained as genuine variability |
| `/sm/sort` | 47.39 | Extreme upper value; retained as genuine variability |
| `/sm/transport` | 44.47 | Extreme upper value; retained as genuine variability |
| `/hbw/store_empty_bucket` | 9.30 | Extreme lower value; retained as genuine variability |

No data-defect removals were performed. All flagged values are kept in the simulation model.

---

## 9. Spec Validation

### 9.1 Activities Section

All 20 activities in the spec have been validated:
- ✅ All distributions have `source` set to `fit_activity_durations`
- ✅ All distributions have `n` set to the correct sample size
- ✅ All parametric fits passed the gate criteria
- ✅ All fallbacks (empirical_quantiles, triang) are justified by N < 30 or gate failure
- ✅ Failure probabilities match observed data
- ✅ `on_failure: retry` for all activities

### 9.2 Arrivals Section

The arrivals section has been validated:
- ✅ Model: `two_regime_bursts` (supported by bimodal IAT analysis)
- ✅ `burst_size`: categorical with 6 values, sourced from 14 bursts
- ✅ `intra_burst_iat`: empirical_quantiles from 24 observations
- ✅ `inter_burst_gap`: empirical_quantiles from 13 observations
- ✅ All distributions have `source` and `n` set

---

## 10. Summary

| Category | Count | Details |
|---|---|---|
| Parametric (passed gate) | 2 | `/ov/burn` (weibull_min), `/hbw/unload` (triang) |
| Empirical quantiles | 11 | N < 30 or KS rejected |
| Triangular (N < 10) | 7 | Very small samples |
| Total activities | 20 | All validated |
| Arrival parameters | 3 | All empirical (small samples) |
| Failure probabilities | 4 non-zero | Consistent with data |

**No corrections to the spec were needed.** All distributions in the activities and arrivals sections are consistent with the fitting results and pass the validation gate.

---

## 11. Limitations and Recommendations

1. **Small samples**: 7 activities have N < 10, using triangular approximations. These are variant-specific and appear infrequently.
2. **Resource heterogeneity**: `/ov/burn`, `/mm/mill`, `/sm/sort`, and `/sm/transport` show significant resource-specific differences. Consider separate fits if more data becomes available.
3. **Bimodal patterns**: `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`, and `/mm/mill` show bimodal distributions that no single parametric family can capture. Empirical quantiles are the appropriate choice.
4. **Human review variability**: `/hw/human_review` has CV=1.43, reflecting highly variable operator behavior. The empirical distribution preserves this variability.
5. **Arrival process**: Only 13 inter-burst gaps and 24 intra-burst IATs are available. The empirical quantile approach is conservative but appropriate for these small samples.
