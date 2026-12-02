# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Overview

This report documents service time extraction from the cleaned event log for the Fischertechnik Lab C manufacturing simulation. All durations are computed as `operation_end_time − time:timestamp` from **start transition rows only**, in **seconds**.

| Metric | Value |
|---|---|
| Total start transitions | 379 |
| Failed instances excluded | 5 |
| /hbw/unload outliers excluded | 2 (near-zero data errors) |
| Zero-duration rows excluded | 2 (incomplete /hw/human_review) |
| **Final observations used** | **372** |
| Cases included | 37 (all, including 24 incomplete interior + 3 WF_104 rework) |

## 2. Data Cleaning Decisions

### 2.1 Excluded Observations

| Reason | Count | Details |
|---|---|---|
| Failed instances | 5 | `lifecycle:state == 'failure'`: 2× /hbw/unload (WF_101_26, WF_101_28), 3× /vgr/pick_up_and_transport (WF_104_17, WF_1107_13, WF_103_27) |
| /hbw/unload outliers | 2 | Near-zero durations (0.031s, 0.047s) — data errors corresponding to the 2 failed /hbw/unload instances |
| Zero-duration human_review | 2 | WF_1106_16 and WF_102_28 — incomplete cases with no actual processing time |

### 2.2 Included Observations

- **24 incomplete interior cases**: Valid start→end durations for completed activity instances are included. Only never-started steps are excluded.
- **3 WF_104 rework cases**: All started activities have valid durations and are included.

## 3. Activity×Resource Group Statistics

### 3.1 Single-Resource Activities

| Activity | Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | dm_2 | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang | 0.0 |
| /dm/drill | dm_2 | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang | 0.0 |
| /dm/lower | dm_2 | 4 | 13.84 | 0.01 | 0.001 | 13.83 | 13.84 | triang | 0.0 |
| /hbw/get_empty_bucket | hbw_1 | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | triang | 0.0 |
| /hbw/store | hbw_1 | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | triang | 0.0 |
| /hbw/store_empty_bucket | hbw_2 | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | **uniform** | 0.0 |
| /hbw/unload | hbw_2 | 35 | 38.25 | 5.22 | 0.136 | 31.59 | 51.20 | triang | **0.054** |
| /hw/human_review | hw_1 | 15 | 46.81 | 54.25 | 1.159 | 0.33 | 185.06 | triang | 0.0 |
| /mm/drill | mm_2 | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang | 0.0 |
| /ov/temper | ov_1 | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang | 0.0 |
| /pm/punch_gill | pm_1 | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang | 0.0 |
| /pm/punch_recesses | pm_1 | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang | 0.0 |
| /pm/punch_ribbing | pm_1 | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang | 0.0 |

### 3.2 Multi-Resource Activities (Resource-Specific Breakdown)

#### /mm/deburr

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 14 | 18.08 | 13.97 | 0.773 | 13.84 | 66.56 |
| mm_2 | 5 | 14.19 | 0.09 | 0.006 | 14.09 | 14.27 |

**Note:** mm_1 shows high variability (CV=0.77) with one outlier at 66.56s. mm_2 is nearly deterministic. Merged distribution used in spec.

#### /mm/mill

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.088 | 5.08 | 6.31 |
| mm_2 | 4 | 14.30 | 0.21 | 0.014 | 14.02 | 14.45 |

**Note:** mm_1 and mm_2 have very different means (5.5s vs 14.3s). Merged distribution used in spec.

#### /ov/burn

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.203 | 21.42 | 36.78 |
| ov_2 | 18 | 32.92 | 5.36 | 0.163 | 26.44 | 41.53 |

**Note:** Actual observed mean ~30.5s, NOT planned 222s. ov_2 is consistently ~5.6s longer than ov_1. Merged distribution used in spec.

#### /sm/sort

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 6 | 12.52 | 0.98 | 0.078 | 10.78 | 13.42 |
| sm_2 | 7 | 11.14 | 4.54 | 0.407 | 8.58 | 21.27 |

**Note:** sm_2 shows higher variability. Merged distribution used in spec.

#### /sm/transport

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.551 | 18.92 | 58.33 |
| sm_2 | 10 | 14.69 | 0.27 | 0.018 | 14.22 | 14.97 |

**Note:** sm_1 is much slower (23.6s) and more variable than sm_2 (14.7s, nearly deterministic). Merged distribution used in spec.

#### /vgr/pick_up_and_transport

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.416 | 10.84 | 52.20 |
| vgr_2 | 36 | 39.96 | 4.18 | 0.105 | 30.48 | 46.38 |

**Note:** vgr_1 handles diverse tasks (Track 1 + post-processing) with high variability. vgr_2 is inbound-only (Track 2) with low variability. vgr_1 has 3 failures out of 68 attempts (p=0.044). Merged distribution used in spec.

#### /wt/pick_up_and_transport

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.003 | 25.81 | 26.14 |
| wt_2 | 15 | 29.32 | 0.13 | 0.004 | 29.09 | 29.53 |

**Note:** Both resources are nearly deterministic. wt_2 is ~3.3s slower than wt_1. Merged distribution used in spec.

#### /mm/transport_from_to

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) |
|---|---|---|---|---|---|---|
| mm_1 | 1 | 12.39 | 0.00 | — | 12.39 | 12.39 |
| mm_2 | 2 | 12.33 | 0.18 | 0.014 | 12.20 | 12.45 |

**Note:** Very small sample sizes. Nearly deterministic. Merged distribution used in spec.

## 4. Flagged Outliers (Retained)

The following observations are flagged as statistical outliers but **retained** as they represent real process variability:

| Activity | Resource | Duration (s) | Reason |
|---|---|---|---|
| /mm/deburr | mm_1 | 66.56 | Upper outlier (Tukey far fence) — real variability |
| /sm/transport | sm_1 | 58.33 | Upper outlier — real variability |
| /hw/human_review | hw_1 | 185.06 | Upper outlier — real variability (complex review) |
| /hw/human_review | hw_1 | 113.86 | Upper outlier — real variability |
| /hw/human_review | hw_1 | 115.72 | Upper outlier — real variability |
| /mm/drill | mm_2 | 32.20 | Upper outlier — real variability |
| /mm/drill | mm_2 | 5.08 | Lower outlier — real variability |
| /mm/mill | mm_1 | 14.45 | Upper outlier — real variability |

## 5. Small Sample Warnings (n ≤ 5)

| Activity | Resource | N | Recommendation |
|---|---|---|---|
| /mm/transport_from_to | mm_1 | 1 | Constant fallback (single observation) |
| /dm/cylindrical_drill | dm_2 | 2 | Triangular fallback (min, median, max) |
| /mm/transport_from_to | mm_2 | 2 | Triangular fallback |
| /pm/punch_recesses | pm_1 | 2 | Triangular fallback |
| /pm/punch_ribbing | pm_1 | 2 | Triangular fallback |
| /mm/deburr | mm_2 | 5 | Triangular fallback |

## 6. Distribution Fitting Summary

| Activity | N | Distribution | Fit Method |
|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform | Parametric (passed KS, p=0.26) |
| /hbw/unload | 35 | triang | Parametric (passed KS, p=0.27) |
| All others | 1–65 | triang | Triangular fallback (min, median, max) |

Only /hbw/store_empty_bucket (uniform) and /hbw/unload (triang) passed the full parametric fitting gate (moment/tail check + bootstrap KS test). All other groups used triangular fallbacks based on empirical min/median/max due to small sample sizes (n < 30) or failed KS tests.

## 7. Failure Probabilities

| Activity | Failures | Attempts | Failure Probability |
|---|---|---|---|
| /hbw/unload | 2 | 37 | 0.0541 |
| /vgr/pick_up_and_transport | 3 | 104 | 0.0288 |
| All other activities | 0 | — | 0.0 |

## 8. Special Notes

1. **/ov/burn**: Uses actual observed mean (~30.5s), NOT planned time (222s). The planned time is a target that does not reflect real oven behavior.
2. **/hw/human_review**: Very high variability (CV=1.16) due to review complexity ranging from quick checks to detailed inspections.
3. **Resource-specific differences**: Several activities show meaningful differences between resources (noted in §3.2). The spec uses merged distributions; resource-specific tuning may improve simulation accuracy.
4. **Deterministic-like activities**: /dm/lower (CV=0.001), /ov/temper (CV=0.01), /wt resources (CV<0.005) show near-zero variability, suggesting fixed-cycle automated processes.
