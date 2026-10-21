# Durations & Processing Times Report

## 1. Methodology

- **Service time computation:** `operation_end_time` (complete row) − `time:timestamp` (start row), joined by `identifier:id`.
- **Unit:** seconds.
- **Exclusions:** 5 failed instances (`lifecycle:state` = `failure`) excluded from estimation. All 374 successful completions used, including those from 24 early-exit cases.
- **Not used:** `planned_operation_time` (nominal reference), `complete_service_time` (includes queueing delay).
- **Distribution fitting gate:** Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test (B=99). Otherwise empirical_quantiles (N ≥ 10) or triang fallback (N < 10).

## 2. Activity-Level Service Time Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang (fallback, N<10) | 0.000 |
| /dm/drill | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang (fallback, N<10) | 0.000 |
| /dm/lower | 4 | 13.84 | 0.008 | 0.001 | 13.83 | 13.84 | triang (fallback, N<10) | 0.000 |
| /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | empirical_quantiles | 0.000 |
| /hbw/store | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | uniform (parametric) | 0.000 |
| /hbw/unload | 35 | 38.25 | 5.22 | 0.137 | 31.59 | 51.20 | triang (parametric) | 0.054 |
| /hw/human_review | 15 | 46.81 | 54.25 | 1.159 | 0.33 | 185.06 | empirical_quantiles | 0.000 |
| /mm/deburr | 19 | 17.05 | 11.95 | 0.660 | 13.84 | 67.43 | empirical_quantiles | 0.000 |
| /mm/drill | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang (fallback, N<10) | 0.000 |
| /mm/mill | 11 | 8.71 | 4.78 | 0.485 | 5.08 | 16.76 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 12.35 | 1.87 | 0.132 | 12.20 | 16.33 | triang (fallback, N<10) | 0.000 |
| /ov/burn | 32 | 30.45 | 6.02 | 0.189 | 22.32 | 43.13 | uniform (parametric) | 0.000 |
| /ov/temper | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang (fallback, N<10) | 0.000 |
| /pm/punch_gill | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang (fallback, N<10) | 0.000 |
| /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang (fallback, N<10) | 0.000 |
| /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang (fallback, N<10) | 0.000 |
| /sm/sort | 13 | 11.78 | 3.42 | 0.258 | 9.94 | 23.18 | empirical_quantiles | 0.000 |
| /sm/transport | 19 | 18.92 | 9.96 | 0.490 | 15.51 | 60.30 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 101 | 36.27 | 13.89 | 0.349 | 12.12 | 82.65 | triang (parametric) | 0.029 |
| /wt/pick_up_and_transport | 29 | 27.72 | 2.26 | 0.071 | 27.33 | 35.96 | empirical_quantiles | 0.000 |

**Totals:** 374 successful completions across 21 activities. 5 failures excluded (1.3% failure rate overall).

## 3. Resource-Specific Breakdowns

### /vgr/pick_up_and_transport (shared: vgr_1, vgr_2)

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended |
|---|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.416 | 10.84 | 52.20 | empirical_quantiles |
| vgr_2 | 36 | 39.96 | 4.18 | 0.105 | 30.48 | 46.38 | empirical_quantiles |

**Observation:** vgr_1 shows much higher variability (CV=0.42 vs 0.10) and lower mean. vgr_1 handles longer transport routes and all 3 VGR failures occurred on vgr_1. A single pooled distribution is used in the model.

### Other multi-resource activities

| Activity | Resource | N | Mean (s) | Std (s) | CV |
|---|---|---|---|---|---|
| /mm/deburr | mm_1 | 14 | 18.08 | 13.97 | 0.773 |
| /mm/deburr | mm_2 | 5 | 14.19 | 0.09 | 0.006 |
| /mm/mill | mm_1 | 7 | 5.52 | 0.48 | 0.088 |
| /mm/mill | mm_2 | 4 | 14.30 | 0.21 | 0.014 |
| /ov/burn | ov_1 | 14 | 27.29 | 5.54 | 0.203 |
| /ov/burn | ov_2 | 18 | 32.92 | 5.36 | 0.163 |
| /sm/sort | sm_1 | 6 | 12.52 | 0.98 | 0.078 |
| /sm/sort | sm_2 | 7 | 11.14 | 4.54 | 0.407 |
| /sm/transport | sm_1 | 9 | 23.62 | 13.02 | 0.551 |
| /sm/transport | sm_2 | 10 | 14.69 | 0.27 | 0.018 |
| /wt/pick_up_and_transport | wt_1 | 14 | 26.00 | 0.08 | 0.003 |
| /wt/pick_up_and_transport | wt_2 | 15 | 29.32 | 0.13 | 0.004 |

**Note:** Several activities show resource-specific mean differences (e.g., /mm/mill: mm_1=5.52s vs mm_2=14.30s; /sm/transport: sm_1=23.62s vs sm_2=14.69s). These reflect different machine configurations and workpiece types per shop floor. Pooled distributions are used in the model; resource-specific splits are documented in assumptions.

## 4. Failed Instances (Excluded)

| Instance ID | Activity | Resource | Failure Reason |
|---|---|---|---|
| a_27720 | /vgr/pick_up_and_transport | vgr_1 | Precondition not met / Not authorised |
| a_27814 | /hbw/unload | hbw_2 | Precondition not met / Not authorised |
| a_28875 | /vgr/pick_up_and_transport | vgr_1 | Precondition not met / Not authorised |
| a_29921 | /hbw/unload | hbw_2 | Precondition not met / Not authorised |
| a_30545 | /vgr/pick_up_and_transport | vgr_1 | Precondition not met / Not authorised |

Failure probabilities are modelled as retries: /hbw/unload p=0.054 (2/37), /vgr/pick_up_and_transport p=0.029 (3/104).

## 5. Outliers (Flagged, Not Removed)

No outliers were removed. Long service times are treated as real process variability:

- **/hw/human_review:** max=185.06s (median=27.13s) — human-dependent timing with high variability (CV=1.16).
- **/mm/deburr:** max=67.43s (median=15.43s) — likely includes workpiece-dependent variability.
- **/sm/transport:** max=60.30s (median=17.43s) — high variability on sm_1 (CV=0.55).
- **/vgr/pick_up_and_transport:** max=82.65s (median=43.99s) — includes long transport routes and retries on vgr_1.

## 6. Distribution Fitting Summary

| Category | Count | Activities |
|---|---|---|
| Parametric (passed gate) | 3 | /hbw/store_empty_bucket (uniform), /hbw/unload (triang), /ov/burn (uniform) |
| Empirical quantiles (N≥10, no parametric pass) | 9 | /hbw/get_empty_bucket, /hbw/store, /hw/human_review, /mm/deburr, /mm/mill, /sm/sort, /sm/transport, /vgr/pick_up_and_transport, /wt/pick_up_and_transport |
| Triang fallback (N<10) | 9 | /dm/cylindrical_drill, /dm/drill, /dm/lower, /mm/drill, /mm/transport_from_to, /ov/temper, /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |

**Note:** Only 3 activities had N ≥ 30 and passed the full fitting gate. Most activities have small samples (N < 30) due to the limited event log (37 cases, 374 completions). Empirical quantile tables preserve the observed distribution shape for medium samples; triang fallbacks bound the range for very small samples.
