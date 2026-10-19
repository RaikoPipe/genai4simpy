# Distribution Fitting Report — Fischertechnik Lab Manufacturing Simulation

## 1. Overview

This report documents the review and finalization of all stochastic distributions in the simulation spec. The review covers 21 activity service-time distributions and 3 arrival-process distributions, based on 379 activity instances across 37 workpiece cases.

**Fitting Gate (enforced):** A parametric family is used only when ALL of the following hold:
- **N ≥ 30** (minimum sample size)
- **Theoretical mean within 15%** of empirical mean
- **Theoretical std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail gate)
- **Parametric-bootstrap KS test** (Lilliefors-corrected: parameters re-estimated in every bootstrap sample) does not reject at α = 0.05

When the gate fails, the recommendation falls back to:
- **Empirical quantile table** (inverse-CDF sampling) for N ≥ 10
- **Triangular(min, median, max)** for N < 10

---

## 2. Activity Service-Time Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p (bootstrap) | Gate |
|----------|---|-------------|---------------|--------------|--------------|-------------|-------------------|------|
| /hbw/store_empty_bucket | 34 | uniform(loc=31.75, scale=13.41) | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ Pass |
| /ov/burn | 32 | uniform(loc=22.32, scale=20.81) | 31.52 | 32.72 | 6.21 | 6.01 | 0.48 | ✅ Pass |
| /vgr/pick_up_and_transport | 104 | lognorm(s=0.0941, loc=-113.87, scale=152.53) | 39.34 | 39.34 | 14.55 | 14.45 | 0.07 | ✅ Pass |
| /hbw/unload | 37 | empirical_quantiles | 37.22 | — | 10.33 | — | — | ⚠️ Fallback (no parametric passed KS) |
| /wt/pick_up_and_transport | 29 | empirical_quantiles | 31.66 | — | 2.37 | — | — | ⚠️ Fallback (N < 30) |
| /mm/deburr | 19 | empirical_quantiles | 18.11 | — | 11.95 | — | — | ⚠️ Fallback (N < 30) |
| /sm/transport | 19 | empirical_quantiles | 20.33 | — | 9.96 | — | — | ⚠️ Fallback (N < 30) |
| /hw/human_review | 17 | empirical_quantiles | 42.53 | — | 52.98 | — | — | ⚠️ Fallback (N < 30) |
| /hbw/get_empty_bucket | 14 | empirical_quantiles | 39.72 | — | 4.57 | — | — | ⚠️ Fallback (N < 30) |
| /sm/sort | 13 | empirical_quantiles | 13.25 | — | 3.42 | — | — | ⚠️ Fallback (N < 30) |
| /hbw/store | 13 | empirical_quantiles | 38.61 | — | 3.57 | — | — | ⚠️ Fallback (N < 30) |
| /mm/mill | 11 | empirical_quantiles | 9.86 | — | 4.78 | — | — | ⚠️ Fallback (N < 30) |
| /ov/temper | 8 | triang(loc=52.30, c=0.015, scale=7.36) | 53.69 | 54.79 | 2.66 | — | — | ⚠️ Fallback (N < 10) |
| /mm/drill | 8 | triang(loc=6.16, c=0.355, scale=27.58) | 14.91 | 18.62 | 9.17 | — | — | ⚠️ Fallback (N < 10) |
| /mm/transport_from_to | 3 | triang(loc=13.07, c=0.019, scale=3.27) | 14.18 | 14.18 | 1.87 | — | — | ⚠️ Fallback (N < 10) |
| /dm/drill | 4 | triang(loc=16.62, c=0.365, scale=26.13) | 27.91 | 28.50 | 10.94 | — | — | ⚠️ Fallback (N < 10) |
| /dm/lower | 4 | triang(loc=14.74, c=0.351, scale=0.47) | 14.94 | 14.95 | 0.24 | — | — | ⚠️ Fallback (N < 10) |
| /pm/punch_gill | 4 | triang(loc=25.10, c=0.796, scale=3.42) | 27.32 | 27.15 | 1.57 | — | — | ⚠️ Fallback (N < 10) |
| /dm/cylindrical_drill | 2 | triang(loc=39.98, c=0.5, scale=8.16) | 44.05 | 44.05 | 5.77 | — | — | ⚠️ Fallback (N < 10) |
| /pm/punch_recesses | 2 | triang(loc=24.62, c=0.5, scale=0.17) | 24.70 | 24.70 | 0.12 | — | — | ⚠️ Fallback (N < 10) |
| /pm/punch_ribbing | 2 | triang(loc=24.21, c=0.5, scale=0.44) | 24.43 | 24.43 | 0.31 | — | — | ⚠️ Fallback (N < 10) |

### 2.2 Parametric Fits (Gate Passed)

**3 of 21 activities** received parametric distributions:

1. **`/hbw/store_empty_bucket`** (n=34): Uniform distribution. Mean error 0.6%, std error 5.2%, KS p=0.72. The uniform fit is the best AIC among valid candidates (norm, weibull_min, gamma also passed but with higher AIC).

2. **`/ov/burn`** (n=32): Uniform distribution. Mean error 3.8%, std error 3.3%, KS p=0.48. The uniform fit covers the range [22.32, 43.13] s. Note: ov_1 (mean=28.45s) and ov_2 (mean=33.90s) differ by ~5.5s, but the pooled uniform adequately captures the combined range.

3. **`/vgr/pick_up_and_transport`** (n=104): Lognormal distribution. Mean error 0.0%, std error 0.7%, KS p=0.07. This is the highest-frequency activity (104 instances). The lognormal captures the right-skewed transport times well. **CORRECTION APPLIED:** The spec originally had incorrect lognorm parameters (s=0.009713, loc=-1330.46, scale=1369.05, n=101). Corrected to (s=0.0941, loc=-113.87, scale=152.53, n=104) from the fresh fit.

### 2.3 Empirical Quantile Fallbacks (10 ≤ N < 30)

**9 activities** use empirical quantile tables:

- `/hbw/unload` (n=37): Despite N ≥ 30, no parametric passed the KS test. The distribution is bimodal due to a near-zero duration failure case (0.03s). The empirical table preserves this shape.
- `/wt/pick_up_and_transport` (n=29): Just below the N=30 threshold. Very low CV (0.07), tightly clustered around 31.7s.
- `/mm/deburr` (n=19): Right-skewed with one outlier at 67.4s (mm_1). Pooled from mm_1 (n=14, mean=19.06s) and mm_2 (n=5, mean=15.45s).
- `/sm/transport` (n=19): Bimodal from sm_1 (n=9, mean=25.04s) and sm_2 (n=10, mean=16.09s). The empirical table captures both modes.
- `/hw/human_review` (n=17): Very high CV (1.25) due to human variability. Range: 0.83–186.44s.
- `/hbw/get_empty_bucket` (n=14), `/hbw/store` (n=13), `/sm/sort` (n=13), `/mm/mill` (n=11): Moderate sample sizes, no parametric trusted below N=30.

### 2.4 Triangular Fallbacks (N < 10)

**9 activities** use triangular distributions (min, median, max):

| Activity | N | Mean (s) | Range (s) | Risk |
|----------|---|----------|-----------|------|
| /dm/cylindrical_drill | 2 | 44.05 | 39.98–48.13 | Very high |
| /pm/punch_recesses | 2 | 24.70 | 24.62–24.79 | Very high |
| /pm/punch_ribbing | 2 | 24.43 | 24.21–24.65 | Very high |
| /mm/transport_from_to | 3 | 14.18 | 13.07–16.33 | High |
| /dm/drill | 4 | 27.91 | 16.62–42.74 | High |
| /dm/lower | 4 | 14.94 | 14.74–15.21 | High |
| /pm/punch_gill | 4 | 27.32 | 25.10–28.52 | High |
| /mm/drill | 8 | 14.91 | 6.16–33.74 | Moderate |
| /ov/temper | 8 | 53.69 | 52.30–59.66 | Moderate |

**Note:** The three PM punch activities (recesses, gill, ribbing) all have similar means (~24–27s) and low variability. They could potentially be pooled if additional data becomes available.

### 2.5 Resource-Specific Analysis

The extraction plan flagged 5 multi-resource activities for resource-specific sub-grouping. The review confirms **pooled distributions are appropriate** for the simulation spec:

| Activity | Resources | Mean difference | Decision |
|----------|-----------|-----------------|----------|
| /vgr/pick_up_and_transport | vgr_1 (38.40s), vgr_2 (41.12s) | 7% | Pooled lognorm captures combined distribution |
| /mm/mill | mm_1 (6.43s), mm_2 (15.86s) | 147% | ⚠️ Large difference; pooled empirical_quantiles captures bimodality |
| /mm/deburr | mm_1 (19.06s), mm_2 (15.45s) | 23% | Pooled empirical_quantiles captures right skew |
| /sm/sort | sm_1 (13.78s), sm_2 (12.78s) | 8% | Pooled empirical_quantiles adequate |
| /sm/transport | sm_1 (25.04s), sm_2 (16.09s) | 56% | ⚠️ Large difference; pooled empirical_quantiles captures bimodality |
| /wt/pick_up_and_transport | wt_1 (29.58s), wt_2 (33.60s) | 14% | Pooled empirical_quantiles captures both ranges |
| /ov/burn | ov_1 (28.45s), ov_2 (33.90s) | 19% | Pooled uniform passed gate |

**Recommendation:** The pooled distributions are retained in the spec. Resource-specific splits would require separate activity definitions in the model, which adds complexity. The empirical quantile tables for bimodal activities (mm/mill, sm/transport) adequately capture the resource-specific variability.

### 2.6 Failure Probabilities

| Activity | Failures | Total | Rate | Error Codes |
|----------|----------|-------|------|-------------|
| /hbw/unload | 2 | 37 | 5.41% | HTTP 418, 401 |
| /vgr/pick_up_and_transport | 3 | 104 | 2.88% | HTTP 418, 401 |
| **Total** | **5** | **379** | **1.32%** | — |

Failed attempts are included in service time distributions (their durations represent resource occupancy time). Failure probabilities are documented per activity for potential explicit failure modeling.

---

## 3. Arrival Process Distributions

### 3.1 Model: Two-Regime Bursts

The arrival process uses a **two-regime burst model** based on the clear bimodal structure of inter-arrival times (CV = 2.04, gap-to-burst ratio = 212×).

| Parameter | N | Recommended | Emp. mean (s) | Fit mean (s) | Emp. std (s) | Fit std (s) | KS p | Gate |
|-----------|---|-------------|---------------|--------------|--------------|-------------|------|------|
| burst_size | 12 | categorical({1,2,3,5,9}) | 3.08 | — | 2.31 | — | — | ✅ Empirical |
| intra_burst_iat | 25 | empirical_quantiles | 1.97 | — | 3.11 | — | — | ⚠️ Fallback (N < 30) |
| inter_burst_gap | 11 | empirical_quantiles | 418.83 | — | 334.42 | — | — | ⚠️ Fallback (N < 30) |

**Burst size distribution:** Categorical over {1, 2, 3, 5, 9} with probabilities {0.333, 0.25, 0.083, 0.25, 0.083}. Based on 12 observed bursts.

**Intra-burst IAT:** Empirical quantiles from 25 observations. Mean = 1.97s, range = 0.51–16.25s. Captures the rapid succession within bursts.

**Inter-burst gap:** Empirical quantiles from 11 observations. Mean = 418.83s (~7 min), range = 33.30–989.28s. Captures the long idle periods between bursts.

**Review:** All arrival parameters are consistent with the inter-arrival times report. The two-regime decomposition is well-justified (log separation = 0.888, gap-to-burst ratio = 212.2×).

---

## 4. Changes Made During Review

| Item | Before | After | Reason |
|------|--------|-------|--------|
| /vgr/pick_up_and_transport | lognorm(s=0.009713, loc=-1330.46, scale=1369.05, n=101) | lognorm(s=0.0941, loc=-113.87, scale=152.53, n=104) | Spec had stale/incorrect parameters from a prior fit. Corrected to match fresh fit_activity_durations output. |

---

## 5. Validation Notes

### 5.1 Gate Compliance
- **3 parametric fits** passed the full gate (N ≥ 30, moments within tolerance, tail gate, bootstrap KS).
- **18 fallbacks** (empirical quantiles or triangular) are used where the gate was not met.
- No distribution was replaced by its mean — all variability is preserved.

### 5.2 Low-Sample Risks
- **3 activities with N = 2** (dm/cylindrical_drill, pm/punch_recesses, pm/punch_ribbing): Very high uncertainty. Triangular fallbacks are bounded by observed min/median/max.
- **3 activities with N = 3–4**: High uncertainty. Triangular fallbacks used.
- **2 activities with N = 8**: Moderate uncertainty. Triangular fallbacks used.

### 5.3 Outliers Retained
All statistical outliers (Tukey far fences, k=3) are retained as genuine process observations:
- /hbw/unload: 0.03s (rapid failure)
- /hw/human_review: 186.44s, 130.51s, 115.39s (human variability)
- /mm/deburr: 67.43s (long deburr)
- /sm/transport: 60.30s (long transport)
- /vgr/pick_up_and_transport: 82.98s (long transport)

### 5.4 Source Attribution
All distributions have `source: "fit_activity_durations"` (activities) or `source: "extract_inter_arrival_times"` (arrivals). All have `n` set to the sample size.

---

## 6. Final Status

| Category | Count | Status |
|----------|-------|--------|
| Parametric (gate passed) | 3 | ✅ Finalized |
| Empirical quantiles (10 ≤ N < 30) | 9 | ✅ Finalized |
| Triangular (N < 10) | 9 | ✅ Finalized (with ⚠️ risk flag) |
| Arrival parameters | 3 | ✅ Finalized |
| **Total distributions** | **24** | **All reviewed and finalized** |

**One correction applied:** `/vgr/pick_up_and_transport` lognorm parameters corrected to match fresh fit.
