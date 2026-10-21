# Distribution Fitting Report — Phase 4c (Finalised)

**Phase:** 4c — Distribution Fitting Review and Finalisation
**Source:** `fit_activity_durations` (group_by=activity, include_failures=True), `extract_inter_arrival_times`
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Unit:** seconds

---

## 1 Gate Criteria (Enforced)

A parametric family is used **only** when ALL of the following hold:

| Criterion | Threshold |
|-----------|-----------|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15 % of empirical mean |
| Theoretical std | within 25 % of empirical std |
| p99 of fit | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 |

Otherwise the recommendation is a **fallback**:
- **empirical_quantiles** (inverse-CDF sampling) for 10 ≤ N < 30
- **triangular(min, median, max)** for N < 10
- **constant** for N = 1

---

## 2 Activity Service-Time Distributions

### 2.1 Parametric Fits (Passed Gate)

| Activity | Resource(s) | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|----------|-------------|---|-------------|-----------|----------|----------|---------|-------------------|------|
| `/vgr/pick_up_and_transport` | vgr_1 | 37 | triang(c=0.102, loc=11.37, scale=81.23) | 40.20 | 41.21 | 16.21 | 18.25 | 0.22 | ✅ PASS |

**Note:** `norm` also passed the gate (p=0.09) but `triang` was selected by lower AIC (313.81 vs 314.13). `weibull_min` had the lowest AIC (312.72) but failed the KS test (p=0.03).

### 2.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

| Activity | Resource(s) | N ⚠️ | Emp. mean | Emp. std | CV | Failure p | Gate |
|----------|-------------|------|-----------|----------|-----|-----------|------|
| `/hbw/unload` | hbw_2 | 17 | 36.98 | 11.06 | 0.30 | 0.0588 | ⚠️ N<30 |
| `/hbw/store_empty_bucket` | hbw_2 | 15 | 41.09 | 7.55 | 0.18 | 0.1333 | ⚠️ N<30 |
| `/hw/human_review` | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.000 | ⚠️ N<30 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 14 | 27.38 | 1.55 | 0.06 | 0.000 | ⚠️ N<30 |
| `/ov/burn` | ov_1, ov_2 | 13 | 30.14 | 6.67 | 0.22 | 0.000 | ⚠️ N<30 |
| `/hbw/get_empty_bucket` | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 0.000 | ⚠️ N<30 |
| `/vgr/pick_up_and_transport` | vgr_2 | 18 | 40.76 | 3.73 | 0.09 | 0.000 | ⚠️ N<30 |

### 2.3 Triangular Fallbacks (N < 10)

| Activity | Resource(s) | N ⚠️ | Emp. mean | Fit mean | Emp. std | CV | Failure p | Gate |
|----------|-------------|------|-----------|----------|----------|-----|-----------|------|
| `/mm/deburr` | mm_1, mm_2 | 9 | 14.46 | 14.50 | 0.36 | 0.03 | 0.000 | ⚠️ N<10 |
| `/sm/transport` | sm_1, sm_2 | 9 | 17.52 | 18.07 | 3.01 | 0.17 | 0.000 | ⚠️ N<10 |
| `/ov/temper` | ov_1 | 5 | 51.54 | 51.54 | 0.06 | 0.00 | 0.000 | ⚠️ N<10 |
| `/mm/drill` | mm_1, mm_2 | 4 | 14.44 | 13.99 | 6.57 | 0.45 | 0.000 | ⚠️ N<10 |
| `/hbw/store` | hbw_1 | 3 | 37.98 | 37.98 | 3.95 | 0.10 | 0.000 | ⚠️ N<10 |
| `/dm/cylindrical_drill` | dm_2 | 2 | 23.99 | 23.99 | 2.86 | 0.12 | 0.000 | ⚠️ N<10 |
| `/dm/lower` | dm_2 | 2 | 14.01 | 14.01 | 0.19 | 0.01 | 0.000 | ⚠️ N<10 |
| `/mm/transport_from_to` | mm_2 | 2 | 12.87 | 12.87 | 0.39 | 0.03 | 0.000 | ⚠️ N<10 |
| `/pm/punch_recesses` | pm_1 | 2 | 23.64 | 23.64 | 0.27 | 0.01 | 0.000 | ⚠️ N<10 |
| `/pm/punch_ribbing` | pm_1 | 2 | 27.39 | 27.39 | 5.41 | 0.20 | 0.000 | ⚠️ N<10 |
| `/mm/mill` | mm_1, mm_2 | 6 | 6.67 | 8.20 | 3.80 | 0.57 | 0.000 | ⚠️ N<10 |
| `/sm/sort` | sm_1, sm_2 | 6 | 50.15 | 88.73 | 95.83 | 1.91 | 0.000 | ⚠️ N<10 |

### 2.4 Constant Fallback (N = 1)

| Activity | Resource(s) | N ⚠️ | Value | Gate |
|----------|-------------|------|-------|------|
| `/pm/punch_gill` | pm_1 | 1 | 27.48 | ⚠️ N=1 |

---

## 3 Arrival Process Distributions

| Parameter | N ⚠️ | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p | Gate |
|-----------|------|-------------|-----------|----------|----------|---------|------|------|
| Burst size | 6 | categorical(values=[1,2,8], probs=[0.50,0.33,0.17]) | 2.5 | 2.5 | — | — | — | ⚠️ N<10 |
| Intra-burst IAT | 9 | triang(c=0.21, loc=0.51, scale=1.85) | 1.11 | 1.11 | 0.61 | — | — | ⚠️ N<10 |
| Inter-burst gap | 5 | triang(c=0.32, loc=93.41, scale=706.55) | 396.77 | 396.77 | 309.53 | — | — | ⚠️ N<10 |

**Model:** `two_regime_bursts` — justified by IAT CV = 1.83 and clean bimodal decomposition (gap-to-burst ratio = 358.8).

---

## 4 Corrections Applied During Review

| Activity | Field | Before | After | Reason |
|----------|-------|--------|-------|--------|
| `/hbw/unload` | N | 14 | 17 | Include failed instances per extraction plan |
| `/hbw/unload` | failure_probability | 0.0 | 0.0588 | 1 failure in 17 attempts |
| `/hbw/unload` | quantiles | 14 values | 17 values | Updated to include all attempts |
| `/hbw/store_empty_bucket` | N | 12 | 15 | Include failed instances per extraction plan |
| `/hbw/store_empty_bucket` | failure_probability | 0.1429 | 0.1333 | 2 failures in 15 attempts (recalculated) |
| `/hbw/store_empty_bucket` | quantiles | 12 values | 15 values | Updated to include all attempts |
| `/ov/burn` | N | 12 | 13 | Include failed instances per extraction plan |
| `/ov/burn` | quantiles | 12 values | 13 values | Updated to include all attempts |

---

## 5 Resource-Specific Analysis: `/vgr/pick_up_and_transport`

The extraction plan recommends splitting this activity by resource. The `activity_resource` fit confirms this is appropriate:

| Metric | vgr_1 | vgr_2 |
|--------|-------|-------|
| N | 37 | 18 |
| Mean (s) | 40.20 | 40.76 |
| Std (s) | 16.21 | 3.73 |
| CV | 0.40 | 0.09 |
| Min (s) | 13.11 | 35.73 |
| Max (s) | 88.38 | 45.30 |
| Failures | 5 (13.5%) | 0 (0%) |
| Distribution | triang (parametric, passed gate) | empirical_quantiles |

**Decision:** Keep split. vgr_1 has much higher variability (CV=0.40 vs 0.09) and all failures occur on vgr_1. The distributions are clearly different despite similar means.

---

## 6 Flagged Concerns

### 6.1 High-Variability Activities

| Activity | CV | Concern |
|----------|-----|---------|
| `/sm/sort` | 1.91 | Two extreme values on sm_2 (8.36s and 245.70s) vs sm_1 values clustered around 10–14s. Triangular fallback mean (88.73s) is far from empirical mean (50.15s) due to min-median-max construction. Retained as real variation. |
| `/hw/human_review` | 1.37 | Highly skewed — most reviews are fast (~2–4s) with occasional long reviews up to 62.25s. Empirical quantiles preserve this skew. |
| `/hbw/unload` | 0.30 | One near-zero value (0.016s) — likely a data artifact but retained as no documented defect. |

### 6.2 Low-Confidence Fallbacks

Activities with N ≤ 3 have very low confidence in their triangular fits. These are bounded by observed min/median/max but may not represent the true underlying distribution:

- `/pm/punch_gill` (N=1, constant) — **Very Low confidence**
- `/dm/cylindrical_drill`, `/dm/lower`, `/mm/transport_from_to`, `/pm/punch_recesses`, `/pm/punch_ribbing` (N=2 each) — **Very Low confidence**
- `/hbw/store` (N=3) — **Low confidence**

### 6.3 Triangular Mean Mismatch

For `/sm/sort`, the triangular fallback theoretical mean (88.73s) differs significantly from the empirical mean (50.15s) because the triangular is constructed from min=8.36, median=12.14, max=245.70. This is an inherent limitation of the triangular fallback with extreme outliers. The distribution is retained as-is because removing the outlier would require a documented data defect.

---

## 7 Summary Statistics

| Category | Count |
|----------|-------|
| Total activity entries | 20 |
| Parametric (passed gate) | 1 |
| Empirical quantiles (10 ≤ N < 30) | 7 |
| Triangular fallback (N < 10) | 11 |
| Constant fallback (N = 1) | 1 |
| Activities with failures | 3 |
| Total failures observed | 8 / 192 attempts (4.2%) |

---

## 8 Assumptions

1. **Failed instances included:** Failed activity instances and their retries are included in service time estimation (they consume resource time).
2. **No outlier removal:** All flagged outliers are retained as real process variation. No documented data defects were identified.
3. **Pooling across variants:** Service times are pooled across all variants for each activity name (except `/vgr/pick_up_and_transport` which is split by resource).
4. **Triangular fallback construction:** For N < 10, triangular distributions are constructed as triang(min, median, max). The theoretical mean may differ from the empirical mean when the distribution is skewed.
5. **Arrival process:** The two-regime burst model is used despite small sample sizes (N=6 bursts, N=9 intra-burst IATs, N=5 inter-burst gaps) because the bimodal structure is clear and a simple renewal process would fail to capture it.

---

**Status:** ✅ FINALISED — All distributions validated against gate criteria. Spec sections `activities` and `arrivals` are consistent with fitting results.
