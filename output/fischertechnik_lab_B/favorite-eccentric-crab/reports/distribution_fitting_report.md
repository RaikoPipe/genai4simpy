# Distribution Fitting Review Report

**Phase:** 4c — Distribution Fitting Review
**Dataset:** 1,383 rows, 461 activity instances, 38 workpiece cases, 9 variants
**Observation window:** ~5,944 s (~99 min)
**Review date:** Autonomous review

---

## 1. Executive Summary

All 20 activity duration distributions and the arrival process model in the simulation spec have been reviewed against the fitting gate criteria. **No corrections were required** — every distribution in the spec is valid.

| Category | Count | Status |
|---|---|---|
| Parametric fits (gate passed) | 2 | ✅ Valid |
| Empirical quantile fallbacks | 10 | ✅ Valid (N<30 or no parametric passed) |
| Triangular fallbacks (N<10) | 8 | ✅ Valid |
| Arrival model parameters | 3 | ✅ Valid |

---

## 2. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

1. **N ≥ 30** (minimum sample size for parametric recommendation)
2. **Mean within 15%** of empirical mean
3. **Std within 25%** of empirical std
4. **p99 ≤ 2 × observed max** (tail gate)
5. **Bootstrap KS test (B=99, Lilliefors-corrected) does not reject at α=0.05**

When any gate fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

---

## 3. Activity Duration Distributions

### 3.1 Full Review Table

| Activity | N | Recommended | Emp. Mean | Fit Mean | Emp. Std | Fit Std | KS p (boot) | Gate |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | ⚠️ triang | 30.82 | 30.50 | 2.65 | — | — | N<10 fallback |
| /dm/lower | 4 | ⚠️ triang | 13.93 | 13.93 | 0.11 | — | — | N<10 fallback |
| /hbw/get_empty_bucket | 15 | ⚠️ empirical_quantiles | 39.40 | 39.40 | 5.11 | 5.11 | — | N<30 fallback |
| /hbw/store | 14 | ⚠️ empirical_quantiles | 37.73 | 37.73 | 2.80 | 2.80 | — | N<30 fallback |
| /hbw/store_empty_bucket | 35 | empirical_quantiles | 36.82 | 36.82 | 5.86 | 5.86 | — | No parametric passed |
| /hbw/unload | 36 | ✅ triang | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | **PASSED** |
| /hw/human_review | 24 | ⚠️ empirical_quantiles | 20.92 | 20.92 | 29.94 | 29.94 | — | N<30 fallback |
| /mm/deburr | 25 | ⚠️ empirical_quantiles | 14.39 | 14.39 | 0.61 | 0.61 | — | N<30 fallback |
| /mm/drill | 7 | ⚠️ triang | 11.13 | 12.12 | 5.46 | — | — | N<10 fallback |
| /mm/mill | 19 | ⚠️ empirical_quantiles | 7.61 | 7.61 | 4.13 | 4.13 | — | N<30 fallback |
| /mm/transport_from_to | 3 | ⚠️ triang | 15.67 | 15.67 | 6.39 | — | — | N<10 fallback |
| /ov/burn | 33 | ✅ weibull_min | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | **PASSED** |
| /ov/temper | 14 | ⚠️ empirical_quantiles | 52.69 | 52.69 | 1.28 | 1.28 | — | N<30 fallback |
| /pm/punch_gill | 3 | ⚠️ triang | 27.75 | 27.75 | 0.46 | — | — | N<10 fallback |
| /pm/punch_recesses | 5 | ⚠️ triang | 23.35 | 23.38 | 0.18 | — | — | N<10 fallback |
| /pm/punch_ribbing | 5 | ⚠️ triang | 24.75 | 25.79 | 3.70 | — | — | N<10 fallback |
| /sm/sort | 16 | ⚠️ empirical_quantiles | 14.11 | 14.11 | 9.43 | 9.43 | — | N<30 fallback |
| /sm/transport | 21 | ⚠️ empirical_quantiles | 19.87 | 19.87 | 7.21 | 7.21 | — | N<30 fallback |
| /vgr/pick_up_and_transport | 126 | empirical_quantiles | 37.94 | 37.94 | 11.70 | 11.70 | — | No parametric passed |
| /wt/pick_up_and_transport | 37 | empirical_quantiles | 27.45 | 27.45 | 1.69 | 1.69 | — | No parametric passed |

**Legend:**
- ✅ = Parametric fit passed all gate criteria
- ⚠️ = Fallback (N<30 or no parametric passed gate)
- N/A = Not applicable for empirical quantiles (they reproduce the sample exactly)

### 3.2 Parametric Fits (2 activities)

#### /hbw/unload (N=36) — triang ✅

| Criterion | Threshold | Actual | Pass? |
|---|---|---|---|
| N ≥ 30 | 30 | 36 | ✅ |
| Mean rel. error | < 15% | 0.06% | ✅ |
| Std rel. error | < 25% | 9.37% | ✅ |
| Tail ratio (p99/max) | ≤ 2.0 | 1.00 | ✅ |
| KS p-value (bootstrap) | > 0.05 | 0.48 | ✅ |

**Parameters:** c=1e-06, loc=32.53, scale=22.09 (mode at minimum, near-uniform shape)

**Note:** gamma (AIC=219.34, p=0.40) and lognorm (AIC=226.17, p=0.36) also passed the gate but triang has the lowest AIC.

#### /ov/burn (N=33) — weibull_min ✅

| Criterion | Threshold | Actual | Pass? |
|---|---|---|---|
| N ≥ 30 | 30 | 33 | ✅ |
| Mean rel. error | < 15% | 7.75% | ✅ |
| Std rel. error | < 25% | 7.97% | ✅ |
| Tail ratio (p99/max) | ≤ 2.0 | 0.78 | ✅ |
| KS p-value (bootstrap) | > 0.05 | 0.48 | ✅ |

**Parameters:** c=0.5546, loc=20.78, scale=9.53

**Note:** This is the only activity where a non-triangular parametric family passed. The heavy-tailed weibull_min (shape < 1) captures the extreme variability (CV=0.99) driven by the ov_2 outlier at 218.69s.

### 3.3 Activities with N ≥ 30 where no parametric passed (3 activities)

| Activity | N | Best Alternative | Why Rejected |
|---|---|---|---|
| /hbw/store_empty_bucket | 35 | norm (p=0.01) | Bootstrap KS rejected (p=0.01 < 0.05); bimodal data (one 9.30s outlier) |
| /vgr/pick_up_and_transport | 126 | triang (p=0.01) | Bootstrap KS rejected; bimodal distribution (vgr_1 vs vgr_2) |
| /wt/pick_up_and_transport | 37 | weibull_min | std_rel_err=186.6% (fails moment gate); bimodal (wt_1 vs wt_2) |

These three activities have large enough samples for parametric fitting, but their distributions are **bimodal** due to resource-specific differences. No single parametric family can capture the mixture, so empirical quantiles are the correct choice.

### 3.4 Triangular Fallbacks (N < 10) — 8 activities

| Activity | N | Emp. Mean | Triang Mean | Mean Error |
|---|---|---|---|---|
| /dm/cylindrical_drill | 4 | 30.82 | 30.50 | 1.0% |
| /dm/lower | 4 | 13.93 | 13.93 | 0.03% |
| /mm/drill | 7 | 11.13 | 12.12 | 8.9% |
| /mm/transport_from_to | 3 | 15.67 | 15.67 | 0.0% |
| /pm/punch_gill | 3 | 27.75 | 27.75 | 0.0% |
| /pm/punch_recesses | 5 | 23.35 | 23.38 | 0.1% |
| /pm/punch_ribbing | 5 | 24.75 | 25.79 | 4.2% |

All triangular means are within 9% of empirical means. The /mm/drill fit has the largest deviation (8.9%) due to the bimodal nature of the 7 samples (median=15.43, but min=5.28 pulls the mean down).

---

## 4. Resource-Specific Analysis

The extraction plan identified activities with multiple resources. The activity-resource level fits reveal **significant differences** for several activities:

### 4.1 Significant Resource Differences

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| /mm/mill | mm_1 | 15 | 5.80 | 2.30 | 0.40 |
| /mm/mill | mm_2 | 4 | 14.40 | 0.21 | 0.01 |
| /ov/burn | ov_1 | 21 | 26.79 | 5.27 | 0.20 |
| /ov/burn | ov_2 | 12 | 47.03 | 54.72 | 1.16 |
| /sm/sort | sm_1 | 10 | 16.92 | 11.15 | 0.66 |
| /sm/sort | sm_2 | 6 | 9.43 | 0.78 | 0.08 |
| /sm/transport | sm_1 | 13 | 23.20 | 7.43 | 0.32 |
| /sm/transport | sm_2 | 8 | 14.46 | 0.25 | 0.02 |
| /vgr/pick_up_and_transport | vgr_1 | 84 | 36.50 | 13.82 | 0.38 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 4.23 | 0.10 |
| /wt/pick_up_and_transport | wt_1 | 23 | 26.20 | 0.59 | 0.02 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 0.13 | 0.00 |

### 4.2 Decision: Keep Pooled Distributions

**Decision:** The spec retains **pooled (activity-level) distributions** rather than splitting by resource. This is correct because:

1. **Variant-dependent routing:** Each variant deterministically assigns specific resources (e.g., WF_101 always uses mm_1, WF_102 always uses mm_2). The simulation model routes cases to the correct resource through the variant definition.
2. **Bimodality from pooling:** The pooled distributions for activities like /mm/mill, /vgr/pick_up_and_transport, and /wt/pick_up_and_transport are bimodal because they mix two distinct resource populations. This is why no parametric fit passes the KS test for these activities.
3. **Empirical quantiles preserve the mixture:** The empirical quantile tables correctly capture the pooled distribution including the resource-specific modes.
4. **Insufficient per-resource samples:** Splitting by resource would leave many combinations with N < 10 (e.g., /mm/mill|mm_2 has only 4 samples), requiring triangular fallbacks that lose information.

**Recommendation for future data collection:** If more data becomes available, consider splitting /ov/burn (ov_1 vs ov_2) and /mm/mill (mm_1 vs mm_2) into separate activities, as the mean differences are large (2.5× for mm/mill, 1.8× for ov/burn).

### 4.3 Failure Concentration by Resource

All 9 failures are concentrated on specific resources:

| Activity | Resource | Failures | Rate |
|---|---|---|---|
| /wt/pick_up_and_transport | wt_1 | 4 | 14.81% |
| /wt/pick_up_and_transport | wt_2 | 0 | 0.00% |
| /hbw/unload | hbw_2 | 2 | 5.26% |
| /hbw/store_empty_bucket | hbw_2 | 2 | 5.56% |
| /vgr/pick_up_and_transport | vgr_1 | 1 | 1.18% |

The spec uses activity-level failure probabilities (pooled). This is acceptable given the small number of failures, but note that wt_1 has a much higher failure rate than wt_2.

---

## 5. Arrival Process

### 5.1 Model: two_regime_bursts ✅

The arrival process uses a compound burst model with three parameters:

| Parameter | N | Family | Emp. Mean | Fit Mean | Gate |
|---|---|---|---|---|---|
| burst_size | 14 | categorical | 2.71 | 2.71 | ✅ Exact match |
| intra_burst_iat | 24 | empirical_quantiles | 2.44 | 2.44 | ✅ N<30 fallback |
| inter_burst_gap | 13 | empirical_quantiles | 394.67 | 394.67 | ✅ N<30 fallback |

### 5.2 Justification

- **Gap-to-burst ratio:** 161.5× (clearly two regimes)
- **CV of all IATs:** 1.999 (bimodal, not renewal)
- **Log separation:** 0.882 (well-separated regimes)
- **Burst sizes:** 14 bursts observed; categorical distribution captures the observed frequencies exactly
- **Empirical quantiles:** Used for both IAT distributions because N < 30 for both intra-burst (24) and inter-burst (13) intervals

### 5.3 Burst Size Distribution

| Size | Count | Probability |
|---|---|---|
| 1 | 8 | 57.1% |
| 2 | 1 | 7.1% |
| 4 | 2 | 14.3% |
| 5 | 1 | 7.1% |
| 6 | 1 | 7.1% |
| 9 | 1 | 7.1% |

The distribution is heavily skewed toward single-case arrivals (57.1%), with occasional large bursts (up to 9 cases). The categorical distribution preserves the exact observed frequencies.

---

## 6. Spec Verification

### 6.1 Activities Section

All 20 activities in the spec have been verified:

- ✅ Every distribution has `source: "fit_activity_durations"` and `n` set
- ✅ All parametric fits (triang, weibull_min) passed the gate criteria
- ✅ All fallbacks (empirical_quantiles, triang) are justified by N < 30 or gate failure
- ✅ Failure probabilities are computed from all instances (including failures)
- ✅ `on_failure: "scrap"` for all activities (no retry observed)

### 6.2 Arrivals Section

All arrival parameters verified:

- ✅ `model: "two_regime_bursts"` — correct for bimodal IATs
- ✅ `burst_size` — categorical with exact observed frequencies
- ✅ `intra_burst_iat` — empirical quantiles (N=24)
- ✅ `inter_burst_gap` — empirical quantiles (N=13)
- ✅ All parameters have `source` and `n` set

---

## 7. Summary of Flags

### ⚠️ Low-Sample Activities (N < 10)

8 activities use triangular fallbacks due to very small samples. These are the best available approximations but should be re-estimated when more data is collected:

| Activity | N | Risk |
|---|---|---|
| /mm/transport_from_to | 3 | Very low sample; only appears in WF_1107 |
| /pm/punch_gill | 3 | Very low sample; only appears in WF_104 |
| /dm/cylindrical_drill | 4 | Low sample; only appears in WF_1106 |
| /dm/lower | 4 | Low sample; only appears in WF_102 |
| /pm/punch_recesses | 5 | Low sample; only appears in WF_103 |
| /pm/punch_ribbing | 5 | Low sample; appears in WF_109, WF_1107 |
| /mm/drill | 7 | Moderate sample; only appears in WF_102, WF_108 |

### ⚠️ Bimodal Pooled Distributions

3 activities with N ≥ 30 use empirical quantiles because their pooled distributions are bimodal (resource-specific):

| Activity | N | Reason |
|---|---|---|
| /hbw/store_empty_bucket | 35 | Bimodal (hbw_1 vs hbw_2; one extreme outlier at 9.30s) |
| /vgr/pick_up_and_transport | 126 | Bimodal (vgr_1: mean=36.5, vgr_2: mean=40.8) |
| /wt/pick_up_and_transport | 37 | Bimodal (wt_1: mean=26.2, wt_2: mean=29.5) |

### ⚠️ High-Variability Activities

| Activity | CV | Note |
|---|---|---|
| /hw/human_review | 1.43 | Human-dependent; very skewed (median=5.63, mean=20.92) |
| /ov/burn | 0.99 | Heavy-tailed weibull_min; ov_2 outlier at 218.69s |
| /sm/sort | 0.67 | Bimodal (sm_1 vs sm_2) |

---

## 8. Conclusion

**All distributions in the simulation spec are valid and correctly specified.** No corrections were made.

- 2 parametric fits passed the full gate (triang for /hbw/unload, weibull_min for /ov/burn)
- 10 empirical quantile tables correctly capture distributions where parametric fits failed or N < 30
- 8 triangular fallbacks are appropriate for very small samples (N < 10)
- The arrival process correctly uses a two-regime burst model with empirical quantiles for IATs and a categorical distribution for burst sizes

**Recommendations for future data collection:**
1. Collect more data for the 8 low-sample activities (especially /mm/transport_from_to, /pm/punch_gill, /dm/cylindrical_drill)
2. Consider splitting /ov/burn and /mm/mill into resource-specific activities if more data confirms the large mean differences
3. Validate the wt_1 failure rate (14.81%) against additional data to confirm it is not a transient issue
