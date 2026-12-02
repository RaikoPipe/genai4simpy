# Durations / Processing Times Report — Fischertechnik Lab A

## 1. Overview

This report documents the extraction of service (processing) times from the cleaned event log for the Fischertechnik manufacturing simulation.

| Metric | Value |
|---|---|
| Total activity instances (start rows) | 192 |
| Successful instances retained | 184 |
| Failed instances excluded | 8 (7× status 418, 1× status 401) |
| Activities identified | 20 |
| Resources | 15 |
| Cases included | 18 (including 4 censored cases for service times) |
| Duration unit | **seconds** |

## 2. Extraction Methodology

- **Source column**: `actual_duration` computed as `operation_end_time − time:timestamp` on `start` lifecycle rows only.
- **Failure handling**: 8 failed attempts excluded from service time estimation. Successful retries (new event_id) retained as valid observations.
- **Censored cases**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 included for service time estimation (excluded from routing only).
- **Pooling**: Identical hardware pairs pooled (vgr_1/vgr_2, ov_1/ov_2, mm_1/mm_2, sm_1/sm_2, wt_1/wt_2). Never pooled across different activities.
- **Distribution fitting**: Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test. Below threshold: triang (N ≥ 3) or empirical_quantiles (N ≥ 3) or constant (N = 1).

## 3. Processing Times Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 25.389 | 2.375 | 0.094 | 23.710 | 27.068 | triang | 0.000 |
| /dm/lower | 2 | 15.241 | 0.110 | 0.007 | 15.163 | 15.319 | triang | 0.000 |
| /hbw/get_empty_bucket | 11 | 38.843 | 5.404 | 0.139 | 32.038 | 50.006 | empirical_quantiles | 0.000 |
| /hbw/store | 3 | 38.687 | 3.469 | 0.090 | 35.444 | 42.345 | triang | 0.000 |
| /hbw/store_empty_bucket | 13 | 40.727 | 3.718 | 0.091 | 34.178 | 46.025 | empirical_quantiles | 0.133 |
| /hbw/unload | 16 | 41.180 | 6.016 | 0.146 | 33.803 | 53.551 | empirical_quantiles | 0.059 |
| /hw/human_review | 14 | 15.465 | 19.433 | 1.257 | 1.288 | 63.084 | empirical_quantiles | 0.000 |
| /mm/deburr | 9 | 16.249 | 1.840 | 0.113 | 14.897 | 20.897 | triang | 0.000 |
| /mm/drill | 4 | 15.785 | 6.783 | 0.430 | 6.147 | 22.057 | triang | 0.000 |
| /mm/mill | 6 | 9.254 | 4.015 | 0.434 | 6.241 | 15.599 | triang | 0.000 |
| /mm/transport_from_to | 2 | 13.686 | 0.298 | 0.022 | 13.475 | 13.897 | triang | 0.000 |
| /ov/burn | 13 | 31.351 | 7.085 | 0.226 | 21.438 | 43.069 | empirical_quantiles | 0.000 |
| /ov/temper | 5 | 53.472 | 1.132 | 0.021 | 52.569 | 55.193 | triang | 0.000 |
| /pm/punch_gill | 1 | 28.271 | 0.000 | — | 28.271 | 28.271 | constant | 0.000 |
| /pm/punch_recesses | 2 | 33.647 | 13.302 | 0.395 | 24.241 | 43.053 | triang | 0.000 |
| /pm/punch_ribbing | 2 | 36.819 | 5.790 | 0.157 | 32.725 | 40.913 | triang | 0.000 |
| /sm/sort | 6 | 52.000 | 95.551 | 1.838 | 9.678 | 246.971 | triang | 0.000 |
| /sm/transport | 9 | 20.396 | 3.184 | 0.156 | 15.694 | 25.225 | triang | 0.000 |
| /vgr/pick_up_and_transport | 50 | 43.855 | 12.482 | 0.285 | 16.334 | 92.491 | empirical_quantiles | 0.091 |
| /wt/pick_up_and_transport | 14 | 31.091 | 2.452 | 0.079 | 26.001 | 35.601 | empirical_quantiles | 0.000 |

## 4. Failure Rates by Activity

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/store_empty_bucket | 15 | 2 | 0.1333 |
| /vgr/pick_up_and_transport | 55 | 5 | 0.0909 |
| /hbw/unload | 17 | 1 | 0.0588 |
| All other activities | — | 0 | 0.0000 |

**Failure types**: 7× status 418 (precondition failure), 1× status 401 (authentication failure). All failures are on `complete` lifecycle rows. Failed attempts are excluded from service time estimation; successful retries are retained.

## 5. Flagged Outliers (Retained)

The following outliers were detected but **retained** as they represent real process variability (no data defect identified):

| Activity | Resource | Duration (s) | Case | Reason |
|---|---|---|---|---|
| /sm/sort | sm_2 | 245.700 | WF_108_17 | Extreme value vs. other /sm/sort instances (8–14s). Retained: no evidence of sensor glitch or data defect. May reflect machine-specific variability or workpiece-dependent processing. |
| /hw/human_review | hw_1 | 63.084 | — | High CV (1.26) due to human-dependent timing. All values retained. |
| /vgr/pick_up_and_transport | vgr_1 | 92.491 | — | Upper tail of VGR transport times. Retained as real variability. |

## 6. Resource-Specific Observations

Resource-level fitting was performed to check for significant differences between identical hardware pairs:

| Activity | Resource | N | Mean (s) | Notes |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | vgr_1 | 32 | 44.971 | Higher variability (std=15.30); 5 failures |
| /vgr/pick_up_and_transport | vgr_2 | 18 | 41.869 | Lower variability (std=3.97); 0 failures |
| /ov/burn | ov_1 | 8 | 28.595 | Lower mean |
| /ov/burn | ov_2 | 5 | 35.760 | Higher mean (possibly workpiece-size dependent) |
| /mm/deburr | mm_1 | 8 | 16.387 | — |
| /mm/deburr | mm_2 | 1 | 15.147 | Single observation |
| /mm/drill | mm_1 | 1 | 22.057 | Single observation |
| /mm/drill | mm_2 | 3 | 13.694 | — |
| /mm/mill | mm_1 | 5 | 7.985 | — |
| /mm/mill | mm_2 | 1 | 15.599 | Single observation |
| /sm/sort | sm_1 | 4 | 13.838 | Normal range |
| /sm/sort | sm_2 | 2 | 128.325 | Extreme outlier on sm_2 (245.7s) |
| /sm/transport | sm_1 | 5 | 22.761 | — |
| /sm/transport | sm_2 | 4 | 17.441 | — |
| /wt/pick_up_and_transport | wt_1 | 8 | 30.181 | — |
| /wt/pick_up_and_transport | wt_2 | 6 | 32.303 | — |

**Decision**: Despite some resource-level differences (notably /vgr/pick_up_and_transport and /ov/burn), sample sizes are too small to justify separate distributions per resource. Pooling across identical hardware is retained.

## 7. Distribution Fitting Details

### Activities with N ≥ 30 (parametric fitting attempted)

| Activity | N | Best Fit | KS p-value | Notes |
|---|---|---|---|---|
| /vgr/pick_up_and_transport | 50 | empirical_quantiles | — | No parametric fit passed bootstrap KS (norm p=0.03, lognorm p=0.02, gamma p=0.01). Empirical quantiles used. |

### Activities with 3 ≤ N < 30 (triang fallback)

| Activity | N | Distribution | Parameters |
|---|---|---|---|
| /dm/cylindrical_drill | 2 | triang | loc=23.71, scale=3.358, c=0.5 |
| /dm/lower | 2 | triang | loc=15.163, scale=0.156, c=0.5 |
| /hbw/store | 3 | triang | loc=35.444, scale=6.901, c=0.410 |
| /mm/deburr | 9 | triang | loc=14.897, scale=6.0, c=0.120 |
| /mm/drill | 4 | triang | loc=6.147, scale=15.91, c=0.712 |
| /mm/mill | 6 | triang | loc=6.241, scale=9.358, c=0.107 |
| /mm/transport_from_to | 2 | triang | loc=13.475, scale=0.422, c=0.5 |
| /ov/temper | 5 | triang | loc=52.569, scale=2.624, c=0.119 |
| /pm/punch_recesses | 2 | triang | loc=24.241, scale=18.812, c=0.5 |
| /pm/punch_ribbing | 2 | triang | loc=32.725, scale=8.188, c=0.5 |
| /sm/sort | 6 | triang | loc=9.678, scale=237.293, c=0.022 |
| /sm/transport | 9 | triang | loc=15.694, scale=9.531, c=0.557 |

### Activities with empirical_quantiles (3 ≤ N < 30, no parametric fit trusted)

| Activity | N | Mean (s) | Std (s) |
|---|---|---|---|
| /hbw/get_empty_bucket | 11 | 38.843 | 5.404 |
| /hbw/store_empty_bucket | 13 | 40.727 | 3.718 |
| /hbw/unload | 16 | 41.180 | 6.016 |
| /hw/human_review | 14 | 15.465 | 19.433 |
| /ov/burn | 13 | 31.351 | 7.085 |
| /wt/pick_up_and_transport | 14 | 31.091 | 2.452 |

### Single-observation activities (constant)

| Activity | N | Value (s) |
|---|---|---|
| /pm/punch_gill | 1 | 28.271 |

## 8. Context-Dependent Parameters

- **`burn_workpiece_size`**: At `/ov/burn`, this is categorical (regular/large/maxi/middle) and deterministic per variant. At drill steps (`/mm/drill`, `/dm/cylindrical_drill`), it is numeric (30/40/50/60). Extracted separately by activity context.
- **`burn_workpiece_thickness`**: Numeric parameter for burn operations.
- **`sorting_machine_ejection_position`**: Stochastic parameter at `/sm/sort`; model as uniform over {1, 2, 3}.
- **`quantity`**: Repetition count for punch activities; sparse in data (6/576 rows non-null).

## 9. Data Quality Notes

1. **No data-defect removals**: All flagged outliers were retained. No `remove_outliers=True` was applied.
2. **Right-censored activities**: Instances that started but did not complete before the window end were excluded (no valid `actual_duration`).
3. **Censored cases included**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are included for service time estimation per user instruction.
4. **Low sample sizes**: Many activities have N < 10. Triangular distributions (min, median, max) are used as bounded empirical fallbacks.
