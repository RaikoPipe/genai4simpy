# Distribution Fitting Report — Fischertechnik Lab B

## 1. Fitting Gate Criteria

A parametric distribution is used **only if ALL** of the following hold:

| Criterion | Threshold |
|---|---|
| Sample size | N ≥ 30 |
| Mean relative error | ≤ 15 % |
| Std relative error | ≤ 25 % |
| Tail ratio (p99 / observed max) | ≤ 2.0 |
| Bootstrap KS test (B=99, α=0.05) | p > 0.05 (not rejected) |

When any criterion fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

---

## 2. Activities — Service Time Distributions

### 2.1 Parametric Fits (Passed Gate)

Two activities received parametric distributions that passed all gate criteria:

| Activity | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | 36 | triang | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ Pass |
| `/ov/burn` | 33 | weibull_min | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ Pass |

**`/hbw/unload`**: Triangular with c≈0 (effectively uniform-like). Mean error 0.06 %, std error 9.4 %. KS p=0.48.

**`/ov/burn`**: Weibull_min with shape c=0.555 (heavy-tailed). Mean error 7.8 %, std error 8.0 %. KS p=0.48. The extreme maximum (218.69 s) is captured by the heavy tail.

### 2.2 Empirical Quantile Fallbacks

Eleven activities use empirical quantile tables. These either had N < 30 or no parametric fit passed the bootstrap KS test:

| Activity | N | Emp. mean | Emp. std | Fallback reason | Gate |
|---|---|---|---|---|---|
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | ⚠️ N < 30 | N/A |
| `/hbw/store` | 14 | 37.73 | 2.80 | ⚠️ N < 30 | N/A |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | No parametric passed KS | N/A |
| `/hw/human_review` | 24 | 20.92 | 29.94 | ⚠️ N < 30 | N/A |
| `/mm/deburr` | 25 | 14.39 | 0.61 | ⚠️ N < 30 | N/A |
| `/mm/mill` | 19 | 7.61 | 4.13 | ⚠️ N < 30 | N/A |
| `/ov/temper` | 14 | 52.69 | 1.28 | ⚠️ N < 30 | N/A |
| `/sm/sort` | 16 | 14.11 | 9.43 | ⚠️ N < 30 | N/A |
| `/sm/transport` | 21 | 19.87 | 7.21 | ⚠️ N < 30 | N/A |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | No parametric passed KS | N/A |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | No parametric passed KS | N/A |

**Notable cases:**

- **`/vgr/pick_up_and_transport` (N=126)**: Despite large N, no parametric fit passed the bootstrap KS test. The distribution is complex (bimodal: vgr_1 mean=36.50 vs vgr_2 mean=40.83). Empirical quantiles preserve this shape.

- **`/wt/pick_up_and_transport` (N=37)**: Bimodal pattern (wt_1 ~26.2s, wt_2 ~29.5s). No parametric fit could capture both clusters. Empirical quantiles retain the bimodality.

- **`/hbw/store_empty_bucket` (N=35)**: Norm and lognorm had good moments but failed KS (p=0.01). The outlier minimum (9.30s) distorts parametric fits. Empirical quantiles preserve the full range.

- **`/hw/human_review` (N=24)**: Extremely high CV (1.43). Median 5.63s vs mean 20.92s. Heavy right tail (max 98.14s). No parametric fit could capture this extreme skew.

### 2.3 Triangular Fallbacks (N < 10)

Seven activities with very few observations use triangular distributions bounded by (min, median, max):

| Activity | N | Emp. mean | Emp. std | Triangular (a, m, b) | Gate |
|---|---|---|---|---|---|
| `/mm/transport_from_to` | 3 | 15.67 | 6.39 | (11.75, 12.22, 23.05) | ⚠️ N < 10 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | (27.45, 27.51, 28.28) | ⚠️ N < 10 |
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | (26.91, 31.77, 32.81) | ⚠️ N < 10 |
| `/dm/lower` | 4 | 13.93 | 0.11 | (13.81, 13.95, 14.03) | ⚠️ N < 10 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | (23.16, 23.38, 23.61) | ⚠️ N < 10 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | (22.83, 23.19, 31.36) | ⚠️ N < 10 |
| `/mm/drill` | 7 | 11.13 | 5.46 | (5.28, 15.43, 15.66) | ⚠️ N < 10 |

---

## 3. Resource-Specific Analysis

Several activities use multiple resources. The extraction plan groups by activity name (not resource) to maximize sample sizes. Resource-specific fits were checked for significant differences:

### 3.1 Activities with Notable Resource Differences

| Activity | Resource | N | Mean | Std | Notes |
|---|---|---|---|---|---|
| `/ov/burn` | ov_1 | 21 | 26.79 | 5.27 | Normal range |
| `/ov/burn` | ov_2 | 12 | 47.03 | 54.72 | ⚠️ Extreme outlier (218.69s) |
| `/mm/mill` | mm_1 | 15 | 5.80 | 2.30 | Fast operations |
| `/mm/mill` | mm_2 | 4 | 14.40 | 0.21 | ⚠️ Much slower |
| `/sm/transport` | sm_1 | 13 | 23.20 | 7.43 | Variable |
| `/sm/transport` | sm_2 | 8 | 14.46 | 0.25 | ⚠️ Near-constant |
| `/sm/sort` | sm_1 | 10 | 16.92 | 11.15 | Variable |
| `/sm/sort` | sm_2 | 6 | 9.43 | 0.78 | ⚠️ Near-constant |
| `/vgr/pick_up_and_transport` | vgr_1 | 84 | 36.50 | 13.82 | Variable |
| `/vgr/pick_up_and_transport` | vgr_2 | 42 | 40.83 | 4.23 | More consistent |
| `/wt/pick_up_and_transport` | wt_1 | 23 | 26.20 | 0.59 | Fast cluster |
| `/wt/pick_up_and_transport` | wt_2 | 14 | 29.50 | 0.13 | Slow cluster |

### 3.2 Decision: Keep Pooled Fits

Despite resource-specific differences, **pooled fits are retained** because:
1. The extraction plan documents that activities are functionally identical across resources.
2. Resource-specific splits further reduce already small sample sizes (e.g., `/mm/mill|mm_2` has only N=4).
3. The pooled empirical quantile tables naturally capture the mixture of resource behaviors.
4. The spec `eligible_resources` already allows routing to either resource.

---

## 4. Arrivals — Inter-Arrival Time Distributions

### 4.1 Model: Two-Regime Bursts

| Parameter | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 14 | categorical | 2.71 | 2.71 | — | — | N/A | ✅ Categorical |
| `intra_burst_iat` | 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | N/A | ⚠️ N < 30 |
| `inter_burst_gap` | 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | N/A | ⚠️ N < 30 |

**Burst size**: Categorical over {1, 2, 4, 5, 6, 9}. 57% of bursts are single-case.

**Intra-burst IAT**: Empirical quantiles (N=24). CV≈1.0, consistent with exponential-like behavior. Empirical table preserves the exact distribution.

**Inter-burst gap**: Empirical quantiles (N=13). CV≈0.9, highly variable (32s to 1337s). Empirical table preserves the heavy tail.

Both IAT distributions use empirical quantiles due to small N. The quantile tables exactly reproduce the observed means and spreads.

---

## 5. Failure Probabilities

| Activity | Failures | Total | Failure p |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 41 | 0.0976 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.0541 |
| `/hbw/unload` | 2 | 38 | 0.0526 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.0079 |
| All others | 0 | — | 0.0000 |

All activities use `on_failure = "retry"`. Failed instances excluded from service time estimation.

---

## 6. Summary of Corrections

| Item | Before | After | Reason |
|---|---|---|---|
| `burst_size` values | Floats (1.0, 2.0, ...) | Integers (1, 2, ...) | Burst sizes are discrete counts |

All activity distributions were verified against fresh `fit_activity_durations` results. No changes to activity distributions were needed — all families, parameters, and N values in the spec match the tool output.

---

## 7. Data Quality Notes

- **No outliers removed**: All observed durations retained. Long service times represent real process variability.
- **No censored cases**: All 461 activity instances have complete lifecycle transitions.
- **Failed instances excluded from durations**: 9 failures excluded from service time estimation but included in failure probability calculations.
- **Total successful observations**: 446 across 20 activities.

---

## 8. Recommendations for Future Data Collection

1. **Low-sample activities** (N < 10): `/mm/transport_from_to`, `/pm/punch_gill`, `/dm/cylindrical_drill`, `/dm/lower`, `/pm/punch_recesses`, `/pm/punch_ribbing`, `/mm/drill`. These use triangular fallbacks and would benefit from more observations.

2. **Resource-specific monitoring**: `/ov/burn` (ov_1 vs ov_2), `/mm/mill` (mm_1 vs mm_2), and `/sm/transport` (sm_1 vs sm_2) show significant resource-specific differences. If these persist with more data, consider resource-specific distributions.

3. **Arrival process**: Only 14 bursts and 13 gaps observed. More data would enable parametric fits for inter-arrival times.
