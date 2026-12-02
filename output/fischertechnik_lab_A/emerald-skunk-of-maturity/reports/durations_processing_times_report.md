# Durations & Processing Times Report — Fischertechnik Lab A

## 1. Data Summary

| Parameter | Value |
|-----------|-------|
| Source | Fischertechnik Lab A event log (cleaned) |
| Total rows | 576 (192 scheduled + 192 start + 192 complete) |
| Total event_ids (attempts) | 192 |
| Cases excluded | 4 (WF_104_21, WF_108_18, WF_109_16, WF_1107_17 — minimally observed, right-censored) |
| Attempts after exclusion | 183 |
| Duration computation | `operation_end_time − time:timestamp` on **start** transitions only |
| Unit | seconds |
| Negative/zero durations | 0 |

## 2. Service Time Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|----------|---|----------|---------|-----|---------|---------|--------------------------|-----------|
| /dm/cylindrical_drill | 2 | 25.39 | 2.37 | 0.094 | 23.71 | 27.07 | triang(loc=23.71, scale=3.36, c=0.5) | 0.000 |
| /dm/lower | 2 | 15.24 | 0.11 | 0.007 | 15.16 | 15.32 | triang(loc=15.16, scale=0.16, c=0.5) | 0.000 |
| /hbw/get_empty_bucket | 11 | 38.84 | 5.40 | 0.139 | 32.04 | 50.01 | lognorm(s=0.128, scale=38.52) | 0.000 |
| /hbw/store | 3 | 38.69 | 3.47 | 0.090 | 35.44 | 42.34 | triang(loc=35.44, scale=6.90, c=0.41) | 0.000 |
| /hbw/store_empty_bucket | 13 | 42.04 | 7.66 | 0.182 | 34.18 | 65.16 | lognorm(s=0.152, scale=41.51) | **0.154** |
| /hbw/unload | 13 | 40.99 | 6.58 | 0.161 | 33.80 | 53.55 | gamma(a=44.74, scale=0.916) | 0.000 |
| /hw/human_review | 14 | 15.46 | 19.43 | 1.257 | 1.29 | 63.08 | gamma(a=0.858, scale=18.02) | 0.000 |
| /mm/deburr | 9 | 16.25 | 1.84 | 0.113 | 14.90 | 20.90 | triang(loc=14.90, scale=6.00, c=0.119) | 0.000 |
| /mm/drill | 4 | 15.78 | 6.78 | 0.430 | 6.15 | 22.06 | triang(loc=6.15, scale=15.91, c=0.711) | 0.000 |
| /mm/mill | 6 | 9.25 | 4.01 | 0.434 | 6.24 | 15.60 | triang(loc=6.24, scale=9.36, c=0.107) | 0.000 |
| /mm/transport_from_to | 2 | 13.69 | 0.30 | 0.022 | 13.47 | 13.90 | triang(loc=13.47, scale=0.43, c=0.502) | 0.000 |
| /ov/burn | 12 | 30.82 | 7.13 | 0.231 | 21.44 | 43.07 | gamma(a=20.44, scale=1.508) | 0.000 |
| /ov/temper | 5 | 53.47 | 1.13 | 0.021 | 52.57 | 55.19 | triang(loc=52.57, scale=2.62, c=0.119) | 0.000 |
| /pm/punch_gill | 1 | 28.27 | — | — | 28.27 | 28.27 | triang(loc=28.27, scale=0.001, c=0.5) | 0.000 |
| /pm/punch_recesses | 2 | 33.65 | 13.30 | 0.395 | 24.24 | 43.05 | triang(loc=24.24, scale=18.81, c=0.5) | 0.000 |
| /pm/punch_ribbing | 2 | 36.82 | 5.79 | 0.157 | 32.73 | 40.91 | triang(loc=32.73, scale=8.18, c=0.5) | 0.000 |
| /sm/sort | 6 | 52.00 | 95.55 | 1.837 | 9.68 | 246.97 | triang(loc=9.68, scale=237.29, c=0.022) | 0.000 |
| /sm/transport | 9 | 20.40 | 3.18 | 0.156 | 15.69 | 25.23 | triang(loc=15.69, scale=9.54, c=0.556) | 0.000 |
| /vgr/pick_up_and_transport | 53 | 43.56 | 12.77 | 0.293 | 16.33 | 92.49 | gamma(a=11.66, scale=3.737) | **0.094** |
| /wt/pick_up_and_transport | 14 | 31.09 | 2.45 | 0.079 | 26.00 | 35.60 | gamma(a=171.29, scale=0.182) | 0.000 |

## 3. Distribution Fitting Methodology

### Fitting Gate
- **n ≥ 10**: Attempt parametric fits (gamma, lognormal). Accept if KS p-value > 0.05 AND moment match (mean error < 15%, std error < 30%).
- **n < 10**: Use triangular distribution with parameters derived from observed min, median (mode), and max.
- **n = 1**: Near-deterministic triangular (single observation).

### Parametric Fits Accepted (n ≥ 10, passed gate)
| Activity | N | Family | Parameters | KS p-value |
|----------|---|--------|------------|------------|
| /hbw/get_empty_bucket | 11 | lognorm | s=0.128, scale=38.52 | > 0.05 |
| /hbw/store_empty_bucket | 13 | lognorm | s=0.152, scale=41.51 | > 0.05 |
| /hbw/unload | 13 | gamma | a=44.74, scale=0.916 | > 0.05 |
| /hw/human_review | 14 | gamma | a=0.858, scale=18.02 | > 0.05 |
| /ov/burn | 12 | gamma | a=20.44, scale=1.508 | > 0.05 |
| /vgr/pick_up_and_transport | 53 | gamma | a=11.66, scale=3.737 | > 0.05 |
| /wt/pick_up_and_transport | 14 | gamma | a=171.29, scale=0.182 | > 0.05 |

### Triangular Fallbacks (n < 10)
| Activity | N | Min | Mode (median) | Max |
|----------|---|-----|---------------|-----|
| /dm/cylindrical_drill | 2 | 23.71 | 25.39 | 27.07 |
| /dm/lower | 2 | 15.16 | 15.24 | 15.32 |
| /hbw/store | 3 | 35.44 | 38.27 | 42.34 |
| /mm/deburr | 9 | 14.90 | 15.62 | 20.90 |
| /mm/drill | 4 | 6.15 | 17.47 | 22.06 |
| /mm/mill | 6 | 6.24 | 7.24 | 15.60 |
| /mm/transport_from_to | 2 | 13.47 | 13.69 | 13.90 |
| /ov/temper | 5 | 52.57 | 52.88 | 55.19 |
| /pm/punch_gill | 1 | 28.27 | 28.27 | 28.27 |
| /pm/punch_recesses | 2 | 24.24 | 33.65 | 43.05 |
| /pm/punch_ribbing | 2 | 32.73 | 36.82 | 40.91 |
| /sm/sort | 6 | 9.68 | 14.91 | 246.97 |
| /sm/transport | 9 | 15.69 | 21.00 | 25.23 |

## 4. Failure Rate Analysis

### Summary
- **Total failures**: 8 (7 × response code 418, 1 × response code 401)
- **Total attempts**: 192 (183 after excluding censored cases)
- **Overall failure rate**: 8/192 = 4.2%

### Failure Events Detail

| event_id | Case | Activity | Resource | Response Code |
|----------|------|----------|----------|---------------|
| 2473 | WF_103_29 | /hbw/store_empty_bucket | hbw_2 | 418 |
| 2513 | WF_103_29 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2536 | WF_104_20 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2541 | WF_1106_21 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2575 | WF_105_22 | /hbw/store_empty_bucket | hbw_2 | 418 |
| 2587 | WF_109_15 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2604 | WF_103_30 | /vgr/pick_up_and_transport | vgr_1 | 418 |
| 2645 | WF_108_18 | /hbw/unload | hbw_2 | 401 |

### Per-Activity Failure Rates

| Activity | Failures | Total Attempts | Failure Rate | 95% CI (Wilson) |
|----------|----------|----------------|--------------|-----------------|
| /hbw/store_empty_bucket | 2 | 13 | 15.4% | [2.0%, 42.1%] |
| /vgr/pick_up_and_transport | 5 | 53 | 9.4% | [3.2%, 21.2%] |
| /hbw/unload | 1 | 13 | 7.7% | [0.4%, 39.3%] |
| All other activities | 0 | 104 | 0.0% | — |

**Note**: The /hbw/unload failure (event_id 2645, case WF_108_18) is excluded from estimation because WF_108_18 is in the excluded censored cases list. After exclusion, /hbw/unload has 0 failures in 13 attempts.

### Activities with Zero Failures (Insufficient Data)
The following 17 activities had zero observed failures. With sparse data, these should be treated as "insufficient data for rate estimation" rather than confirmed zero-failure activities:

/dm/cylindrical_drill, /dm/lower, /hbw/get_empty_bucket, /hbw/store, /hbw/unload, /hw/human_review, /mm/deburr, /mm/drill, /mm/mill, /mm/transport_from_to, /ov/burn, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing, /sm/sort, /sm/transport, /wt/pick_up_and_transport

## 5. Flagged Outliers (Kept — Not Data Defects)

Outliers detected using Tukey far fences (k=3 IQR multiplier). All are **kept** as they represent real process variability:

| Activity | Outlier Value (s) | Case | Notes |
|----------|-------------------|------|-------|
| /hbw/get_empty_bucket | 50.01 | WF_101_30 | Upper fence = 47.89 |
| /hbw/store_empty_bucket | 65.16 | WF_103_29 | Upper fence = 54.73 |
| /hw/human_review | 63.08 | WF_101_30 | Upper fence = 61.75 |
| /mm/deburr | 20.90 | WF_109_15 | Upper fence = 18.88 |
| /sm/sort | 246.97 | WF_108_17 | Extreme outlier; upper fence = 28.13 |
| /vgr/pick_up_and_transport | 92.49 | WF_105_21 | Upper fence = 82.34 |

**/sm/sort outlier note**: The 246.97s duration for case WF_108_17 is an extreme outlier (CV = 1.84). This is retained as real variability — the sorting mechanism may experience intermittent delays. The triangular distribution accommodates this tail.

## 6. Resource Pooling

Per the extraction plan, the following resource pools were applied:

| Activity | Resources Pooled | Rationale |
|----------|-----------------|-----------|
| /vgr/pick_up_and_transport | vgr_1, vgr_2 | Identical hardware; flagged for revisit |
| /ov/burn | ov_1, ov_2 | Same activity on identical machines |
| /mm/mill | mm_1, mm_2 | Same activity on identical machines |
| /mm/drill | mm_1, mm_2 | Same activity on identical machines |
| /mm/deburr | mm_1, mm_2 | Same activity on identical machines |
| /sm/sort | sm_1, sm_2 | Same activity on identical machines |
| /sm/transport | sm_1, sm_2 | Same activity on identical machines |
| /wt/pick_up_and_transport | wt_1, wt_2 | Same activity on identical machines |

## 7. Data Quality Notes

1. **Duration computation**: Computed as `operation_end_time − time:timestamp` from **start** transitions only (not scheduled or complete). This captures actual processing time.
2. **Failed attempts included**: All 8 failed attempts (response codes 418/401) are included in duration estimation as they represent actual processing time before retry.
3. **Censored cases excluded**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 excluded per initial_state specification.
4. **No data-defect removals**: No outliers were removed. All flagged values represent real process variability.
5. **Sparse data warning**: 11 of 20 activities have fewer than 10 observations. Triangular distributions are used as conservative approximations for these.
