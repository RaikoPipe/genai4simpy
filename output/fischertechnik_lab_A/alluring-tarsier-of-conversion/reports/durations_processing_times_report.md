# Durations and Processing Times Report

## 1. Overview

This report documents service time (processing time) extraction from the cleaned event log for the Fischertechnik Lab A manufacturing simulation.

**Data Source:** 576 event log rows, 192 activity instances, 18 cases, 20 distinct activities, 15 resources.

**Duration Computation:** `operation_end_time − time:timestamp` on rows where `lifecycle:transition == 'start'`.

**Exclusions:**
- Failed attempts (8 instances with `response_status_code` 418/401) excluded from duration estimation but counted for failure rate estimation.
- Only `lifecycle:state == 'success'` rows used for duration computation.
- No cases excluded from duration extraction (all 18 cases included, including censored cases WF_104_21, WF_108_18, WF_109_16, WF_1107_17).

**Grouping:** Primary grouping by activity name (`concept:name`). Resources performing the same activity on identical hardware are pooled (e.g., mm_1 + mm_2 for /mm/mill, /mm/deburr, /mm/drill).

## 2. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure Rate |
|----------|---|----------|---------|-----|---------|---------|--------------------------|--------------|
| /dm/cylindrical_drill | 2 | 23.99 | 2.86 | 0.12 | 21.97 | 26.02 | triang | 0.000 |
| /dm/lower | 2 | 14.01 | 0.19 | 0.01 | 13.88 | 14.14 | triang | 0.000 |
| /hbw/get_empty_bucket | 11 | 37.06 | 5.04 | 0.14 | 30.80 | 48.59 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 37.98 | 3.95 | 0.10 | 34.64 | 42.34 | triang | 0.000 |
| /hbw/store_empty_bucket | 13 | 39.43 | 3.85 | 0.10 | 32.64 | 44.87 | empirical_quantiles | 0.133 |
| /hbw/unload | 16 | 39.29 | 5.80 | 0.15 | 32.74 | 52.25 | empirical_quantiles | 0.059 |
| /hw/human_review | 14 | 14.00 | 19.21 | 1.37 | 0.44 | 62.25 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 14.46 | 0.36 | 0.03 | 14.05 | 15.05 | triang | 0.000 |
| /mm/drill | 4 | 14.44 | 6.57 | 0.45 | 5.28 | 20.91 | triang | 0.000 |
| /mm/mill | 6 | 6.67 | 3.80 | 0.57 | 5.05 | 14.44 | triang | 0.000 |
| /mm/transport_from_to | 2 | 12.87 | 0.39 | 0.03 | 12.59 | 13.14 | triang | 0.000 |
| /ov/burn | 13 | 30.14 | 6.67 | 0.22 | 21.42 | 41.78 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 51.54 | 0.06 | 0.00 | 51.45 | 51.61 | triang | 0.000 |
| /pm/punch_gill | 1 | 27.48 | 0.00 | — | 27.48 | 27.48 | constant | 0.000 |
| /pm/punch_recesses | 2 | 23.64 | 0.27 | 0.01 | 23.45 | 23.83 | triang | 0.000 |
| /pm/punch_ribbing | 2 | 27.39 | 5.41 | 0.20 | 23.56 | 31.22 | triang | 0.000 |
| /sm/sort | 6 | 50.15 | 95.83 | 1.91 | 8.36 | 245.70 | triang | 0.000 |
| /sm/transport | 9 | 17.52 | 3.01 | 0.17 | 14.39 | 21.58 | triang | 0.000 |
| /vgr/pick_up_and_transport | 50 | 41.97 | 12.80 | 0.30 | 13.11 | 88.38 | empirical_quantiles | 0.091 |
| /wt/pick_up_and_transport | 14 | 27.38 | 1.55 | 0.06 | 25.91 | 29.24 | empirical_quantiles | 0.000 |

## 3. Failure Rate Details

8 total failures observed across 192 activity instances (4.2% overall failure rate).

| Activity | Total Attempts | Failures | Failure Rate | Status Codes |
|----------|---------------|----------|--------------|--------------|
| /vgr/pick_up_and_transport | 55 | 5 | 0.091 (9.1%) | 418 (×5) |
| /hbw/store_empty_bucket | 15 | 2 | 0.133 (13.3%) | 418 (×2) |
| /hbw/unload | 17 | 1 | 0.059 (5.9%) | 401 (×1) |

**Failure events by case:**
- WF_103_29: /hbw/store_empty_bucket (418), /vgr/pick_up_and_transport (418)
- WF_104_20: /vgr/pick_up_and_transport (418)
- WF_1106_21: /vgr/pick_up_and_transport (418)
- WF_105_22: /hbw/store_empty_bucket (418)
- WF_109_15: /vgr/pick_up_and_transport (418)
- WF_103_30: /vgr/pick_up_and_transport (418)
- WF_108_18: /hbw/unload (401)

All failures are treated as a unified retry mechanism. On failure, the activity is retried (new `event_id`).

## 4. Distribution Fitting Notes

### Fitting Strategy
- **N ≥ 30:** Parametric fits tested (norm, lognorm, gamma, weibull_min, expon, uniform, triang) via moment/tail gate and bootstrap KS test.
- **5 ≤ N < 30:** Empirical quantile tables used (parametric fits not trusted with small samples).
- **N < 5:** Triangular fallback (min, median, max) or constant (N=1).

### Activities with empirical_quantiles (N ≥ 5, no parametric fit passed)
- `/vgr/pick_up_and_transport` (N=50): No parametric fit passed bootstrap KS test. Empirical quantile table preserves observed bimodal structure (short transport ~13-25s, standard transport ~36-60s, long tail ~70-88s).
- `/hbw/get_empty_bucket` (N=11): Small sample; empirical quantiles preserve observed distribution.
- `/hbw/store_empty_bucket` (N=13): Small sample; empirical quantiles preserve observed distribution.
- `/hbw/unload` (N=16): Small sample; empirical quantiles preserve observed distribution.
- `/hw/human_review` (N=14): High variability (CV=1.37); empirical quantiles preserve right-skewed distribution.
- `/ov/burn` (N=13): Small sample; empirical quantiles preserve observed distribution.
- `/wt/pick_up_and_transport` (N=14): Small sample; empirical quantiles preserve observed distribution.

### Activities with triangular fallback (N < 5)
- `/dm/cylindrical_drill` (N=2), `/dm/lower` (N=2), `/hbw/store` (N=3), `/mm/deburr` (N=9), `/mm/drill` (N=4), `/mm/mill` (N=6), `/mm/transport_from_to` (N=2), `/ov/temper` (N=5), `/pm/punch_gill` (N=1, constant), `/pm/punch_recesses` (N=2), `/pm/punch_ribbing` (N=2), `/sm/sort` (N=6), `/sm/transport` (N=9)

## 5. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but are **retained** as they represent real process variability:

| Activity | Value (s) | Reason |
|----------|-----------|--------|
| /sm/sort | 245.70 | Extreme value (5× median); likely reflects real sorting variability with large batches. Retained. |
| /hw/human_review | 62.25 | High value (CV=1.37); reflects real human review time variability. Retained. |
| /hw/human_review | 47.77 | High value; reflects real human review time variability. Retained. |
| /mm/mill | 14.44 | High value (5× median); reflects real milling variability. Retained. |
| /mm/drill | 5.28 | Low value; reflects real drilling variability. Retained. |
| /vgr/pick_up_and_transport | 88.38 | High value; reflects real transport time variability. Retained. |
| /vgr/pick_up_and_transport | 13.11 | Low value; reflects real short transport. Retained. |

## 6. Resource Pooling Summary

| Activity | Resources Pooled | Rationale |
|----------|-----------------|-----------|
| /mm/mill | mm_1, mm_2 | Identical milling machines |
| /mm/deburr | mm_1, mm_2 | Identical milling machines |
| /mm/drill | mm_1, mm_2 | Identical milling machines |
| /ov/burn | ov_1, ov_2 | Identical ovens |
| /ov/temper | ov_1 | Single resource |
| /sm/sort | sm_1, sm_2 | Identical sorting machines |
| /sm/transport | sm_1, sm_2 | Identical sorting machines |
| /hbw/unload | hbw_2 | Single resource |
| /hbw/store | hbw_1 | Single resource |
| /hbw/store_empty_bucket | hbw_2 | Single resource |
| /hbw/get_empty_bucket | hbw_1 | Single resource |
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | Identical VGR robots |
| /wt/pick_up_and_transport | wt_1, wt_2 | Identical workpiece transporters |
| /dm/cylindrical_drill | dm_2 | Single resource |
| /dm/lower | dm_2 | Single resource |
| /hw/human_review | hw_1 | Single resource |
| /mm/transport_from_to | mm_2 | Single resource |
| /pm/punch_gill | pm_1 | Single resource |
| /pm/punch_recesses | pm_1 | Single resource |
| /pm/punch_ribbing | pm_1 | Single resource |

## 7. Items for Modeling-Stage Revisit

1. **VGR transport pooling:** Single distribution for vgr_1 and vgr_2. If simulation reveals role-dependent duration differences (first transport vs. subsequent), split distributions.
2. **Sparse service time groups:** Many activities have < 5 observations. Triangular fallbacks used; consider whether domain knowledge justifies pooling related activities.
3. **Failure rate estimation:** Only 8 failures across 192 instances (~4.2% overall). Per-activity rates may be unreliable with small denominators.
4. **/sm/sort outlier:** The 245.7s observation is extreme (CV=1.91). Verify whether this reflects a real process condition or data artifact.
5. **/hw/human_review variability:** Very high CV (1.37) suggests bimodal or multi-modal behavior. Consider whether review complexity drives this variability.
