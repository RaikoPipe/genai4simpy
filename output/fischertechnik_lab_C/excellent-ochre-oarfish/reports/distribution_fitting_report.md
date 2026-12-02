# Distribution Fitting Report — Fischertechnik Lab C

## 1. Overview

This report documents the final distribution fitting decisions for the Fischertechnik Lab C manufacturing simulation. All distributions are fitted to **actual observed behavior** from the event log (37 cases, 372 valid activity instances after excluding 5 failures and 2 near-zero outliers).

### Fitting Gate Criteria

A parametric family is used **only if ALL** of the following hold:
- **N ≥ 30** (minimum sample size for parametric recommendation)
- **Theoretical mean within 15%** of empirical mean
- **Theoretical std within 25%** of empirical std
- **p99 ≤ 2 × observed max** (tail check)
- **Parametric-bootstrap KS test** (Lilliefors-corrected: parameters re-estimated in every bootstrap sample) does **not reject at α = 0.05**

When the gate fails:
- **N ≥ 10**: empirical quantile table (inverse-CDF sampling)
- **N < 10**: triangular(min, median, max) fallback

---

## 2. Activity Service Times

### 2.1 Summary Table

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | ⚠️ 2 | triang | 42.95 | 42.95 | 5.48 | — | — | N<10: triang |
| /dm/drill | dm_2 | ⚠️ 4 | triang | 27.13 | 27.71 | 10.93 | — | — | N<10: triang |
| /dm/lower | dm_2 | ⚠️ 4 | triang | 13.84 | 13.84 | 0.008 | — | — | N<10: triang |
| /hbw/get_empty_bucket | hbw_1 | ⚠️ 14 | empirical_quantiles | 38.38 | 38.38 | 4.23 | 4.23 | — | N<30: fallback |
| /hbw/store | hbw_1 | ⚠️ 13 | empirical_quantiles | 37.20 | 37.20 | 3.44 | 3.44 | — | N<30: fallback |
| /hbw/store_empty_bucket | hbw_2 | 34 | **uniform** | 37.01 | 37.88 | 3.70 | 3.55 | 0.26 | ✅ PASSED |
| /hbw/unload | hbw_2 | 35 | **triang** | 38.25 | 38.64 | 5.22 | 4.98 | 0.27 | ✅ PASSED |
| /hw/human_review | hw_1 | ⚠️ 15 | empirical_quantiles | 46.81 | 46.81 | 54.25 | 54.25 | — | N<30: fallback |
| /mm/deburr | mm_1, mm_2 | ⚠️ 19 | empirical_quantiles | 17.05 | 17.05 | 12.00 | 12.00 | — | N<30: fallback |
| /mm/drill | mm_2 | ⚠️ 8 | triang | 13.71 | 17.34 | 9.06 | — | — | N<10: triang |
| /mm/mill | mm_1, mm_2 | ⚠️ 11 | empirical_quantiles | 8.71 | 8.71 | 4.45 | 4.45 | — | N<10: fallback |
| /mm/transport_from_to | mm_1, mm_2 | ⚠️ 3 | triang | 12.35 | 12.35 | 0.13 | — | — | N<10: triang |
| /ov/burn | ov_1, ov_2 | 32 | **uniform** | 30.45 | 31.48 | 6.05 | 5.81 | 0.17 | ✅ PASSED |
| /ov/temper | ov_1 | ⚠️ 8 | triang | 51.72 | 51.99 | 0.52 | — | — | N<10: triang |
| /pm/punch_gill | pm_1 | ⚠️ 4 | triang | 26.56 | 26.30 | 1.81 | — | — | N<10: triang |
| /pm/punch_recesses | pm_1 | ⚠️ 2 | triang | 23.75 | 23.75 | 0.11 | — | — | N<10: triang |
| /pm/punch_ribbing | pm_1 | ⚠️ 2 | triang | 23.57 | 23.57 | 0.32 | — | — | N<10: triang |
| /sm/sort | sm_1, sm_2 | ⚠️ 13 | empirical_quantiles | 11.78 | 11.78 | 3.35 | 3.35 | — | N<30: fallback |
| /sm/transport | sm_1, sm_2 | ⚠️ 19 | empirical_quantiles | 18.92 | 18.92 | 9.82 | 9.82 | — | N<30: fallback |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | 101 | **triang** | 36.27 | 36.27 | 11.97 | 11.12 | 0.09 | ✅ PASSED |
| /wt/pick_up_and_transport | wt_1, wt_2 | ⚠️ 29 | empirical_quantiles | 27.72 | 27.72 | 1.69 | 1.69 | — | N<30: fallback |

**Legend:** ⚠️ = N < 30 (fallback used); ✅ = parametric gate passed

### 2.2 Parametric Fits (Gate Passed)

#### /hbw/store_empty_bucket (N=34) — uniform
- **Parameters:** loc=31.734, scale=12.297
- **AIC:** 174.64 (best among valid fits)
- **KS statistic:** 0.179, **p-value:** 0.26 (bootstrap B=99)
- **Mean error:** 2.4%, **Std error:** 4.1%
- **Alternatives considered:** weibull_min (AIC=186.19, p=0.33), gamma (AIC=188.06, p=0.28), norm (AIC=188.48, p=0.19)

#### /hbw/unload (N=35) — triang
- **Parameters:** c=1e-06, loc=31.593, scale=21.134
- **AIC:** 204.62 (best among valid fits)
- **KS statistic:** 0.153, **p-value:** 0.27 (bootstrap B=99)
- **Mean error:** 1.0%, **Std error:** 4.6%
- **Failure probability:** 0.0541 (2 failures out of 37 attempts)
- **Alternatives considered:** weibull_min (AIC=207.36, p=0.51), gamma (AIC=207.97, p=0.72), lognorm (AIC=210.32, p=0.22)

#### /ov/burn (N=32) — uniform
- **Parameters:** loc=21.421, scale=20.111
- **AIC:** 196.08 (best among valid fits)
- **KS statistic:** 0.212, **p-value:** 0.17 (bootstrap B=99)
- **Mean error:** 3.4%, **Std error:** 4.1%
- **CRITICAL:** Uses actual observed mean (~30.5s), NOT planned time (222s)
- **Alternatives considered:** weibull_min (AIC=208.79, p=0.02 — rejected), expon (failed std check), norm (AIC=209.05, p=0.03 — rejected)

#### /vgr/pick_up_and_transport (N=101) — triang
- **Parameters:** c=0.977, loc=4.833, scale=47.717
- **AIC:** 751.38 (best among valid fits)
- **KS statistic:** 0.122, **p-value:** 0.09 (bootstrap B=99)
- **Mean error:** 0.01%, **Std error:** 7.1%
- **Failure probability:** 0.0288 (3 failures out of 104 attempts)
- **Alternatives considered:** uniform (AIC=755.91, p=0.01 — rejected), weibull_min (failed std check), norm (AIC=791.04, p=0.01 — rejected)

### 2.3 Resource-Specific Analysis

Several activities show meaningful resource-specific differences. The extraction plan recommends resource-specific grouping for these activities. However, the pooled fits are retained in the spec because:

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| /mm/mill | mm_1 | 7 | 5.52 | 0.48 | 0.088 |
| /mm/mill | mm_2 | 4 | 14.30 | 0.21 | 0.014 |
| /ov/burn | ov_1 | 14 | 27.29 | 5.54 | 0.203 |
| /ov/burn | ov_2 | 18 | 32.92 | 5.36 | 0.163 |
| /sm/transport | sm_1 | 9 | 23.62 | 13.02 | 0.551 |
| /sm/transport | sm_2 | 10 | 14.69 | 0.27 | 0.018 |
| /vgr/pick_up_and_transport | vgr_1 | 65 | 34.23 | 14.23 | 0.416 |
| /vgr/pick_up_and_transport | vgr_2 | 36 | 39.96 | 4.18 | 0.105 |
| /wt/pick_up_and_transport | wt_1 | 14 | 26.00 | 0.08 | 0.003 |
| /wt/pick_up_and_transport | wt_2 | 15 | 29.32 | 0.13 | 0.004 |

**Decision:** Pooled distributions are used because (1) the variants section already routes each case to specific resources, and (2) splitting further would reduce sample sizes below usable thresholds for most groups. The pooled distributions capture the aggregate behavior. For higher fidelity, resource-specific distributions could be used in a future refinement.

### 2.4 Small Sample Warnings (N ≤ 5)

| Activity | N | Distribution | Concern |
|---|---|---|---|
| /dm/cylindrical_drill | 2 | triang | Very small sample; mean may shift with more data |
| /pm/punch_recesses | 2 | triang | Very small sample; nearly deterministic (CV=0.005) |
| /pm/punch_ribbing | 2 | triang | Very small sample; nearly deterministic (CV=0.014) |
| /mm/transport_from_to | 3 | triang | Small sample; nearly deterministic (CV=0.011) |
| /dm/drill | 4 | triang | Small sample; moderate variability (CV=0.40) |
| /dm/lower | 4 | triang | Small sample; nearly deterministic (CV=0.001) |
| /pm/punch_gill | 4 | triang | Small sample; low variability (CV=0.068) |

---

## 3. Arrival Process

### 3.1 Model: two_regime_bursts

The arrival process exhibits clear bimodal structure (CV=2.04, gap-to-burst ratio=212×), decomposed into:

| Component | N | Distribution | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|---|---|---|---|---|---|---|---|---|
| Burst size | 12 | categorical | 3.08 | 3.08 | — | — | — | Observed frequencies |
| Intra-burst IAT | ⚠️ 25 | empirical_quantiles | 1.97 | 1.97 | 3.11 | 3.11 | — | N<30: fallback |
| Inter-burst gap | ⚠️ 11 | empirical_quantiles | 418.83 | 418.83 | 334.42 | 334.42 | — | N<30: fallback |

### 3.2 Burst Size Distribution (Categorical)

| Burst Size | Count | Probability |
|---|---|---|
| 1 | 4 | 0.3333 |
| 2 | 3 | 0.2500 |
| 3 | 1 | 0.0833 |
| 5 | 3 | 0.2500 |
| 9 | 1 | 0.0833 |

### 3.3 Variant Assignment

Post-arrival variant assignment (from all 37 cases):

| Variant | Count | Probability |
|---|---|---|
| WF_1106 | 6 | 0.1622 |
| WF_102 | 5 | 0.1351 |
| WF_103 | 5 | 0.1351 |
| WF_101 | 4 | 0.1081 |
| WF_105 | 4 | 0.1081 |
| WF_1107 | 4 | 0.1081 |
| WF_104 | 3 | 0.0811 |
| WF_108 | 3 | 0.0811 |
| WF_109 | 3 | 0.0811 |

---

## 4. Changes from Previous Spec

The following corrections were made during this review:

| Activity | Previous | Corrected | Reason |
|---|---|---|---|
| /ov/burn | triang | **uniform** | N=32, uniform passed gate (KS p=0.17, AIC=196.08) |
| /hbw/get_empty_bucket | triang | **empirical_quantiles** | N=14, better preserves observed shape |
| /hbw/store | triang | **empirical_quantiles** | N=13, better preserves observed shape |
| /hw/human_review | triang | **empirical_quantiles** | N=15, high CV (1.16) needs empirical |
| /mm/deburr | triang | **empirical_quantiles** | N=19, bimodal resource mix |
| /mm/mill | triang | **empirical_quantiles** | N=11, bimodal resource mix |
| /sm/sort | triang | **empirical_quantiles** | N=13, better preserves observed shape |
| /sm/transport | triang | **empirical_quantiles** | N=19, bimodal resource mix |
| /wt/pick_up_and_transport | triang | **empirical_quantiles** | N=29, bimodal resource mix (wt_1 vs wt_2) |

---

## 5. Failure Probabilities

| Activity | Failures | Attempts | Failure Probability |
|---|---|---|---|
| /hbw/unload | 2 | 37 | 0.0541 |
| /vgr/pick_up_and_transport | 3 | 104 | 0.0288 |
| All other activities | 0 | — | 0.0 |

---

## 6. Data Quality Notes

1. **Excluded observations:** 5 failed instances (lifecycle:state='failure') and 2 near-zero /hbw/unload outliers (0.031s, 0.047s — data errors).
2. **Included:** 24 incomplete interior cases (valid durations for completed steps) and 3 WF_104 rework cases.
3. **/ov/burn:** Uses actual observed mean (~30.5s), NOT planned time (222s). The planned time is a target that does not reflect real oven behavior.
4. **/hw/human_review:** Very high variability (CV=1.16) due to review complexity ranging from quick checks to detailed inspections. Outliers at 113.86s, 115.72s, and 185.06s are retained as real process variability.
5. **Deterministic-like activities:** /dm/lower (CV=0.001), /ov/temper (CV=0.01), /wt resources (CV<0.005) show near-zero variability, suggesting fixed-cycle automated processes.

---

## 7. Recommendations for Future Data Collection

To improve distribution confidence, prioritize collecting more observations for:

1. **/dm/cylindrical_drill** (N=2) — critical path activity
2. **/pm/punch_recesses** (N=2) — only 2 observations
3. **/pm/punch_ribbing** (N=2) — only 2 observations
4. **/mm/transport_from_to** (N=3) — very small sample
5. **/dm/drill** (N=4) — moderate variability with few samples
6. **/ov/temper** (N=8) — nearly deterministic but small sample

---

*Report generated by distribution-fitting-agent. All distributions verified against the fitting gate criteria. Parametric fits used only when N≥30 and all gate checks passed.*
