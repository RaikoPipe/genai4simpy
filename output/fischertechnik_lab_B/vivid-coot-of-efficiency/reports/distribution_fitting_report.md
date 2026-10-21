# Distribution Fitting Report — Fischertechnik Lab B

**Data source**: `eventlog_cleaned.parquet` (1,383 rows, 461 activity instances, 38 cases)
**Observation window**: 2021-06-30 15:24:34 → 17:03:18 (~99 min)
**Service time unit**: seconds
**Review date**: 2025-07-19

---

## 1 Fitting Gate (Enforced)

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| Tail check | p99 ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected, B=99) | p ≥ 0.05 |

Otherwise the recommendation is a **bounded empirical fallback**: inverse-CDF sampling from the empirical quantile table (N ≥ 10) or triangular(min, median, max) for N < 10.

---

## 2 Activity Service-Time Distributions

### 2.1 Full Parameter Table

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | ⚠️ 4 | triang (fallback) | 30.82 | 30.50 | 2.65 | — | — | N<10 → triang |
| `/dm/lower` | ⚠️ 4 | triang (fallback) | 13.93 | 13.93 | 0.11 | — | — | N<10 → triang |
| `/hbw/get_empty_bucket` | ⚠️ 15 | empirical_quantiles | 39.40 | 39.40 | 5.11 | 5.11 | — | N<30 → empirical |
| `/hbw/store` | ⚠️ 14 | empirical_quantiles | 37.73 | 37.73 | 2.80 | 2.80 | — | N<30 → empirical |
| `/hbw/store_empty_bucket` | 35 | empirical_quantiles | 36.82 | 36.82 | 5.86 | 5.86 | — | No parametric passed |
| `/hbw/unload` | 36 | **triang** | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ Passed |
| `/hw/human_review` | ⚠️ 24 | empirical_quantiles | 20.92 | 20.92 | 29.94 | 29.94 | — | N<30 → empirical |
| `/mm/deburr` | ⚠️ 25 | empirical_quantiles | 14.39 | 14.39 | 0.61 | 0.61 | — | N<30 → empirical |
| `/mm/drill` | ⚠️ 7 | triang (fallback) | 11.13 | 12.12 | 5.46 | — | — | N<10 → triang |
| `/mm/mill` | ⚠️ 19 | empirical_quantiles | 7.61 | 7.61 | 4.13 | 4.13 | — | N<30 → empirical |
| `/mm/transport_from_to` | ⚠️ 3 | triang (fallback) | 15.67 | 15.67 | 6.39 | — | — | N<10 → triang |
| `/ov/burn` | 33 | **weibull_min** | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ Passed |
| `/ov/temper` | ⚠️ 14 | empirical_quantiles | 52.69 | 52.69 | 1.28 | 1.28 | — | N<30 → empirical |
| `/pm/punch_gill` | ⚠️ 3 | triang (fallback) | 27.75 | 27.75 | 0.46 | — | — | N<10 → triang |
| `/pm/punch_recesses` | ⚠️ 5 | triang (fallback) | 23.35 | 23.38 | 0.18 | — | — | N<10 → triang |
| `/pm/punch_ribbing` | ⚠️ 5 | triang (fallback) | 24.75 | 25.79 | 3.70 | — | — | N<10 → triang |
| `/sm/sort` | ⚠️ 16 | empirical_quantiles | 14.11 | 14.11 | 9.43 | 9.43 | — | N<30 → empirical |
| `/sm/transport` | ⚠️ 21 | empirical_quantiles | 19.87 | 19.87 | 7.21 | 7.21 | — | N<30 → empirical |
| `/vgr/pick_up_and_transport` | 126 | empirical_quantiles | 37.94 | 37.94 | 11.70 | 11.70 | — | No parametric passed |
| `/wt/pick_up_and_transport` | 37 | empirical_quantiles | 27.45 | 27.45 | 1.69 | 1.69 | — | No parametric passed |

**Legend**: ⚠️ = N < 30 (small sample). "—" = not applicable (empirical fallback has no KS test; triangular fallback has no bootstrap).

### 2.2 Parametric Fits (2 activities passed the full gate)

#### `/hbw/unload` — Triangular (N=36)

| Parameter | Value |
|---|---|
| Family | `triang` |
| loc (min) | 32.53 s |
| scale (range) | 22.09 s |
| c (mode position) | 1e-06 (mode ≈ min) |
| Theoretical mean | 39.90 s (empirical: 39.87 s, error: 0.06 %) |
| Theoretical std | 5.21 s (empirical: 5.75 s, error: 9.4 %) |
| KS statistic | 0.122 |
| KS p-value (bootstrap B=99) | 0.48 |
| Tail ratio (p99 / max) | 1.00 |
| AIC | 217.16 |

**Verdict**: ✅ Passed. Mean within 15 %, std within 25 %, KS not rejected. The mode is at the minimum (c≈0), producing a right-skewed shape consistent with the data.

**Alternatives that also passed**: gamma (AIC=219.34, p=0.40), lognorm (AIC=226.17, p=0.36). Triangular selected by lowest AIC.

#### `/ov/burn` — Weibull (N=33)

| Parameter | Value |
|---|---|
| Family | `weibull_min` |
| c (shape) | 0.555 |
| loc | 20.78 s |
| scale | 9.53 s |
| Theoretical mean | 36.80 s (empirical: 34.15 s, error: 7.75 %) |
| Theoretical std | 31.13 s (empirical: 33.83 s, error: 7.97 %) |
| KS statistic | 0.188 |
| KS p-value (bootstrap B=99) | 0.48 |
| Tail ratio (p99 / max) | 0.78 |
| AIC | ∞ (overflow; selected by gate pass) |

**Verdict**: ✅ Passed. Shape c < 1 indicates decreasing hazard rate, consistent with the heavy right tail (one observation at 218.69 s on `ov_2`). Mean and std both within tolerance.

### 2.3 Activities with N ≥ 30 but No Parametric Fit

Three activities had sufficient sample size but no parametric distribution passed the full gate:

| Activity | N | Best candidate | Reason for rejection |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 35 | norm (AIC=226.12) | KS p=0.01 (rejected). Bimodal data (one outlier at 9.30 s). |
| `/vgr/pick_up_and_transport` | 126 | triang (AIC=934.22) | KS p=0.01 (rejected). Bimodal: vgr_1 (variable, 11–55 s) vs vgr_2 (tight, 31–46 s). |
| `/wt/pick_up_and_transport` | 37 | weibull_min (AIC=80.0) | std_rel_err=1.87 (exceeds 25 %). Bimodal: wt_1 (~26 s, tight) vs wt_2 (~29.5 s, very tight). |

All three use **empirical quantile tables** to preserve the observed bimodality.

### 2.4 Small-Sample Fallbacks (N < 10 → Triangular)

Six activities have fewer than 10 observations and use triangular(min, median, max) as a bounded fallback:

| Activity | N | Min | Median | Max | Triang mean | Empirical mean |
|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 26.91 | 31.77 | 32.81 | 30.50 | 30.82 |
| `/dm/lower` | 4 | 13.81 | 13.95 | 14.03 | 13.93 | 13.93 |
| `/mm/drill` | 7 | 5.28 | 15.43 | 15.66 | 12.12 | 11.13 |
| `/mm/transport_from_to` | 3 | 11.75 | 12.22 | 23.05 | 15.67 | 15.67 |
| `/pm/punch_gill` | 3 | 27.45 | 27.51 | 28.28 | 27.75 | 27.75 |
| `/pm/punch_recesses` | 5 | 23.16 | 23.38 | 23.61 | 23.38 | 23.35 |
| `/pm/punch_ribbing` | 5 | 22.83 | 23.19 | 31.36 | 25.79 | 24.75 |

⚠️ **Low confidence**: These distributions are based on very few observations. The triangular approximation may not capture the true shape.

---

## 3 Resource-Specific Analysis

The extraction plan flagged several activities with multiple resources. The activity_resource-level fits were compared to the pooled activity-level fits to verify that pooling is appropriate.

### 3.1 Activities with Notable Resource Differences

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| `/ov/burn` | `ov_1` | 21 | 26.79 | 5.27 | 0.197 |
| `/ov/burn` | `ov_2` | 12 | 47.03 | 54.72 | 1.164 |
| `/vgr/pick_up_and_transport` | `vgr_1` | 84 | 36.50 | 13.82 | 0.379 |
| `/vgr/pick_up_and_transport` | `vgr_2` | 42 | 40.83 | 4.23 | 0.104 |
| `/wt/pick_up_and_transport` | `wt_1` | 23 | 26.20 | 0.59 | 0.023 |
| `/wt/pick_up_and_transport` | `wt_2` | 14 | 29.50 | 0.13 | 0.004 |
| `/mm/mill` | `mm_1` | 15 | 5.80 | 2.30 | 0.396 |
| `/mm/mill` | `mm_2` | 4 | 14.40 | 0.21 | 0.014 |

### 3.2 Pooling Decisions

| Activity | Decision | Rationale |
|---|---|---|
| `/ov/burn` | **Pooled** (weibull_min, N=33) | ov_2 has extreme outlier (218.69 s) driving high CV. Pooled weibull captures the heavy tail. Splitting would leave ov_2 with N=12 (empirical fallback). |
| `/vgr/pick_up_and_transport` | **Pooled** (empirical, N=126) | vgr_1 handles internal transport (variable), vgr_2 handles entry (consistent). Pooled empirical quantiles capture both regimes. |
| `/wt/pick_up_and_transport` | **Pooled** (empirical, N=37) | Both resources very tight (CV < 0.03). Pooled empirical quantiles span both means (26.2 vs 29.5 s). |
| `/mm/mill` | **Pooled** (empirical, N=19) | mm_2 has only 4 observations. Mean difference (5.8 vs 14.4 s) likely reflects variant-dependent milling operations, not resource capability. |
| `/mm/deburr` | **Pooled** (empirical, N=25) | Nearly identical means (14.41 vs 14.32 s). Pooling justified. |
| `/sm/sort` | **Pooled** (empirical, N=16) | sm_1 has high variability (outlier at 47.39 s); sm_2 is tight. Pooled captures full range. |
| `/sm/transport` | **Pooled** (empirical, N=21) | sm_1 variable (23.2 s mean); sm_2 tight (14.5 s). Pooled captures both. |

**Conclusion**: Pooling is appropriate for all multi-resource activities. The pooled distributions capture the combined variability without losing critical information.

---

## 4 Arrival Process Distributions

### 4.1 Model: Two-Regime Bursts

The arrival process uses a two-regime burst model with the following components:

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | ⚠️ 14 | categorical | 2.71 | 2.71 | — | — | — | Empirical (discrete) |
| `intra_burst_iat` | ⚠️ 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | N<30 → empirical |
| `inter_burst_gap` | ⚠️ 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | N<30 → empirical |

### 4.2 Burst Size Distribution (Categorical)

| Burst Size | Count | Probability |
|---|---|---|
| 1 | 8 | 0.5714 |
| 2 | 1 | 0.0714 |
| 4 | 2 | 0.1429 |
| 5 | 1 | 0.0714 |
| 6 | 1 | 0.0714 |
| 9 | 1 | 0.0714 |

⚠️ **Low confidence**: Only 14 bursts observed. Single-case bursts dominate (57 %), but larger bursts (4–9 cases) do occur. Empirical categorical distribution preserves the observed pattern.

### 4.3 Intra-Burst IAT

Mean 2.44 s, range 0.56–9.87 s. Empirical quantile table used (N=24 < 30). The distribution is right-skewed (median 1.44 s < mean 2.44 s).

### 4.4 Inter-Burst Gap

Mean 394.67 s (~6.6 min), range 32.27–1,336.65 s. Empirical quantile table used (N=13 < 30). The distribution is right-skewed (median 294.14 s < mean 394.67 s), with one very long gap (~22 min).

---

## 5 Failure Probabilities

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 38 | 2 | 0.0526 |
| `/hbw/store_empty_bucket` | 37 | 2 | 0.0541 |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.0079 |
| `/wt/pick_up_and_transport` | 41 | 4 | 0.0976 |
| All other activities | — | 0 | 0.0000 |

**Overall failure rate**: 9 / 461 = 1.95 %. All failures modeled as `on_failure="retry"`.

### 5.1 Retry Delays

Only 4 retry-delay observations available (all for `/wt/pick_up_and_transport`):

| Retry Delay (s) |
|---|
| 45.27 |
| 50.48 |
| 69.77 |
| 101.18 |

Mean: 66.68 s, Std: 23.37 s. With N=4, the retry delay is modeled implicitly through resource availability (no explicit delay distribution in the spec).

---

## 6 Spec Verification

### 6.1 Activities Section

All 20 activities in the spec have been verified:

- ✅ `source` = "fit_activity_durations" on every entry
- ✅ `n` set on every entry
- ✅ Family valid: triang (fallback for N<10), empirical_quantiles (fallback for N<30 or no parametric pass), weibull_min (passed gate)
- ✅ Fit means consistent with empirical means (within gate tolerances for parametric fits; exact match for empirical quantiles)
- ✅ `failure_probability` and `on_failure="retry"` set correctly

### 6.2 Arrivals Section

- ✅ `model` = "two_regime_bursts"
- ✅ `burst_size`: categorical with empirical probabilities, n=14
- ✅ `intra_burst_iat`: empirical_quantiles, n=24, mean=2.44 s
- ✅ `inter_burst_gap`: empirical_quantiles, n=13, mean=394.67 s
- ✅ All `source` = "extract_inter_arrival_times"

### 6.3 No Changes Required

The spec sections `activities` and `arrivals` are **correct as-is**. All distributions follow the fitting gate rules, all `source` and `n` fields are set, and all fit means are consistent with empirical means.

---

## 7 Summary

| Category | Count | Details |
|---|---|---|
| Total activities | 20 | — |
| Parametric fits (passed gate) | 2 | `/hbw/unload` (triang), `/ov/burn` (weibull_min) |
| Empirical quantile fallbacks | 12 | N<30 or no parametric passed gate |
| Triangular fallbacks (N<10) | 6 | Very small samples |
| Activities with N ≥ 30 | 4 | 2 parametric, 2 empirical (no parametric passed) |
| Activities with N < 30 | 16 | All empirical or triangular fallbacks |
| Activities with failures | 4 | `/hbw/unload`, `/hbw/store_empty_bucket`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport` |
| Arrival model | two_regime_bursts | 14 bursts, 24 intra-burst IATs, 13 inter-burst gaps |

### 7.1 Key Observations

1. **Most distributions are empirical fallbacks**: Only 2 of 20 activities (10 %) have parametric fits. This is expected given the small sample sizes (most activities have N < 30) and the strict gate criteria.

2. **Bimodality prevents parametric fits**: Three activities with N ≥ 30 (`/hbw/store_empty_bucket`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`) have bimodal distributions from pooling different resource behaviors. No single parametric family captures this, so empirical quantiles are used.

3. **Low-confidence parameters**: 6 activities have N < 10 and use triangular approximations. These should be revisited if more data becomes available.

4. **Outliers retained**: All flagged outliers (e.g., `/ov/burn` at 218.69 s, `/hw/human_review` at 98.14 s) are retained as genuine process variability.

5. **No trace replay**: All distributions are fitted from aggregated statistics; no observed timestamps or case IDs are used as model inputs.
