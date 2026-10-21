# Durations & Processing Times Report

**Generated:** 2025-07-09
**Data:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants)
**Observation window:** 2021-07-06 15:08:27 → 16:01:51 UTC (~53.4 min)
**Unit:** seconds

---

## 1 Methodology

Service time is computed as `operation_end_time − time:timestamp` on the `start` row (lifecycle:transition='start'). This excludes queueing/waiting time and captures only the active processing duration.

Distribution fitting follows a three-tier gate:
1. **n ≥ 30:** Parametric fit (norm, gamma, weibull_min, lognorm, uniform, triang) selected by AIC, validated by moment/tail gate and bootstrap KS test (B=99).
2. **10 ≤ n < 30:** Empirical quantile table (inverse-CDF sampling).
3. **n < 10:** Triangular fallback bounded by (min, median, max).
4. **n = 1:** Constant.

Right-censored cases (WF_104_21, WF_108_18, WF_109_16) are excluded from routing estimation but their **completed** activity durations are retained.

---

## 2 Service Time Statistics by Activity

| Activity | Resource(s) | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|----------|-------------|---|----------|---------|-----|---------|------------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | dm_2 | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 23.99 | 26.02 | triang | 0.000 |
| /dm/lower | dm_2 | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.01 | 14.14 | triang | 0.000 |
| /hbw/get_empty_bucket | hbw_1 | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 36.22 | 48.59 | empirical_quantiles | 0.000 |
| /hbw/store | hbw_1 | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 36.97 | 42.34 | triang | 0.000 |
| /hbw/store_empty_bucket | hbw_2 | 13 | 39.43 | 3.85 | 0.10 | 32.64 | 40.66 | 44.87 | empirical_quantiles | 0.133 |
| /hbw/unload | hbw_2 | 16 | 39.29 | 5.80 | 0.15 | 32.74 | 38.43 | 52.25 | empirical_quantiles | 0.000 |
| /hw/human_review | hw_1 | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 3.75 | 62.25 | empirical_quantiles | 0.000 |
| /mm/deburr | mm_1, mm_2 | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 14.41 | 15.05 | triang | 0.000 |
| /mm/drill | mm_1, mm_2 | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 15.79 | 20.91 | triang | 0.000 |
| /mm/mill | mm_1, mm_2 | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 5.10 | 14.44 | triang | 0.000 |
| /mm/transport_from_to | mm_2 | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 12.87 | 13.14 | triang | 0.000 |
| /ov/burn | ov_1, ov_2 | 13 | 30.14 | 6.67 | 0.22 | 21.42 | 31.56 | 41.78 | empirical_quantiles | 0.000 |
| /ov/temper | ov_1 | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.55 | 51.61 | triang | 0.000 |
| /pm/punch_gill | pm_1 | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | 27.48 | constant | 0.000 |
| /pm/punch_recesses | pm_1 | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.64 | 23.83 | triang | 0.000 |
| /pm/punch_ribbing | pm_1 | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 27.39 | 31.22 | triang | 0.000 |
| /sm/sort | sm_1, sm_2 | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 12.14 | 245.70 | triang | 0.000 |
| /sm/transport | sm_1, sm_2 | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 18.25 | 21.58 | triang | 0.000 |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | 50 | 41.97 | 12.80 | 0.30 | 13.11 | 42.79 | 88.38 | empirical_quantiles | 0.091 |
| /wt/pick_up_and_transport | wt_1, wt_2 | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 26.36 | 29.24 | empirical_quantiles | 0.000 |

**Total completed instances:** 184 (success) + 8 (failure) = 192
**Durations fitted from:** 184 successful completions (failures excluded from duration fitting)

---

## 3 Failure Analysis

### 3.1 Failure Summary

| Activity | Resource | Attempts | Failures | Failure Rate | Status Code |
|----------|----------|----------|----------|-------------|-------------|
| /hbw/store_empty_bucket | hbw_2 | 15 | 2 | 13.3% | 418 |
| /vgr/pick_up_and_transport | vgr_1 | 37 | 5 | 13.5% | 418 |
| /hbw/unload | hbw_2 | 17 | 1 | 5.9% | 401 |
| **Total** | — | **192** | **8** | **4.2%** | — |

### 3.2 Failure Details

| Case | Activity | Resource | Status Code | Meaning |
|------|----------|----------|-------------|---------|
| WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 | Precondition not met |
| WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 | Precondition not met |
| WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 | Precondition not met |
| WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 | Precondition not met |
| WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 | Precondition not met |
| WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 | Precondition not met |
| WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 | Precondition not met |
| WF_108_18 | /hbw/unload | hbw_2 | 401 | Not authorised |

**Key observations:**
- 7 of 8 failures are status 418 (precondition not met); 1 is status 401 (not authorised).
- All /vgr/pick_up_and_transport failures occur on vgr_1 (post-processing side), never on vgr_2.
- /hbw/store_empty_bucket failures (2/15 = 13.3%) are the highest per-activity failure rate.
- Failure probabilities are included in the spec activities section and modelled with `on_failure: retry`.

---

## 4 Resource-Specific Analysis: /vgr/pick_up_and_transport

The extraction plan requested splitting this activity by resource. Results:

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Distribution | Failures |
|----------|---|----------|---------|-----|---------|---------|--------------|----------|
| vgr_1 | 32 | 42.64 | 15.81 | 0.37 | 13.11 | 88.38 | norm (μ=42.64, σ=15.56) | 5 |
| vgr_2 | 18 | 40.76 | 3.73 | 0.09 | 35.73 | 45.30 | empirical_quantiles | 0 |

**Decision:** A single combined distribution (empirical_quantiles, n=49) is used in the spec because:
1. The variant routing references `/vgr/pick_up_and_transport` as a single activity name with resource selection determined by the routing table.
2. The combined distribution captures the pooled variability from both transport legs.
3. The vgr_1 norm fit (n=32) passed the bootstrap KS test (p=0.17), but vgr_2 (n=18) did not reach the n≥30 threshold for parametric fitting.

---

## 5 Notable Outliers (Retained)

| Activity | Resource | Duration (s) | Context |
|----------|----------|-------------|---------|
| /sm/sort | sm_2 | 245.70 | Extreme value vs sm_1 range (8.58–13.95s). No data defect identified; retained as real variability. |
| /hw/human_review | hw_1 | 62.25 | High CV (1.37) driven by right-skewed distribution. Most reviews are fast (median 3.75s) with occasional long reviews. |
| /vgr/pick_up_and_transport | vgr_1 | 88.38 | Longest transport; vgr_1 has higher variability than vgr_2. |
| /mm/mill | mm_2 | 14.44 | Single mm_2 observation vs mm_1 range (5.05–5.28s). Retained as real variability. |

No outliers were removed. All flagged values are retained as genuine process variability per simulation policy.

---

## 6 Distribution Fitting Summary

| Tier | Criterion | Activities | Distribution Type |
|------|-----------|------------|-------------------|
| 1 | n ≥ 30, parametric passes gate | /vgr/pick_up_and_transport (vgr_1 only, n=32) | norm (μ=42.64, σ=15.56) |
| 2 | 10 ≤ n < 30 | 7 activities | empirical_quantiles |
| 3 | n < 10 | 11 activities | triang (min, median, max) |
| 4 | n = 1 | /pm/punch_gill | constant (27.48s) |

**Activities with empirical_quantiles (Tier 2):**
/hbw/get_empty_bucket (n=11), /hbw/store_empty_bucket (n=13), /hbw/unload (n=16), /hw/human_review (n=14), /ov/burn (n=13), /vgr/pick_up_and_transport (n=50, combined), /wt/pick_up_and_transport (n=14)

**Activities with triang fallback (Tier 3):**
/dm/cylindrical_drill (n=2), /dm/lower (n=2), /hbw/store (n=3), /mm/deburr (n=9), /mm/drill (n=4), /mm/mill (n=6), /mm/transport_from_to (n=2), /ov/temper (n=5), /pm/punch_recesses (n=2), /pm/punch_ribbing (n=2), /sm/sort (n=6), /sm/transport (n=9)

---

## 7 Spec Updates

The following sections of `simulation_spec.json` were written:

- **activities:** 20 entries with eligible_resources, duration distributions, failure_probability, and on_failure='retry'.
- **assumptions:** 7 assumptions documenting methodology, censored case handling, resource-specific notes, failure rates, and distribution fitting policy.
