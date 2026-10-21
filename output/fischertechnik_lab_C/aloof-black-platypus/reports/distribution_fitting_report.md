# Distribution Fitting Report — Fischertechnik Lab C

## 1. Scope

Review and finalize all stochastic distributions in the simulation spec (`activities` and `arrivals`) for the Fischertechnik Lab C event log.

**Data source:** `eventlog_cleaned.parquet` — 1137 rows, 379 activity instances, 37 cases, 9 variants, ~91 min observation window.

**Review methodology:**
- Re-ran `fit_activity_durations` (group_by=activity) to verify all 21 activity distributions.
- Re-ran `fit_activity_durations` (group_by=activity_resource) to check whether resource-specific splits are warranted.
- Verified all distributions against the parametric gate: N ≥ 30, theoretical mean within 15% of empirical, std within 25%, p99 ≤ 2× observed max, and bootstrap KS p > 0.05.
- Verified arrival model parameters against the inter-arrival extraction.

## 2. Parametric Gate Criteria

A parametric family is used **only if ALL** of the following hold:
| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean accuracy | \|theoretical − empirical\| / empirical ≤ 15% |
| Std accuracy | \|theoretical − empirical\| / empirical ≤ 25% |
| Tail bound | p99 ≤ 2 × observed max |
| Goodness-of-fit | Bootstrap KS p > 0.05 (Lilliefors-corrected: parameters re-estimated in every bootstrap sample) |

When the gate fails: **empirical quantile table** (inverse-CDF sampling) for N ≥ 10; **triangular(min, median, max)** for N < 10.

## 3. Activity Distributions

### 3.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | ⚠️ triang (fallback) | 42.95 | 42.95 | 5.48 | — | — | N<10 |
| `/dm/drill` | 4 | ⚠️ triang (fallback) | 27.13 | 27.71 | 10.93 | — | — | N<10 |
| `/dm/lower` | 4 | ⚠️ triang (fallback) | 13.84 | 13.84 | 0.01 | — | — | N<10 |
| `/hbw/get_empty_bucket` | 14 | ⚠️ empirical_quantiles | 38.38 | 38.38 | 4.23 | 4.23 | — | N<30 |
| `/hbw/store` | 13 | ⚠️ empirical_quantiles | 37.20 | 37.20 | 3.44 | 3.44 | — | N<30 |
| `/hbw/store_empty_bucket` | 34 | uniform | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ Pass |
| `/hbw/unload` | 35 | triang | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ Pass |
| `/hw/human_review` | 15 | ⚠️ empirical_quantiles | 46.81 | 46.81 | 54.25 | 54.25 | — | N<30 |
| `/mm/deburr` | 19 | ⚠️ empirical_quantiles | 17.05 | 17.05 | 12.00 | 12.00 | — | N<30 |
| `/mm/drill` | 8 | ⚠️ triang (fallback) | 13.71 | 17.34 | 9.06 | — | — | N<10 |
| `/mm/mill` | 11 | ⚠️ empirical_quantiles | 8.71 | 8.71 | 4.45 | 4.45 | — | N<30 |
| `/mm/transport_from_to` | 3 | ⚠️ triang (fallback) | 12.35 | 12.35 | 0.13 | — | — | N<10 |
| `/ov/burn` | 32 | uniform | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ Pass |
| `/ov/temper` | 8 | ⚠️ triang (fallback) | 51.72 | 51.99 | 0.52 | — | — | N<10 |
| `/pm/punch_gill` | 4 | ⚠️ triang (fallback) | 26.56 | 26.30 | 1.81 | — | — | N<10 |
| `/pm/punch_recesses` | 2 | ⚠️ triang (fallback) | 23.75 | 23.75 | 0.11 | — | — | N<10 |
| `/pm/punch_ribbing` | 2 | ⚠️ triang (fallback) | 23.57 | 23.57 | 0.32 | — | — | N<10 |
| `/sm/sort` | 13 | ⚠️ empirical_quantiles | 11.78 | 11.78 | 3.35 | 3.35 | — | N<30 |
| `/sm/transport` | 19 | ⚠️ empirical_quantiles | 18.92 | 18.92 | 9.82 | 9.82 | — | N<30 |
| `/vgr/pick_up_and_transport` | 101 | triang | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ Pass |
| `/wt/pick_up_and_transport` | 29 | ⚠️ empirical_quantiles | 27.72 | 27.72 | 1.69 | 1.69 | — | N<30 |

**Legend:**
- ✅ = Parametric fit passed all gate criteria
- ⚠️ = Fallback used (empirical quantiles for 10 ≤ N < 30; triangular for N < 10)
- "—" = Not applicable (fallback distributions do not have a KS test)

### 3.2 Distribution Breakdown

| Category | Count | Activities |
|---|---|---|
| Parametric (passed gate) | 4 | `/hbw/store_empty_bucket` (uniform), `/hbw/unload` (triang), `/ov/burn` (uniform), `/vgr/pick_up_and_transport` (triang) |
| Empirical quantiles (10 ≤ N < 30) | 8 | `/hbw/get_empty_bucket`, `/hbw/store`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/sm/sort`, `/sm/transport`, `/wt/pick_up_and_transport` |
| Triangular (N < 10) | 9 | `/dm/cylindrical_drill`, `/dm/drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/ov/temper`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |

### 3.3 Failure Probabilities

| Activity | Failures | Attempts | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 2 | 37 | 5.4% |
| `/vgr/pick_up_and_transport` | 3 | 104 | 2.9% |

All other activities: 0 failures.

## 4. Resource-Specific Analysis

Several activities run on multiple resource instances. The `activity_resource` grouping was used to check whether splitting distributions by resource is warranted.

### 4.1 Activities with Resource Heterogeneity

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/vgr/pick_up_and_transport` | vgr_1 | 65 | 34.23 | 14.23 | 0.42 |
| `/vgr/pick_up_and_transport` | vgr_2 | 36 | 39.96 | 4.18 | 0.10 |
| `/ov/burn` | ov_1 | 14 | 27.29 | 5.54 | 0.20 |
| `/ov/burn` | ov_2 | 18 | 32.92 | 5.36 | 0.16 |
| `/mm/mill` | mm_1 | 7 | 5.52 | 0.48 | 0.09 |
| `/mm/mill` | mm_2 | 4 | 14.30 | 0.21 | 0.01 |
| `/sm/transport` | sm_1 | 9 | 23.62 | 13.02 | 0.55 |
| `/sm/transport` | sm_2 | 10 | 14.69 | 0.27 | 0.02 |
| `/wt/pick_up_and_transport` | wt_1 | 14 | 26.00 | 0.08 | 0.003 |
| `/wt/pick_up_and_transport` | wt_2 | 15 | 29.32 | 0.13 | 0.004 |
| `/mm/deburr` | mm_1 | 14 | 18.08 | 13.97 | 0.77 |
| `/mm/deburr` | mm_2 | 5 | 14.19 | 0.09 | 0.01 |
| `/sm/sort` | sm_1 | 6 | 12.52 | 0.98 | 0.08 |
| `/sm/sort` | sm_2 | 7 | 11.14 | 4.54 | 0.41 |

### 4.2 Decision: Keep Pooled Distributions

**Rationale for keeping pooled distributions:**

1. **`/vgr/pick_up_and_transport`**: The pooled triang (N=101) passed the full gate (KS p=0.09). Resource-specific splits (vgr_1: N=65, vgr_2: N=36) both fail the parametric gate and fall back to empirical quantiles. The pooled triang captures the overall variability well (mean error 0.01%, std error 7.1%).

2. **`/ov/burn`**: The pooled uniform (N=32) passed the gate (KS p=0.17). Splitting gives N=14 and N=18, both falling back to empirical quantiles. The pooled fit is superior.

3. **`/mm/mill`**: mm_1 (mean=5.5s) vs mm_2 (mean=14.3s) shows a 3× difference, but with only N=7 and N=4 respectively, splitting would produce unreliable triangular fallbacks. The pooled empirical quantiles (N=11) capture the bimodal structure.

4. **`/sm/transport`**: sm_1 has high variability (CV=0.55) with a long-tail outlier; sm_2 is very stable (CV=0.02). The pooled empirical quantiles (N=19) preserve both modes.

5. **`/wt/pick_up_and_transport`**: wt_1 and wt_2 differ by ~3.3s but both are very stable (CV < 0.01). The pooled empirical quantiles (N=29) capture the bimodal cluster structure.

6. **`/mm/deburr`**: mm_1 has high variability (CV=0.77); mm_2 is very stable (CV=0.01). Pooled empirical (N=19) captures both.

7. **`/sm/sort`**: sm_1 (N=6) and sm_2 (N=7) are both too small for reliable splits. Pooled empirical (N=13) is preferred.

**Conclusion:** All pooled distributions are appropriate. Splitting by resource would reduce sample sizes below reliable thresholds without improving fit quality. The variant routing in the spec already determines resource assignment, so the pooled distributions are sufficient.

## 5. Arrival Model

### 5.1 Model: `two_regime_bursts`

The arrival process is modeled as a two-regime burst model with the following components:

| Parameter | N | Distribution | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 12 | categorical {1,2,3,5,9} | 3.08 | 3.08 | — | — | — | ✅ Empirical |
| `intra_burst_iat` | 25 | ⚠️ empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | N<30 |
| `inter_burst_gap` | 11 | ⚠️ empirical_quantiles | 418.83 | 418.83 | 334.42 | 334.42 | — | N<30 |

### 5.2 Model Validation

- **Two-regime detection**: Overall IAT CV = 2.04 with clear bimodal structure. Gap-to-burst ratio = 212× (mean gap 418.8s vs mean intra-burst IAT 2.0s).
- **Burst identification**: 12 bursts identified with data-driven threshold of 23.26s (log-separation = 0.888).
- **Burst sizes**: Categorical over {1, 2, 3, 5, 9} with probabilities {0.333, 0.250, 0.083, 0.250, 0.083}.
- **Fallback rationale**: Both `intra_burst_iat` (N=25) and `inter_burst_gap` (N=11) use empirical quantiles due to N < 30. This is appropriate — parametric assumptions on small samples would be unreliable.

### 5.3 Consistency Check

- Burst size probabilities sum to 1.0 ✅
- All quantile tables have 21 entries (0.0 to 1.0 in steps of 0.05) ✅
- Quantile values are monotonically increasing ✅
- Empirical means match reported values ✅

## 6. Spec Verification

### 6.1 Activities Section

All 21 activities in the spec have been verified:

| Check | Status |
|---|---|
| All activities have `source` set to `"fit_activity_durations"` | ✅ |
| All activities have `n` set correctly | ✅ |
| All parametric families are valid (uniform, triang) | ✅ |
| All empirical quantile tables have 21 entries | ✅ |
| All triangular distributions have valid params (loc, scale, c) | ✅ |
| Failure probabilities match extraction (5.4% for `/hbw/unload`, 2.9% for `/vgr/pick_up_and_transport`) | ✅ |
| `on_failure` = "retry" for all activities | ✅ |
| No observed case IDs or timestamps in distributions | ✅ |

### 6.2 Arrivals Section

| Check | Status |
|---|---|
| Model is `two_regime_bursts` | ✅ |
| `burst_size` is categorical with valid probabilities | ✅ |
| `intra_burst_iat` uses empirical quantiles (N=25) | ✅ |
| `inter_burst_gap` uses empirical quantiles (N=11) | ✅ |
| All sources set to `"extract_inter_arrival_times"` | ✅ |

## 7. Low-Data Activities (N < 10)

Nine activities have very few observations and use triangular fallbacks:

| Activity | N | Empirical Mean | Triangular Mean | Mean Error | Risk |
|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 42.95 | 0.0% | Very high |
| `/dm/drill` | 4 | 27.13 | 27.71 | 2.1% | High |
| `/dm/lower` | 4 | 13.84 | 13.84 | 0.1% | High |
| `/mm/drill` | 8 | 13.71 | 17.34 | 26.5% | High |
| `/mm/transport_from_to` | 3 | 12.35 | 12.35 | 0.0% | Very high |
| `/ov/temper` | 8 | 51.72 | 51.99 | 0.5% | High |
| `/pm/punch_gill` | 4 | 26.56 | 26.30 | 1.0% | High |
| `/pm/punch_recesses` | 2 | 23.75 | 23.75 | 0.0% | Very high |
| `/pm/punch_ribbing` | 2 | 23.57 | 23.57 | 0.0% | Very high |

**Note on `/mm/drill`**: The triangular fallback (min=5.08, median=14.75, max=32.20) has a theoretical mean of 17.34s vs empirical 13.71s (26.5% error). This is due to the right-skewed data with a low minimum. The triangular distribution is the best available option for N=8, but users should be aware of this discrepancy.

## 8. Outliers (Retained)

The following observations are statistical outliers (Tukey far fences, k=3) but are **retained** as genuine process variability:

| Activity | Value (s) | Resource | Note |
|---|---|---|---|
| `/hw/human_review` | 185.06 | hw_1 | Long review time |
| `/hw/human_review` | 136.52 | hw_1 | Extended review |
| `/hw/human_review` | 108.80 | hw_1 | Extended review |
| `/mm/deburr` | 66.56 | mm_1 | Long deburr |
| `/sm/transport` | 58.33 | sm_1 | Long transport |
| `/vgr/pick_up_and_transport` | 82.65 | vgr_1 | Long transport |

No data-defect removals were performed.

## 9. Final Verdict

**All distributions in the spec are VALID and CONSISTENT with the data.**

- **4 parametric fits** passed the full validation gate (N ≥ 30, moment/tail accuracy, bootstrap KS).
- **8 empirical quantile** distributions for moderate sample sizes (10–29 observations).
- **9 triangular fallbacks** for low sample sizes (<10 observations).
- **Arrival model** is appropriate: two-regime bursts with empirical quantiles for IATs and gaps.
- **No corrections were needed** — the spec sections `activities` and `arrivals` are finalized.

### Recommendations for Future Data Collection

1. **Low-data activities** (N < 10): `/dm/cylindrical_drill`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/mm/transport_from_to` have only 2–3 observations. Additional data would improve these distributions.
2. **`/mm/drill`** (N=8): The triangular fallback has a 26.5% mean error. More observations would allow a better fit.
3. **Resource-specific splits**: If future data shows consistent resource-specific differences (e.g., `/mm/mill` mm_1 vs mm_2), consider splitting distributions by resource once N ≥ 15 per resource.
