# Distribution Fitting Review & Finalisation Report

## 1. Overview

This report documents the review and finalisation of all service-time and arrival-time distributions for the Fischertechnik Lab C digital twin simulation. The review follows the gate-based fitting protocol:

**Gate criteria for parametric fits (N ≥ 30):**
- Theoretical mean within 15 % of empirical mean
- Theoretical std within 25 % of empirical std
- p99 ≤ 2 × observed max
- Non-degenerate parameters
- Parametric-bootstrap KS test (Lilliefors-corrected, B=99) does not reject at α = 0.05

**Fallback hierarchy:**
- N ≥ 30 and gate passes → parametric family (by AIC)
- 10 ≤ N < 30 → empirical quantile table (inverse-CDF sampling)
- N < 10 → triangular(min, median, max)

**Data exclusions (per extraction plan):**
- Failure-state instances excluded from duration estimation
- `/hbw/unload` 0.03 s outlier excluded as data error
- Censored cases (incomplete, success state) excluded from estimation

---

## 2. Activity Distributions

### 2.1 Summary Table

| Activity | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform(loc=31.75, scale=13.41) | 38.23 | 38.46 | 3.68 | 3.87 | 0.72 | ✅ PASS |
| /hbw/unload | 35 | triang(loc=30.76, c=0.21, scale=22.92) | 39.34 | 39.99 | 5.21 | 4.94 | 0.20 | ✅ PASS |
| /ov/burn | 32 | uniform(loc=22.32, scale=20.81) | 31.52 | 32.72 | 6.21 | 6.01 | 0.48 | ✅ PASS |
| /vgr/pick_up_and_transport | 101 | lognorm(s=0.0097, loc=-1330.46, scale=1369.05) | 38.66 | 38.66 | 13.37 | 13.30 | 0.10 | ✅ PASS |
| /sm/transport | 19 | ⚠️ empirical_quantiles | 20.33 | — | 9.96 | — | — | N<30 fallback |
| /mm/deburr | 19 | ⚠️ empirical_quantiles | 18.11 | — | 11.95 | — | — | N<30 fallback |
| /hw/human_review | 17 | ⚠️ empirical_quantiles | 42.53 | — | 52.98 | — | — | N<30 fallback |
| /hbw/get_empty_bucket | 14 | ⚠️ empirical_quantiles | 39.72 | — | 4.57 | — | — | N<30 fallback |
| /hbw/store | 13 | ⚠️ empirical_quantiles | 38.61 | — | 3.57 | — | — | N<30 fallback |
| /sm/sort | 13 | ⚠️ empirical_quantiles | 13.25 | — | 3.42 | — | — | N<30 fallback |
| /mm/mill | 11 | ⚠️ empirical_quantiles | 9.86 | — | 4.78 | — | — | N<30 fallback |
| /wt/pick_up_and_transport | 29 | ⚠️ empirical_quantiles | 31.66 | — | 2.37 | — | — | N<30 fallback |
| /mm/drill | 8 | ⚠️ triang(loc=6.16, c=0.35, scale=27.58) | 14.91 | 18.62 | 9.17 | — | — | ⚠️ N<10 |
| /ov/temper | 8 | ⚠️ triang(loc=52.30, c=0.01, scale=7.36) | 53.69 | 54.79 | 2.66 | — | — | ⚠️ N<10 |
| /dm/drill | 4 | ⚠️ triang(loc=16.62, c=0.36, scale=26.13) | 27.91 | 28.50 | 10.94 | — | — | ⚠️ N<10 |
| /dm/lower | 4 | ⚠️ triang(loc=14.74, c=0.35, scale=0.47) | 14.94 | 14.95 | 0.24 | — | — | ⚠️ N<10 |
| /pm/punch_gill | 4 | ⚠️ triang(loc=25.10, c=0.80, scale=3.42) | 27.32 | 27.15 | 1.57 | — | — | ⚠️ N<10 |
| /mm/transport_from_to | 3 | ⚠️ triang(loc=13.07, c=0.02, scale=3.27) | 14.18 | 14.18 | 1.87 | — | — | ⚠️ N<10 |
| /dm/cylindrical_drill | 2 | ⚠️ triang(loc=39.98, c=0.50, scale=8.16) | 44.05 | 44.05 | 5.77 | — | — | ⚠️ N<10 |
| /pm/punch_recesses | 2 | ⚠️ triang(loc=24.62, c=0.50, scale=0.17) | 24.70 | 24.70 | 0.12 | — | — | ⚠️ N<10 |
| /pm/punch_ribbing | 2 | ⚠️ triang(loc=24.21, c=0.50, scale=0.44) | 24.43 | 24.43 | 0.31 | — | — | ⚠️ N<10 |

### 2.2 Parametric Fits (Gate Passed)

**Four activities** have N ≥ 30 and pass all gate criteria:

1. **`/hbw/store_empty_bucket`** (N=34): Uniform distribution selected by AIC. Mean error 0.6 %, std error 5.2 %, KS p=0.72. Note: norm, weibull_min, and gamma also passed the gate but had higher AIC.

2. **`/hbw/unload`** (N=35): Triangular distribution selected by AIC. Mean error 1.6 %, std error 5.1 %, KS p=0.20. Failure probability: 5.4 % (2/37 attempts). Note: weibull_min, gamma, and lognorm also passed but had higher AIC.

3. **`/ov/burn`** (N=32): Uniform distribution selected by AIC. Mean error 3.8 %, std error 3.3 %, KS p=0.48. Consistent with the extraction plan's directive to use observed ~31 s mean (fit mean 32.7 s). Note: triang, norm, and gamma also passed.

4. **`/vgr/pick_up_and_transport`** (N=101): Lognormal selected by AIC. Mean error 0.0 %, std error 0.5 %, KS p=0.10. Failure probability: 2.9 % (3/104 attempts). Note: norm, weibull_min, and gamma all had similar AIC but failed the bootstrap KS test (p=0.01).

### 2.3 Empirical Quantile Fallbacks (10 ≤ N < 30)

**Eight activities** fall in the 10–29 range. No parametric fit is trusted at N < 30 per the gate protocol. These use inverse-CDF sampling from the empirical quantile table, which preserves the exact observed mean, spread, and range:

- `/wt/pick_up_and_transport` (N=29): One observation short of N=30. All candidate parametric fits (norm, weibull_min, lognorm, gamma) had excellent moment matches but could not be validated by bootstrap KS at N=29.
- `/sm/transport` (N=19): High variability (CV=0.49) with one outlier at 60.3 s.
- `/mm/deburr` (N=19): High variability (CV=0.66) with one outlier at 67.4 s.
- `/hw/human_review` (N=17): Very high variability (CV=1.25), range 0.8–186.4 s.
- `/hbw/get_empty_bucket` (N=14): Moderate variability (CV=0.12).
- `/hbw/store` (N=13): Low variability (CV=0.09).
- `/sm/sort` (N=13): Moderate variability (CV=0.26).
- `/mm/mill` (N=11): Moderate variability (CV=0.48).

### 2.4 Triangular Fallbacks (N < 10)

**Nine activities** have fewer than 10 observations. These use triangular(min, median, max) as a bounded empirical fallback:

- `/mm/drill` (N=8): Fit mean 18.6 s vs empirical 14.9 s (25 % discrepancy due to median skew).
- `/ov/temper` (N=8): Fit mean 54.8 s vs empirical 53.7 s (2 % discrepancy).
- `/dm/drill` (N=4): Fit mean 28.5 s vs empirical 27.9 s (2 % discrepancy).
- `/dm/lower` (N=4): Fit mean 15.0 s vs empirical 14.9 s (0.1 % discrepancy).
- `/pm/punch_gill` (N=4): Fit mean 27.1 s vs empirical 27.3 s (0.6 % discrepancy).
- `/mm/transport_from_to` (N=3): Fit mean 14.2 s vs empirical 14.2 s (0 % discrepancy).
- `/dm/cylindrical_drill` (N=2): Fit mean 44.1 s vs empirical 44.1 s (0 % discrepancy).
- `/pm/punch_recesses` (N=2): Fit mean 24.7 s vs empirical 24.7 s (0 % discrepancy).
- `/pm/punch_ribbing` (N=2): Fit mean 24.4 s vs empirical 24.4 s (0 % discrepancy).

---

## 3. Resource-Specific Analysis

The extraction plan recommends pooling by activity name (not activity × resource). A resource-specific fit was performed to check for heterogeneity. Key findings:

### 3.1 Significant Resource Differences (flagged)

| Activity | Resource | N | Mean | Std | Pool Mean | Pool Std |
|---|---|---|---|---|---|---|
| /mm/mill | mm_1 | 7 | 6.43 | 0.38 | 9.86 | 4.78 |
| /mm/mill | mm_2 | 4 | 15.86 | 0.72 | — | — |
| /sm/transport | sm_1 | 9 | 25.04 | 13.25 | 20.33 | 9.96 |
| /sm/transport | sm_2 | 10 | 16.09 | 0.54 | — | — |
| /ov/burn | ov_1 | 14 | 28.45 | 5.87 | 31.52 | 6.21 |
| /ov/burn | ov_2 | 18 | 33.90 | 5.50 | — | — |
| /vgr/pick_up_and_transport | vgr_1 | 65 | 37.29 | 16.20 | 38.66 | 13.37 |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 41.12 | 4.55 | — | — |
| /wt/pick_up_and_transport | wt_1 | 14 | 29.58 | 1.13 | 31.66 | 2.37 |
| /wt/pick_up_and_transport | wt_2 | 15 | 33.60 | 1.29 | — | — |

### 3.2 Decision: Keep Pooled Fits

Despite the observed differences, **pooled fits are retained** for the following reasons:

1. **Per-resource N is too small** for reliable parametric fitting (all < 30, most < 15).
2. **The extraction plan explicitly recommends pooling** based on functionally identical resources within each class.
3. **Variant routing is resource-specific** (e.g., WF_101 always uses mm_1, WF_102 always uses mm_2). The pooled distribution is a reasonable approximation when combined with the variant-specific routing.
4. **The pooled empirical quantile tables** preserve the combined variability, which is conservative for simulation purposes.

**Recommendation for future data collection:** If more data becomes available, consider splitting `/mm/mill` and `/sm/transport` into resource-specific distributions, as the mean differences are substantial (mm_1: 6.4 s vs mm_2: 15.9 s; sm_1: 25.0 s vs sm_2: 16.1 s).

---

## 4. Arrival Process

The arrival model uses a **two-regime bursts** structure:

| Parameter | N | Recommended | Emp. mean | Notes |
|---|---|---|---|---|
| burst_size | 12 | categorical({1:0.33, 2:0.25, 3:0.08, 5:0.25, 9:0.08}) | 3.08 | Discrete distribution over observed burst sizes |
| intra_burst_iat | 25 | ⚠️ empirical_quantiles | 1.97 s | N<30 fallback; within-burst spacing |
| inter_burst_gap | 11 | ⚠️ empirical_quantiles | 418.83 s | N<30 fallback; gap between bursts |

**Review:**
- The burst decomposition is consistent with the extraction plan's description of ~3 cases per burst, ~2 s intra-burst spacing, and ~419 s inter-burst gaps.
- Both `intra_burst_iat` and `inter_burst_gap` use empirical quantile tables due to N < 30. This is appropriate given the small sample sizes.
- The `burst_size` categorical distribution is derived from 12 observed bursts. The distribution is heavily weighted toward sizes 1 and 2 (58.3 % combined), with a long tail up to 9.
- **No corrections needed.** The arrivals spec is consistent with the data.

---

## 5. Failure Probabilities

| Activity | Attempts | Failures | Failure probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 5.4 % |
| /vgr/pick_up_and_transport | 104 | 3 | 2.9 % |
| All other activities | — | 0 | 0.0 % |

Both activities with non-zero failure rates use `on_failure: "retry"`. These are consistent with the extraction plan's exclusion of failure-state instances from duration estimation.

---

## 6. Changes Made

**No changes to the spec were necessary.** The existing `activities` and `arrivals` sections were written by the durations and inter-arrival agents respectively, and they are fully consistent with the fresh `fit_activity_durations` results:

- All distribution families match the gate-compliant recommendations.
- All `source` fields correctly reference `fit_activity_durations` (activities) or `extract_inter_arrival_times` (arrivals).
- All `n` values match the observed sample sizes.
- All parametric fits pass the moment/tail/KS gate.
- All fallbacks (empirical_quantiles for 10 ≤ N < 30, triang for N < 10) follow the protocol.

---

## 7. Quality Flags

| Flag | Activities | Concern |
|---|---|---|
| ⚠️ N < 10 | /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing | Very small samples; triangular fallback used. Distributions are approximate. |
| ⚠️ N < 30 | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /wt/pick_up_and_transport | Empirical quantile fallback used. No parametric fit validated. |
| ⚠️ Resource heterogeneity | /mm/mill, /sm/transport, /ov/burn, /vgr/pick_up_and_transport, /wt/pick_up_and_transport | Per-resource means differ substantially. Pooled fits are conservative approximations. |
| ⚠️ High CV | /hw/human_review (CV=1.25), /mm/deburr (CV=0.66), /sm/transport (CV=0.49) | High variability may indicate mixed sub-processes or outliers. |

---

## 8. Conclusion

All 21 activity distributions and 3 arrival parameters have been reviewed against the gate criteria. The spec sections `activities` and `arrivals` are confirmed as correct and consistent with the data. Four activities have validated parametric fits; the remaining 17 use appropriate empirical fallbacks given their sample sizes. The arrival process is modeled as two-regime bursts with empirical quantile tables for intra-burst and inter-burst timing.
