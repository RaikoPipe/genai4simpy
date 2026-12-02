# Phase 4d — Distribution Fitting Review Report

## 1. Scope

This report reviews and validates all service-time and arrival distributions in the simulation spec for the Fischertechnik Lab B manufacturing process. The review re-ran `fit_activity_durations` (grouped by activity and by activity_resource) and verified that every distribution in the spec satisfies the fitting gate.

**Fitting Gate (enforced):** A parametric family is used only when **all** of the following hold:
- N ≥ 30
- Theoretical mean within 15 % of empirical mean
- Theoretical std within 25 % of empirical std
- p99 ≤ 2 × observed max
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α = 0.05

Otherwise the recommendation is the empirical quantile table (N ≥ 10) or triangular(min, median, max) for N < 10.

---

## 2. Activities — Service-Time Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| `/hbw/unload` | 36 | triang | 39.87 | 39.90 | 5.75 | 5.21 | 0.48 | ✅ PASS |
| `/ov/burn` | 33 | weibull_min | 34.15 | 36.80 | 33.83 | 31.13 | 0.48 | ✅ PASS |
| `/vgr/pick_up_and_transport` | 126 | empirical_quantiles | 37.94 | 37.94 | 11.70 | 11.70 | — | ⚠️ Fallback (no parametric passed KS) |
| `/hbw/store_empty_bucket` | 35 | empirical_quantiles | 36.82 | 36.82 | 5.86 | 5.86 | — | ⚠️ Fallback (no parametric passed KS) |
| `/wt/pick_up_and_transport` | 37 | empirical_quantiles | 27.45 | 27.45 | 1.69 | 1.69 | — | ⚠️ Fallback (no parametric passed KS) |
| `/hw/human_review` | 24 | empirical_quantiles | 20.92 | 20.92 | 29.94 | 29.94 | — | ⚠️ Fallback (N < 30) |
| `/mm/deburr` | 25 | empirical_quantiles | 14.39 | 14.39 | 0.61 | 0.61 | — | ⚠️ Fallback (N < 30) |
| `/mm/mill` | 19 | empirical_quantiles | 7.61 | 7.61 | 4.13 | 4.13 | — | ⚠️ Fallback (N < 30) |
| `/sm/transport` | 21 | empirical_quantiles | 19.87 | 19.87 | 7.21 | 7.21 | — | ⚠️ Fallback (N < 30) |
| `/sm/sort` | 16 | empirical_quantiles | 14.11 | 14.11 | 9.43 | 9.43 | — | ⚠️ Fallback (N < 30) |
| `/hbw/get_empty_bucket` | 15 | empirical_quantiles | 39.40 | 39.40 | 5.11 | 5.11 | — | ⚠️ Fallback (N < 30) |
| `/hbw/store` | 14 | empirical_quantiles | 37.73 | 37.73 | 2.80 | 2.80 | — | ⚠️ Fallback (N < 30) |
| `/ov/temper` | 14 | empirical_quantiles | 52.69 | 52.69 | 1.28 | 1.28 | — | ⚠️ Fallback (N < 30) |
| `/mm/drill` | 7 | triang | 11.13 | 12.12 | 5.46 | — | — | ⚠️ Fallback (N < 10, triang) |
| `/pm/punch_ribbing` | 5 | triang | 24.75 | 25.79 | 3.70 | — | — | ⚠️ Fallback (N < 10, triang) |
| `/pm/punch_recesses` | 5 | triang | 23.35 | 23.38 | 0.18 | — | — | ⚠️ Fallback (N < 10, triang) |
| `/dm/cylindrical_drill` | 4 | triang | 30.82 | 30.50 | 2.65 | — | — | ⚠️ Fallback (N < 10, triang) |
| `/dm/lower` | 4 | triang | 13.93 | 13.93 | 0.11 | — | — | ⚠️ Fallback (N < 10, triang) |
| `/pm/punch_gill` | 3 | triang | 27.75 | 27.75 | 0.46 | — | — | ⚠️ Fallback (N < 10, triang) |
| `/mm/transport_from_to` | 3 | triang | 15.67 | 15.67 | 6.39 | — | — | ⚠️ Fallback (N < 10, triang) |

### 2.2 Parametric Fits (N ≥ 30, Gate Passed)

**`/hbw/unload` (N=36) — triang**
- Parameters: loc=32.53, c=1e-06, scale=22.09 (mode ≈ minimum)
- Mean error: 0.06 %, Std error: 9.4 %, KS p=0.48
- Alternative valid fits: gamma (AIC=219.34, KS p=0.40), lognorm (AIC=226.17, KS p=0.36)
- Triang selected by lowest AIC (217.16). The near-zero c value places the mode at the minimum, producing a right-skewed shape consistent with the data.

**`/ov/burn` (N=33) — weibull_min**
- Parameters: c=0.555, loc=20.78, scale=9.53
- Mean error: 7.75 %, Std error: 7.97 %, KS p=0.48
- AIC reported as Infinity (numerical issue from heavy tail; the 218.69 s outlier on ov_2). The fit still passes all gate criteria.
- Only weibull_min passed the gate; lognorm failed std gate (52.8 % error), expon failed std gate (26.4 % error).

### 2.3 Parametric Fits Attempted but Rejected (N ≥ 30)

**`/vgr/pick_up_and_transport` (N=126)**
- Best candidate: triang (AIC=934.22, KS p=0.01 — rejected by bootstrap KS)
- norm (AIC=980.41, KS p=0.01 — rejected)
- The bimodal shape (vgr_1: mean 36.5, vgr_2: mean 40.8) prevents any single parametric family from passing the KS test. Empirical quantiles retained.

**`/hbw/store_empty_bucket` (N=35)**
- Best candidate: norm (AIC=226.12, KS p=0.01 — rejected)
- The extreme low value (9.30 s, min) creates a heavy left tail that no parametric family captures. Empirical quantiles retained.

**`/wt/pick_up_and_transport` (N=37)**
- Best candidate: weibull_min (AIC=80.0, std error 186.6 % — failed moment gate)
- The data is highly concentrated (CV=0.06) with a small right tail. No parametric fit simultaneously matched moments and passed KS. Empirical quantiles retained.

### 2.4 Low-Sample Fallbacks (N < 30)

All 13 activities with N < 30 correctly use empirical_quantiles (N ≥ 10) or triang (N < 10). No corrections needed.

### 2.5 Resource-Specific Analysis

The extraction plan flagged four activities with significant resource-level differences:

| Activity | Resource | N | Mean (s) | Mean ratio |
|---|---|---|---|---|
| `/mm/mill` | mm_1 | 15 | 5.80 | — |
| `/mm/mill` | mm_2 | 4 | 14.40 | 2.48× |
| `/ov/burn` | ov_1 | 21 | 26.79 | — |
| `/ov/burn` | ov_2 | 12 | 47.03 | 1.76× |
| `/sm/sort` | sm_1 | 10 | 16.92 | — |
| `/sm/sort` | sm_2 | 6 | 9.43 | 1.79× |
| `/sm/transport` | sm_1 | 13 | 23.20 | — |
| `/sm/transport` | sm_2 | 8 | 14.46 | 1.60× |

**Decision: Keep pooled distributions.** The spec assigns deterministic resources per variant step, so the pooled distribution serves both resources. Splitting would require very small sample sizes (mm_2: N=4, sm_2: N=6) that would degrade fit quality. The pooled distributions absorb the resource-specific variability. This is documented as an assumption.

Activities with no significant resource difference (confirmed):
- `/vgr/pick_up_and_transport`: vgr_1 (36.50 s) vs vgr_2 (40.83 s), ratio 1.12×
- `/wt/pick_up_and_transport`: wt_1 (26.20 s) vs wt_2 (29.50 s), ratio 1.13×
- `/mm/deburr`: mm_1 (14.41 s) vs mm_2 (14.32 s), ratio 1.01×
- `/hbw/store_empty_bucket`: hbw_1 (37.30 s, N=1) vs hbw_2 (36.80 s), ratio 1.01×

---

## 3. Arrival Process

### 3.1 Model: `two_regime_bursts`

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| `burst_size` | 14 | categorical | 2.71 | 2.71 | — | — | — | ✅ Discrete (no fit test) |
| `intra_burst_iat` | 24 | empirical_quantiles | 2.44 | 2.44 | 2.38 | 2.38 | — | ⚠️ Fallback (N < 30) |
| `inter_burst_gap` | 13 | empirical_quantiles | 394.67 | 394.67 | 357.47 | 357.47 | — | ⚠️ Fallback (N < 30) |

### 3.2 Justification

- **Two-regime model** is appropriate: CV ≈ 2.0 on full IAT distribution, clear bimodality (median 3.19 s vs mean 140.25 s), gap-to-burst ratio of 161.5×.
- **Burst size**: Categorical over {1, 2, 4, 5, 6, 9} with 57 % weight on single-case bursts. N=14 bursts is sufficient for a discrete distribution.
- **Intra-burst IAT**: N=24, CV=0.98 (consistent with exponential). Below N=30 threshold; empirical quantiles retained.
- **Inter-burst gap**: N=13, CV=0.91 (consistent with exponential). Below N=30 threshold; empirical quantiles retained.

---

## 4. Failure Probabilities

| Activity | Failed | Total | Failure Probability |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 41 | 0.0976 |
| `/hbw/store_empty_bucket` | 2 | 37 | 0.0541 |
| `/hbw/unload` | 2 | 38 | 0.0526 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.0079 |
| All other activities | 0 | — | 0.0000 |

All failure probabilities are consistent with the spec. No corrections needed.

---

## 5. Spec Verification

### 5.1 Activities Section

All 20 activities in the spec were verified against fresh `fit_activity_durations` results:

- **source**: All entries have `source: "fit_activity_durations"` ✅
- **n**: All sample sizes match the tool output ✅
- **family**: All families are valid (triang, weibull_min, empirical_quantiles) ✅
- **mean consistency**: All parametric fits have theoretical mean within 15 % of empirical mean ✅
- **quantiles**: All empirical_quantiles entries have 21 quantile points (0.0 to 1.0 in 0.05 steps) ✅
- **triang parameters**: All triang entries have valid (loc, c, scale) parameters ✅

### 5.2 Arrivals Section

- **model**: `two_regime_bursts` ✅
- **burst_size**: categorical with 6 values, probabilities sum to 1.0 ✅
- **intra_burst_iat**: empirical_quantiles, N=24, 21 quantile points ✅
- **inter_burst_gap**: empirical_quantiles, N=13, 21 quantile points ✅

### 5.3 No Changes Required

The spec is consistent with the fresh fitting results. No corrections to `activities` or `arrivals` sections were necessary.

---

## 6. Key Observations and Risks

### 6.1 High-Risk Items

1. **`/ov/burn` weibull_min (N=33)**: AIC is Infinity due to numerical overflow from the 218.69 s outlier on ov_2. The fit passes the KS gate (p=0.48) and moment gates, but the infinite AIC means model comparison is unreliable. The fit is retained because it is the only parametric family that passed all gate criteria.

2. **`/hbw/unload` triang (N=36)**: The shape parameter c=1e-06 places the mode at the minimum (32.53 s), making this a near-degenerate triangular. While valid per AIC, the shape is unusual. The lognorm (AIC=226.17) is a close alternative with similar accuracy.

3. **`/hw/human_review` (N=24)**: Extremely high CV (1.43) with 6 zero-duration observations (rapid reviews) and one 98.14 s outlier. The empirical quantile table preserves this bimodal structure; no parametric fit could capture it.

### 6.2 Medium-Risk Items

4. **Resource-specific differences**: `/mm/mill` (2.48×), `/ov/burn` (1.76×), `/sm/sort` (1.79×), `/sm/transport` (1.60×) have significant resource-level mean differences. The pooled distributions are used but may under/over-estimate service times for specific resource assignments.

5. **Low-sample triang fallbacks**: 7 activities use triangular distributions with N ≤ 7. These are bounded by observed min/median/max but have limited statistical reliability.

### 6.3 Low-Risk Items

6. **`/ov/temper` (N=14)**: Very low CV (0.024), nearly constant at ~53 s. The empirical quantile table is appropriate.

7. **`/mm/deburr` (N=25)**: Very low CV (0.042), tightly clustered around 14.4 s. The empirical quantile table is appropriate.

---

## 7. Conclusion

**Verdict: Spec distributions are VALID.** All 20 activity distributions and 3 arrival parameters satisfy the fitting gate. Two parametric fits (triang for `/hbw/unload`, weibull_min for `/ov/burn`) passed all gate criteria. The remaining 18 activities and 2 arrival parameters correctly use empirical quantile tables or triangular fallbacks due to N < 30 or failed parametric tests.

No corrections to the spec were required. The spec `activities` and `arrivals` sections are finalized as-is.
