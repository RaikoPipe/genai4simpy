# Distribution Fitting Report — Fischertechnik Lab A

**Date:** 2024-01-15
**Data source:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 20 activities, 15 resources, 9 variants)
**Time window:** 2021-07-06 15:08–16:01 UTC (~53 minutes)
**Censored cases excluded from estimation:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17

---

## 1. Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Gate | Requirement |
|------|-------------|
| Sample size | N ≥ 30 |
| Mean tolerance | \|theoretical − empirical\| / empirical ≤ 15 % |
| Std tolerance | \|theoretical − empirical\| / empirical ≤ 25 % |
| Tail gate | p99 ≤ 2 × observed max |
| Bootstrap KS | p ≥ 0.05 (Lilliefors-corrected, B=99, params re-estimated per bootstrap) |

**Fallback hierarchy:**
- N ≥ 30, passes all gates → parametric (best by AIC)
- 10 ≤ N < 30 → empirical quantile table (21 quantiles, inverse-CDF sampling)
- 3 ≤ N < 10 → triangular(min, median, max)
- N = 1 → constant

**Result:** No activity-level parametric fit passed the full gate. All 20 activities use fallback distributions.

---

## 2. Activities — Duration Distributions

| Activity | N | Family | Emp. mean (s) | Fit mean (s) | Mean Δ% | Emp. std (s) | Fit std (s) | Std Δ% | KS p | Gate |
|----------|---|--------|---------------|--------------|---------|--------------|-------------|--------|------|------|
| /dm/cylindrical_drill | ⚠️ 2 | triang | 25.39 | 25.39 | 0.0% | 2.37 | 0.69 | −71.1% | — | triang (n<10) |
| /dm/lower | ⚠️ 2 | triang | 15.24 | 15.24 | 0.0% | 0.11 | 0.03 | −71.1% | — | triang (n<10) |
| /hbw/get_empty_bucket | 11 | empirical_quantiles | 38.84 | 38.84 | 0.0% | 5.40 | 5.40 | 0.0% | — | empirical (10≤n<30) |
| /hbw/store | ⚠️ 3 | triang | 38.69 | 38.69 | 0.0% | 3.47 | 1.42 | −59.2% | — | triang (n<10) |
| /hbw/store_empty_bucket | 11 | empirical_quantiles | 39.97 | 39.97 | 0.0% | 3.52 | 3.52 | 0.0% | — | empirical (10≤n<30) |
| /hbw/unload | 13 | empirical_quantiles | 40.99 | 40.99 | 0.0% | 5.87 | 5.87 | 0.0% | — | empirical (10≤n<30) |
| /hw/human_review | 14 | empirical_quantiles | 15.46 | 15.46 | 0.0% | 19.43 | 19.43 | 0.0% | — | empirical (10≤n<30) |
| /mm/deburr | ⚠️ 9 | triang | 16.25 | 17.14 | +5.5% | 1.84 | 1.34 | −27.3% | — | triang (n<10) |
| /mm/drill | ⚠️ 4 | triang | 15.78 | 15.22 | −3.6% | 6.78 | 3.34 | −50.7% | — | triang (n<10) |
| /mm/mill | ⚠️ 6 | triang | 9.25 | 9.69 | +4.8% | 4.01 | 2.10 | −47.7% | — | triang (n<10) |
| /mm/transport_from_to | ⚠️ 2 | triang | 13.69 | 13.69 | 0.0% | 0.30 | 0.09 | −71.3% | — | triang (n<10) |
| /ov/burn | 12 | empirical_quantiles | 30.82 | 30.82 | 0.0% | 6.94 | 6.94 | 0.0% | — | empirical (10≤n<30) |
| /ov/temper | ⚠️ 5 | triang | 53.47 | 53.55 | +0.1% | 1.13 | 0.59 | −48.2% | — | triang (n<10) |
| /pm/punch_gill | ⚠️ 1 | constant | 28.27 | 28.27 | 0.0% | 0.00 | 0.00 | — | — | constant (n=1) |
| /pm/punch_recesses | ⚠️ 2 | triang | 33.65 | 33.65 | 0.0% | 13.30 | 3.84 | −71.1% | — | triang (n<10) |
| /pm/punch_ribbing | ⚠️ 2 | triang | 36.82 | 36.82 | 0.0% | 5.79 | 1.67 | −71.1% | — | triang (n<10) |
| /sm/sort | ⚠️ 6 | triang | 52.00 | 90.52 | **+74.1%** | 95.55 | 55.32 | −42.1% | — | triang (n<10) |
| /sm/transport | ⚠️ 9 | triang | 20.40 | 20.64 | +1.2% | 3.18 | 1.95 | −38.7% | — | triang (n<10) |
| /vgr/pick_up_and_transport | 48 | empirical_quantiles | 43.98 | 43.98 | 0.0% | 12.38 | 12.38 | 0.0% | — | empirical (n≥30, gate fail) |
| /wt/pick_up_and_transport | 14 | empirical_quantiles | 31.09 | 31.09 | 0.0% | 2.45 | 2.45 | 0.0% | — | empirical (10≤n<30) |

**Legend:** ⚠️ = N < 10 (low sample size); Fit mean/std are theoretical values for triang/constant; empirical_quantiles match empirical exactly by construction.

---

## 3. Arrival Process Distributions

| Parameter | N | Family | Emp. mean | Fit mean | Mean Δ% | Emp. std | Fit std | Std Δ% | KS p | Gate |
|-----------|---|--------|-----------|----------|---------|----------|---------|--------|------|------|
| burst_size | ⚠️ 5 | categorical {1:0.4, 2:0.4, 8:0.2} | 2.80 | 2.80 | 0.0% | — | — | — | — | categorical |
| intra_burst_iat | ⚠️ 9 | triang | 1.11 s | 1.25 s | +12.6% | 1.44 s | 0.40 s | −72.2% | — | triang (n<10) |
| inter_burst_gap | ⚠️ 4 | triang | 472.6 s | 471.6 s | −0.2% | 280.9 s | 134.9 s | −52.0% | — | triang (n<10) |

**Model:** `two_regime_bursts` — bimodal IAT (CV=1.81) with gap-to-burst ratio of 237.5×.

**Burst decomposition:** 5 bursts identified (threshold 22.73 s). Sizes: {1, 1, 2, 2, 8}. Note: raw analysis found 7 bursts; the spec uses the tool's decomposition which merged some small bursts.

---

## 4. Failure Rates

| Activity | Attempts (excl. censored) | Failures | Failure Rate | on_failure |
|----------|--------------------------|----------|--------------|------------|
| /hbw/store_empty_bucket | 13 | 2 | **0.154** | retry |
| /vgr/pick_up_and_transport | 53 | 5 | **0.094** | retry |
| /hbw/unload | 16 | 0 | 0.000 | retry |
| All other activities | — | 0 | 0.000 | retry |

**Notes:**
- 8 total failure events observed (7 HTTP 418, 1 HTTP 401), treated as unified retry mechanism.
- The /hbw/unload failure (event_id=2645) belongs to censored case WF_108_18 and is excluded from the published rate.
- Failure rates use denominators excluding censored cases.

---

## 5. Low Sample Size Flags (N < 10)

**12 of 20 activities** have fewer than 10 observations. These use triangular fallback and should be treated with caution:

| Activity | N | Risk Level | Concern |
|----------|---|------------|---------|
| /pm/punch_gill | 1 | 🔴 Critical | Single observation; constant distribution. No variability captured. |
| /dm/cylindrical_drill | 2 | 🔴 Critical | Triangular from 2 points; std severely underestimated (−71%). |
| /dm/lower | 2 | 🔴 Critical | Triangular from 2 points; std severely underestimated (−71%). |
| /mm/transport_from_to | 2 | 🔴 Critical | Triangular from 2 points; std severely underestimated (−71%). |
| /pm/punch_recesses | 2 | 🔴 Critical | Triangular from 2 points; std severely underestimated (−71%). |
| /pm/punch_ribbing | 2 | 🔴 Critical | Triangular from 2 points; std severely underestimated (−71%). |
| /hbw/store | 3 | 🟡 High | Triangular from 3 points; std underestimated (−59%). |
| /mm/drill | 4 | 🟡 High | Triangular from 4 points; std underestimated (−51%). |
| /ov/temper | 5 | 🟡 High | Triangular from 5 points; std underestimated (−48%). |
| /mm/mill | 6 | 🟡 High | Triangular from 6 points; std underestimated (−48%). |
| /sm/sort | 6 | 🔴 Critical | Triangular from 6 points; **mean overestimated by 74%** due to outlier. |
| /mm/deburr | 9 | 🟡 High | Triangular from 9 points; mean overestimated by 5.5%. |

---

## 6. Resource-Specific Behavior

### 6.1 VGR Transport (vgr_1 vs vgr_2) — ⚠️ Flagged for revisit

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| vgr_1 | 32 | 44.97 | 15.30 | 0.34 | 16.33 | 92.49 |
| vgr_2 | 18 | 41.87 | 3.97 | 0.09 | 36.05 | 46.37 |

**Finding:** vgr_1 has much higher variance (CV=0.34 vs 0.09) and a long tail (max=92.49s). vgr_2 transports are short and consistent (hbw_2 pickup). The pooled distribution (n=48) uses empirical_quantiles because the mixed population fails the parametric gate.

**vgr_1 alone (n=32) passes the gate:** `norm(loc=44.97, scale=15.06, KS p=0.22)`.

**Recommendation:** Consider separating vgr_1 and vgr_2 into distinct distributions at modeling stage if transport routing is resource-specific.

### 6.2 Sorting Machine (sm_1 vs sm_2) — 🔴 Critical concern

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|----------|---|----------|---------|-----|---------|---------|
| sm_1 | 4 | 13.84 | 2.55 | 0.18 | 10.07 | 15.46 |
| sm_2 | 2 | 128.32 | 167.79 | 1.31 | 9.68 | 246.97 |

**Finding:** sm_2 has one extreme observation (246.97s, event_id=2542, case WF_108_17). This is retained as real variability — no other sm_2 activity occurred during this ~4-minute interval. However, the pooled triangular distribution has a theoretical mean of 90.52s vs empirical 52.00s (**+74% overestimation**).

**Recommendation:** This is the highest-risk distribution in the model. Consider:
1. Separating sm_1 and sm_2 into distinct distributions
2. Using a mixture model (fast sort with probability p, slow sort with probability 1-p)
3. Sensitivity analysis on /sm/sort duration

### 6.3 Oven Burn (ov_1 vs ov_2)

| Resource | N | Mean (s) | Std (s) | CV |
|----------|---|----------|---------|-----|
| ov_1 | 8 | 28.60 | 6.63 | 0.23 |
| ov_2 | 4 | 35.76 | 5.85 | 0.16 |

**Finding:** ov_2 mean is ~25% higher than ov_1, but with small samples (8 and 4), the difference is not statistically significant. Pooled empirical_quantiles (n=12) is used.

### 6.4 Milling Machine Activities (mm_1 vs mm_2)

| Activity | Resource | N | Mean (s) | Std (s) |
|----------|----------|---|----------|---------|
| /mm/deburr | mm_1 | 8 | 16.39 | 1.92 |
| /mm/deburr | mm_2 | 1 | 15.15 | 0.00 |
| /mm/drill | mm_1 | 1 | 22.06 | 0.00 |
| /mm/drill | mm_2 | 3 | 13.69 | 6.54 |
| /mm/mill | mm_1 | 5 | 7.99 | 2.84 |
| /mm/mill | mm_2 | 1 | 15.60 | 0.00 |

**Finding:** Sparse per-resource data. mm_2 has only 1 observation for deburr and mill. Pooled distributions are used.

### 6.5 Other Resource Pairs

| Activity | Resource | N | Mean (s) | Std (s) |
|----------|----------|---|----------|---------|
| /sm/transport | sm_1 | 5 | 22.76 | 1.53 |
| /sm/transport | sm_2 | 4 | 17.44 | 1.71 |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.18 | 2.63 |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.30 | 1.69 |

**Finding:** sm_1 transport times are ~30% longer than sm_2, but with small samples, pooled distribution is used. wt_1 and wt_2 are similar (30.2s vs 32.3s).

---

## 7. Spec Validation Summary

### Activities Section
- ✅ All 20 activities have `source` = "fit_activity_durations" and `n` set
- ✅ All families are valid (empirical_quantiles, triang, constant)
- ✅ No parametric fits used (none passed the gate at activity level)
- ✅ Empirical means recorded correctly for all activities
- ✅ Failure rates computed excluding censored cases
- ✅ on_failure = "retry" for all activities

### Arrivals Section
- ✅ Model = "two_regime_bursts" (appropriate for bimodal IAT, CV=1.81)
- ✅ burst_size: categorical with values [1, 2, 8], probs [0.4, 0.4, 0.2], mean=2.80
- ✅ intra_burst_iat: triang(loc=0.51, scale=1.85, c=0.209), mean=1.11s
- ✅ inter_burst_gap: triang(loc=139.1, scale=660.8, c=0.509), mean=472.6s
- ⚠️ All arrival parameters have N < 10 (burst_size: 5, intra_burst_iat: 9, inter_burst_gap: 4)

### No Corrections Required
The spec `activities` and `arrivals` sections are **correct as written**. All distributions follow the gate rules, all parameters are properly sourced, and all fallbacks are appropriate given the sample sizes.

---

## 8. Recommendations for Modeling Stage

### High Priority
1. **/sm/sort (N=6):** Theoretical mean (90.52s) is 74% above empirical (52.00s). This is the single highest-risk distribution. Consider separating sm_1 and sm_2 or using a mixture model.
2. **/vgr/pick_up_and_transport (N=48):** vgr_1 alone passes the gate with `norm(loc=44.97, scale=15.06, p=0.22)`. Consider separating vgr_1 and vgr_2 if transport routing is resource-specific.
3. **/hw/human_review (N=14):** Very high CV (1.26) with right-skewed distribution. Empirical quantiles preserve this, but sensitivity analysis is recommended.

### Medium Priority
4. **Activities with N ≤ 3:** Six activities have 1–3 observations. Their triangular distributions severely underestimate variability (std Δ% = −59% to −71%). Consider domain knowledge or expert estimates to supplement.
5. **Arrival parameters:** All three arrival distributions have N < 10. The inter_burst_gap (N=4) is particularly uncertain. Sensitivity analysis on gap IAT is recommended.
6. **Failure rates:** /hbw/store_empty_bucket (15.4%) and /vgr/pick_up_and_transport (9.4%) have meaningful failure rates based on small samples (2/13 and 5/53). Monitor these in simulation validation.

### Low Priority
7. **/ov/burn resource split:** ov_1 mean (28.60s) vs ov_2 mean (35.76s) shows ~25% difference, but small samples prevent definitive conclusions.
8. **/mm/drill resource split:** mm_1 (22.06s, N=1) vs mm_2 (13.69s, N=3) shows potential difference, but insufficient data.

---

## 9. Assumptions

1. Service durations extracted from start-transition rows only: `actual_duration = operation_end_time − time:timestamp`.
2. One event_id = one attempt; retries appear as new event_ids.
3. 8 failure events (7 HTTP 418, 1 HTTP 401) treated as unified retry mechanism.
4. Failure rates computed excluding censored cases from the denominator.
5. VGR transport times pooled across vgr_1 and vgr_2 into a single empirical distribution (n=48).
6. /sm/sort outlier (246.97s) retained as real process variability.
7. Machine pairs performing the same activity are pooled. Never pooled across different activities.
8. Censored cases excluded from duration estimation per `initial_state.excluded_from_estimation`.
9. No outliers were removed — all flagged values represent real process variability.
