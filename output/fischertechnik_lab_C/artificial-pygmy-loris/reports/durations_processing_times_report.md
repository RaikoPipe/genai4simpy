# Durations & Processing Times Report

## 1. Overview

| Parameter | Value |
|---|---|
| Dataset | `eventlog_cleaned.parquet` (1137 rows, 379 activity instances, 37 cases) |
| Duration computation | `operation_end_time` − `time:timestamp` from **start rows only** |
| Unit | seconds |
| Total activity groups | 23 (21 activities, `/vgr/pick_up_and_transport` split by resource) |
| Failed instances excluded | 5 (3× `/vgr/pick_up_and_transport` HTTP 418, 2× `/hbw/unload` HTTP 401) |
| Data-error outliers removed | 0 (the 0.03s `/hbw/unload` outlier is a failed instance, already excluded) |
| Early exit cases | **Included** (real scrap, not censoring) |

## 2. Service Time Summary Table

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | dm_2 | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang (fallback) | 0.000 |
| `/dm/drill` | dm_2 | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang (fallback) | 0.000 |
| `/dm/lower` | dm_2 | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang (fallback) | 0.000 |
| `/hbw/get_empty_bucket` | hbw_1 | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles | 0.000 |
| `/hbw/store` | hbw_1 | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | hbw_2 | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform | 0.000 |
| `/hbw/unload` | hbw_2 | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 51.20 | triang | 0.054 |
| `/hw/human_review` | hw_1 | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles | 0.000 |
| `/mm/deburr` | mm_1, mm_2 | 19 | 17.05 | 13.55 | 0.80 | 13.84 | 66.56 | empirical_quantiles | 0.000 |
| `/mm/drill` | mm_2 | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang (fallback) | 0.000 |
| `/mm/mill` | mm_1, mm_2 | 11 | 8.71 | 3.56 | 0.41 | 5.08 | 14.45 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | mm_1, mm_2 | 3 | 12.35 | 0.10 | 0.01 | 12.20 | 12.45 | triang (fallback) | 0.000 |
| `/ov/burn` | ov_1, ov_2 | 32 | 30.45 | 5.44 | 0.18 | 21.42 | 41.53 | uniform | 0.000 |
| `/ov/temper` | ov_1 | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang (fallback) | 0.000 |
| `/pm/punch_gill` | pm_1 | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang (fallback) | 0.000 |
| `/pm/punch_recesses` | pm_1 | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang (fallback) | 0.000 |
| `/pm/punch_ribbing` | pm_1 | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang (fallback) | 0.000 |
| `/sm/sort` | sm_1, sm_2 | 13 | 11.78 | 3.22 | 0.27 | 8.58 | 21.27 | empirical_quantiles | 0.000 |
| `/sm/transport` | sm_1, sm_2 | 19 | 18.92 | 9.55 | 0.51 | 14.22 | 58.33 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | **vgr_1** | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 | empirical_quantiles | 0.044 |
| `/vgr/pick_up_and_transport` | **vgr_2** | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 | empirical_quantiles | 0.000 |
| `/wt/pick_up_and_transport` | wt_1, wt_2 | 29 | 27.72 | 1.86 | 0.07 | 25.81 | 29.53 | empirical_quantiles | 0.000 |

## 3. Resource-Specific Splits

### `/vgr/pick_up_and_transport`

This activity runs on both `vgr_1` and `vgr_2` with **significantly different** duration profiles:

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Failure p |
|---|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 52.20 | 0.044 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 46.38 | 0.000 |

**Rationale:** vgr_1 handles Track 1 transport (shorter distances, higher variability including some very short moves), while vgr_2 handles Track 2 transport (longer, more consistent distances). The mean difference (~5.7s) and CV difference (0.42 vs 0.10) justify separate distributions.

### `/hbw/store_empty_bucket`

All 34 instances run on `hbw_2` only. No split needed.

## 4. Exclusions

### Failed Activity Instances (5 excluded)

| Case | Activity | Resource | HTTP Status | Duration (s) |
|---|---|---|---|---|
| WF_104_17 | `/vgr/pick_up_and_transport` | vgr_1 | 418 | — |
| WF_1107_13 | `/vgr/pick_up_and_transport` | vgr_1 | 418 | — |
| WF_103_27 | `/vgr/pick_up_and_transport` | vgr_1 | 418 | — |
| WF_101_26 | `/hbw/unload` | hbw_2 | 401 | 0.047 |
| WF_101_28 | `/hbw/unload` | hbw_2 | 401 | 0.031 |

These instances are excluded from duration estimation but counted in failure probability calculations.

### Data-Error Outliers

The two sub-second `/hbw/unload` durations (0.031s and 0.047s) correspond to the two HTTP 401 failures listed above. They are excluded as failed instances, not as separate outlier removal. No additional outlier removal was performed.

## 5. Flagged Outliers (Retained)

The following observations have high durations relative to their group medians but are **retained** as real process variability:

| Activity | Resource | Duration (s) | Group Mean (s) | Reason |
|---|---|---|---|---|
| `/hw/human_review` | hw_1 | 185.06 | 46.81 | Human review time variability (operator-dependent) |
| `/mm/deburr` | mm_1 | 66.56 | 17.05 | Possible material hardness variation |
| `/sm/transport` | sm_1 | 58.33 | 18.92 | Transport path variability |

These outliers were flagged by the fitting tools (Tukey far fences, k=3) but retained per simulation policy: long service times represent real variability the simulation must reproduce.

## 6. Distribution Fitting Notes

### Parametric Fits (N ≥ 30, passed moment/tail gate + bootstrap KS)

| Activity | Distribution | Parameters | KS p-value |
|---|---|---|---|
| `/hbw/store_empty_bucket` | uniform | loc=31.73, scale=12.30 | 0.26 |
| `/hbw/unload` | triang | loc=31.59, scale=21.13, c≈0 | 0.27 |
| `/ov/burn` | uniform | loc=21.42, scale=20.11 | — |

### Empirical Quantile Fallbacks (N < 30 or no parametric fit passed)

Activities with N < 30 that could not achieve a valid parametric fit use empirical quantile tables (21 quantile points from 0.0 to 1.0). These preserve the exact observed mean, spread, and range.

### Triangular Fallbacks (N < 10)

Activities with very small samples (N < 10) use triangular distributions bounded by observed min, median, and max values.

## 7. Special Notes

### `/ov/burn` Duration
The planned operation time for `/ov/burn` is 222s, but the observed mean is ~30.5s. The simulation uses the **observed** duration, reflecting actual oven cycle behavior in the digital twin.

### `/vgr/pick_up_and_transport` Failures
All 3 failures occurred on `vgr_1` (HTTP 418). The failure probability is 3/68 = 0.044 for vgr_1 and 0/36 = 0.000 for vgr_2.

### `/hbw/unload` Failures
Both failures are HTTP 401 errors. Failure probability: 2/37 = 0.054.

### `/hw/human_review` High Variability
CV = 1.16 indicates extreme variability (range: 0.33s to 185s). This reflects operator-dependent review times. Empirical quantiles preserve this full range.

### `/mm/deburr` Mixed Resources
Runs on both mm_1 (14 instances, mean=18.1s) and mm_2 (5 instances, mean=14.2s). Combined into a single distribution (n=19) as the difference is not statistically significant given small samples.
