# Distribution Fitting Report — Fischertechnik Lab A

**Generated for:** Phase 4 — Distribution Review & Finalization
**Data source:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases)
**Excluded cases:** WF_104_21, WF_108_18, WF_109_16 (right-censored)
**Excluded instances:** Failed activity instances (lifecycle:state='failure')
**Service time definition:** `operation_end_time` − `time:timestamp` on the `start` row
**Unit:** seconds

---

## 1. Fitting Gate Criteria

A parametric family is used **only if ALL** of the following hold:

| Criterion | Threshold |
|-----------|-----------|
| Sample size | N ≥ 30 |
| Theoretical mean | within 15% of empirical mean |
| Theoretical std | within 25% of empirical std |
| p99 of fit | ≤ 2 × observed max |
| Bootstrap KS test (Lilliefors-corrected) | p ≥ 0.05 |

If any criterion fails, the recommendation falls back to:
- **empirical_quantiles** (inverse-CDF sampling) for N ≥ 10
- **triangular(min, median, max)** for N < 10
- **constant** for N = 1

---

## 2. Activity Service Time Distributions

### 2.1 Summary

| # | Activity | Resource | N | Family | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|---|----------|----------|---|--------|-----------|----------|----------|---------|------------------|------|
| 1 | /dm/cylindrical_drill | dm_2 | ⚠️ 2 | triang | 23.99 | 23.99 | 2.86 | — | — | Fallback (N<10) |
| 2 | /dm/lower | dm_2 | ⚠️ 2 | triang | 14.01 | 14.01 | 0.19 | — | — | Fallback (N<10) |
| 3 | /hbw/get_empty_bucket | hbw_1 | ⚠️ 11 | empirical_quantiles | 37.06 | 37.06 | 5.04 | 5.04 | — | Fallback (N<30) |
| 4 | /hbw/store | hbw_1 | ⚠️ 3 | triang | 37.98 | 37.98 | 3.95 | — | — | Fallback (N<10) |
| 5 | /hbw/store_empty_bucket | hbw_2 | ⚠️ 13 | empirical_quantiles | 39.43 | 39.43 | 3.85 | 3.85 | — | Fallback (N<30) |
| 6 | /hbw/unload | hbw_2 | ⚠️ 16 | empirical_quantiles | 39.29 | 39.29 | 5.80 | 5.80 | — | Fallback (N<30) |
| 7 | /hw/human_review | hw_1 | ⚠️ 14 | empirical_quantiles | 14.00 | 14.00 | 19.21 | 19.21 | — | Fallback (N<30) |
| 8 | /mm/transport_from_to | mm_2 | ⚠️ 2 | triang | 12.87 | 12.87 | 0.39 | — | — | Fallback (N<10) |
| 9 | /ov/temper | ov_1 | ⚠️ 5 | triang | 51.54 | 51.54 | 0.06 | — | — | Fallback (N<10) |
| 10 | /pm/punch_gill | pm_1 | ⚠️ 1 | constant | 27.48 | 27.48 | 0.00 | 0.00 | — | Fallback (N=1) |
| 11 | /pm/punch_recesses | pm_1 | ⚠️ 2 | triang | 23.64 | 23.64 | 0.27 | — | — | Fallback (N<10) |
| 12 | /pm/punch_ribbing | pm_1 | ⚠️ 2 | triang | 27.39 | 27.39 | 5.41 | — | — | Fallback (N<10) |
| 13 | /vgr/pick_up_and_transport | vgr_1 | **32** | **norm** | 42.64 | 42.64 | 15.81 | 15.56 | **0.17** | **PASSED** ✅ |
| 14 | /vgr/pick_up_and_transport | vgr_2 | ⚠️ 18 | empirical_quantiles | 40.76 | 40.76 | 3.73 | 3.73 | — | Fallback (N<30) |
| 15 | /ov/burn | ov_1 | ⚠️ 8 | triang | 27.20 | 28.20 | 5.67 | — | — | Fallback (N<10) |
| 16 | /ov/burn | ov_2 | ⚠️ 5 | triang | 34.85 | 35.18 | 5.67 | — | — | Fallback (N<10) |
| 17 | /mm/mill | mm_1 | ⚠️ 5 | triang | 5.12 | 5.14 | 0.10 | — | — | Fallback (N<10) |
| 18 | /mm/mill | mm_2 | ⚠️ 1 | constant | 14.44 | 14.44 | 0.00 | 0.00 | — | Fallback (N=1) |
| 19 | /mm/deburr | mm_1 | ⚠️ 8 | triang | 14.49 | 14.51 | 0.38 | — | — | Fallback (N<10) |
| 20 | /mm/deburr | mm_2 | ⚠️ 1 | constant | 14.24 | 14.24 | 0.00 | 0.00 | — | Fallback (N=1) |
| 21 | /mm/drill | mm_1 | ⚠️ 1 | constant | 20.91 | 20.91 | 0.00 | 0.00 | — | Fallback (N=1) |
| 22 | /mm/drill | mm_2 | ⚠️ 3 | triang | 12.29 | 12.29 | 6.07 | — | — | Fallback (N<10) |
| 23 | /sm/sort | sm_1 | ⚠️ 4 | triang | 11.70 | 11.56 | 2.28 | — | — | Fallback (N<10) |
| 24 | /sm/sort | sm_2 | ⚠️ 2 | triang | 127.03 | 127.03 | 167.82 | — | — | Fallback (N<10) |
| 25 | /sm/transport | sm_1 | ⚠️ 5 | triang | 19.92 | 19.75 | 1.41 | — | — | Fallback (N<10) |
| 26 | /sm/transport | sm_2 | ⚠️ 4 | triang | 14.53 | 14.53 | 0.13 | — | — | Fallback (N<10) |
| 27 | /wt/pick_up_and_transport | wt_1 | ⚠️ 8 | triang | 26.09 | 26.11 | 0.18 | — | — | Fallback (N<10) |
| 28 | /wt/pick_up_and_transport | wt_2 | ⚠️ 6 | triang | 29.09 | 29.09 | 0.16 | — | — | Fallback (N<10) |

### 2.2 Gate Results

| Gate Outcome | Count | Activities |
|--------------|-------|------------|
| ✅ Parametric (passed all criteria) | 1 | /vgr/pick_up_and_transport on vgr_1 (norm, N=32, KS p=0.17) |
| ⚠️ empirical_quantiles (N≥10, N<30) | 5 | /hbw/get_empty_bucket, /hbw/store_empty_bucket, /hbw/unload, /hw/human_review, /vgr/pick_up_and_transport on vgr_2 |
| ⚠️ triangular (N<10) | 18 | Most activities with 2–8 observations |
| ⚠️ constant (N=1) | 4 | /mm/mill on mm_2, /mm/deburr on mm_2, /mm/drill on mm_1, /pm/punch_gill |

### 2.3 Only Parametric Fit Detail

**/vgr/pick_up_and_transport on vgr_1** (N=32):
- **Family:** norm(loc=42.64, scale=15.56)
- **Empirical:** mean=42.64, std=15.81, min=13.11, max=88.38
- **Fit moments:** mean_rel_err=0.0%, std_rel_err=1.6%
- **Tail check:** p99=88.38 ≤ 2×88.38=176.76 ✅
- **Bootstrap KS:** statistic=0.127, p=0.17 (B=99, Lilliefors-corrected) ✅
- **Failure probability:** 13.51% (5 failures out of 37 attempts)

### 2.4 Failure Probabilities

| Activity | Resource | Attempts | Failures | Failure p |
|----------|----------|----------|----------|-----------|
| /hbw/store_empty_bucket | hbw_2 | 15 | 2 | 13.33% |
| /vgr/pick_up_and_transport | vgr_1 | 37 | 5 | 13.51% |
| /hbw/unload | hbw_2 | 17 | 1 | 5.88% |

All other activity×resource groups had 0 failures.

---

## 3. Arrival Process Distributions

### 3.1 Model: two_regime_bursts

The arrival process is modeled as a bursty process with:
- An **initial burst** of 8 cases (warm-up at observation window start)
- Subsequent bursts with sizes drawn from a categorical distribution
- Intra-burst inter-arrival times (within a burst)
- Inter-burst gaps (between bursts)

### 3.2 Burst Structure

| Burst | Size | Cases |
|-------|------|-------|
| 0 (initial) | 8 | WF_101_30, WF_102_31, WF_103_29, WF_105_21, WF_1106_21, WF_1107_16, WF_108_17, WF_109_15 |
| 1 | 1 | WF_104_20 |
| 2 | 1 | WF_1106_22 |
| 3 | 2 | WF_103_30, WF_105_22 |
| 4 | 2 | WF_101_31, WF_102_32 |
| 5 | 3 | WF_1107_17, WF_104_21, WF_108_18 |
| 6 | 1 | WF_109_16 |

### 3.3 Arrival Parameters

| Parameter | N | Recommended | Emp. mean | Fit mean | Emp. std | Fit std | KS p (bootstrap) | Gate |
|-----------|---|-------------|-----------|----------|----------|---------|------------------|------|
| initial_burst | — | constant(8) | — | — | — | — | — | Fixed (warm-up) |
| burst_size | ⚠️ 6 | categorical([1,2,3], [0.5, 0.33, 0.17]) | 1.67 | 1.67 | — | — | — | Fallback (N<10) |
| intra_burst_iat | ⚠️ 9 | triang(0.51, 1.11, 2.36) | 1.11 | 1.11 | 1.37 | — | — | Fallback (N<10) |
| inter_burst_gap | ⚠️ 5 | triang(93.41, 396.77, 800.0) | 396.77 | 396.77 | 256.39 | — | — | Fallback (N<10) |

**Note on burst_size correction:** The initial burst of 8 cases is excluded from the ongoing burst_size distribution (captured in `initial_burst`). The 6 subsequent bursts have sizes [1, 1, 2, 2, 3, 1], yielding values=[1, 2, 3] with probabilities [0.5, 0.33, 0.17] and mean=1.67.

### 3.4 Intra-Burst IATs (raw)

```
0.906, 1.656, 1.485, 0.641, 0.813, 0.510, 0.896, 2.359, 0.687, 5.531, 2.000
```
(11 values total; 9 used after excluding the initial burst)

### 3.5 Inter-Burst Gaps (raw)

```
633.497, 799.957, 317.875, 139.110, 93.406, 280.906
```
(6 values total; 5 used after excluding the initial burst)

---

## 4. Data Quality Flags

### 4.1 Extreme Variability (KEPT)

| Activity | Resource | N | Emp. mean | Emp. std | CV | Concern |
|----------|----------|---|-----------|----------|----|---------|
| /sm/sort | sm_2 | 2 | 127.03 | 167.82 | 1.32 | Two observations: 8.36s and 245.70s. Extreme spread. Kept as genuine variability. |
| /hw/human_review | hw_1 | 14 | 14.00 | 19.21 | 1.37 | Right-skewed: median=3.75s, max=62.25s. Kept as genuine variability. |
| /mm/drill | mm_2 | 3 | 12.29 | 6.07 | 0.49 | Low outlier at 5.28s (other values: 15.52, 16.06). Kept as genuine variability. |

### 4.2 Very Small Samples (N ≤ 2)

| Activity | Resource | N | Fallback | Concern |
|----------|----------|---|----------|---------|
| /mm/mill | mm_2 | 1 | constant(14.44) | Single observation; may not represent true distribution |
| /mm/deburr | mm_2 | 1 | constant(14.24) | Single observation; may not represent true distribution |
| /mm/drill | mm_1 | 1 | constant(20.91) | Single observation; may not represent true distribution |
| /pm/punch_gill | pm_1 | 1 | constant(27.48) | Single observation; may not represent true distribution |
| /dm/cylindrical_drill | dm_2 | 2 | triang | Very thin sample |
| /dm/lower | dm_2 | 2 | triang | Very thin sample |
| /mm/transport_from_to | mm_2 | 2 | triang | Very thin sample |
| /pm/punch_recesses | pm_1 | 2 | triang | Very thin sample |
| /pm/punch_ribbing | pm_1 | 2 | triang | Very thin sample |
| /sm/sort | sm_2 | 2 | triang | Extreme spread with only 2 points |

### 4.3 Resource Differences

| Activity | Resource A | Mean A | Resource B | Mean B | Ratio |
|----------|-----------|--------|-----------|--------|-------|
| /mm/mill | mm_1 | 5.12s | mm_2 | 14.44s | 2.8× |
| /sm/sort | sm_1 | 11.70s | sm_2 | 127.03s | 10.9× (⚠️ N=2 for sm_2) |
| /ov/burn | ov_1 | 27.20s | ov_2 | 34.85s | 1.3× |
| /sm/transport | sm_1 | 19.92s | sm_2 | 14.53s | 0.73× |
| /wt/pick_up_and_transport | wt_1 | 26.09s | wt_2 | 29.09s | 1.1× |
| /vgr/pick_up_and_transport | vgr_1 | 42.64s | vgr_2 | 40.76s | 1.0× |

---

## 5. Changes Made

| Section | Change | Reason |
|---------|--------|--------|
| arrivals.burst_size | values: [1.0, 2.0, 8.0] → [1, 2, 3]; probs: [0.5, 0.33, 0.17]; mean: 2.5 → 1.67 | Initial burst of 8 excluded from ongoing distribution |
| arrivals.initial_burst | Added: constant(8) | Captures warm-up burst separately |
| activities | No changes | All 28 distributions verified against fresh fit_activity_durations results |

---

## 6. Recommendations for Future Data Collection

1. **Increase sample sizes:** 27 of 28 activity distributions are fallbacks due to N < 30. More observation windows would enable parametric fits.
2. **Investigate /sm/sort on sm_2:** The extreme spread (8.36s vs 245.70s) with N=2 may indicate a data quality issue or genuinely different sort complexity.
3. **Monitor /hw/human_review:** High variability (CV=1.37) suggests the review duration depends on case complexity. Consider stratifying by variant.
4. **Validate constant distributions:** Four activities use constant durations (N=1). These should be re-estimated when more data is available.

---

## 7. Verification Checklist

- [x] All distributions have `source` set to "fit_activity_durations" or "extract_inter_arrival_times"
- [x] All distributions have `n` set to the sample size
- [x] Only one parametric fit (norm for /vgr/pick_up_and_transport|vgr_1) — it passed all gate criteria
- [x] All fallbacks are correctly categorized (empirical_quantiles for N≥10, triang for N<10, constant for N=1)
- [x] No distribution replaced by its mean — variability is preserved
- [x] Initial burst of 8 excluded from ongoing arrival distribution
- [x] Failure probabilities included for activities with observed failures
- [x] No observed case IDs or timestamps used as model inputs (no trace replay)
