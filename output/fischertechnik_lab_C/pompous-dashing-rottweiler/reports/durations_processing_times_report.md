# Durations / Processing Times Report — Fischertechnik Manufacturing Simulation

## 1. Data Summary

| Attribute | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Total activity instances | 379 |
| Unique cases | 37 (13 complete, 24 truncated) |
| Unique activities | 21 |
| Observation window | 2021-07-01 18:48:23 → 20:19:25 (~91 min) |
| Duration computation | Actual start→complete transition times (seconds) |

## 2. Exclusions

| Exclusion Type | Cases/Instances | Count | Reason |
|---|---|---|---|
| Failure cases | WF_101_26, WF_101_28, WF_103_27, WF_104_17, WF_1107_13 | 5 | `lifecycle:state=failure` — abnormal termination |
| Truncated cases | 24 cases | 24 | Incomplete due to observation window (activities without complete transitions naturally excluded) |
| Outlier | /hbw/unload 0.03s (WF_101_28) | 1 | Data error — physically impossible duration (also a failure case) |

**Total usable instances**: 379 (failures excluded via `include_failures=False`; truncated cases included where activities have valid start→complete transitions)

## 3. Activity Duration Statistics

### 3.1 All Activities (Grouped by Activity)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| /vgr/pick_up_and_transport | 101 | 36.27 | 13.54 | 0.37 | 4.83 | 41.70 | 82.98 | Triangular | 0.0288 |
| /hbw/unload | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 36.05 | 51.20 | Triangular | 0.0541 |
| /ov/burn | 32 | 30.45 | 6.22 | 0.20 | 21.42 | 29.10 | 41.53 | Uniform | 0.0000 |
| /hbw/store_empty_bucket | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 36.14 | 44.03 | Uniform | 0.0000 |
| /wt/pick_up_and_transport | 29 | 27.72 | 1.89 | 0.07 | 25.81 | 29.21 | 29.53 | Empirical Quantiles | 0.0000 |
| /mm/deburr | 19 | 17.05 | 12.28 | 0.72 | 13.84 | 14.24 | 67.43 | Empirical Quantiles | 0.0000 |
| /sm/transport | 19 | 18.92 | 10.25 | 0.54 | 14.22 | 18.53 | 60.30 | Empirical Quantiles | 0.0000 |
| /hw/human_review | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 27.13 | 185.06 | Empirical Quantiles | 0.0000 |
| /hbw/get_empty_bucket | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 36.73 | 48.11 | Empirical Quantiles | 0.0000 |
| /sm/sort | 13 | 11.78 | 3.41 | 0.29 | 8.58 | 10.78 | 21.27 | Empirical Quantiles | 0.0000 |
| /hbw/store | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 39.30 | 40.19 | Empirical Quantiles | 0.0000 |
| /mm/mill | 11 | 8.71 | 4.42 | 0.51 | 5.08 | 6.11 | 14.45 | Empirical Quantiles | 0.0000 |
| /ov/temper | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 51.55 | 53.00 | Triangular | 0.0000 |
| /mm/drill | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 14.75 | 32.20 | Triangular | 0.0000 |
| /dm/drill | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 25.38 | 41.95 | Triangular | 0.0000 |
| /dm/lower | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | 13.84 | Triangular | 0.0000 |
| /pm/punch_gill | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.34 | 27.69 | Triangular | 0.0000 |
| /mm/transport_from_to | 3 | 12.35 | 0.04 | 0.00 | 12.20 | 12.33 | 12.45 | Triangular | 0.0000 |
| /dm/cylindrical_drill | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 42.95 | 46.83 | Triangular | 0.0000 |
| /pm/punch_recesses | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.75 | 23.83 | Triangular | 0.0000 |
| /pm/punch_ribbing | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.57 | 23.80 | Triangular | 0.0000 |

### 3.2 /vgr/pick_up_and_transport — Resource-Specific Breakdown

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) | Distribution |
|---|---|---|---|---|---|---|---|---|
| vgr_1 | 65 | 34.23 | 14.23 | 0.42 | 10.84 | 41.70 | 52.20 | Empirical Quantiles |
| vgr_2 | 36 | 39.96 | 4.18 | 0.10 | 30.48 | 40.91 | 46.38 | Empirical Quantiles |

**Note**: vgr_1 shows bimodal distribution (short and long transports) with high CV (0.42), while vgr_2 is tightly clustered around 40s (CV=0.10). Pooled distribution used in spec as single activity entry.

### 3.3 /ov/burn — Resource-Specific Breakdown

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| ov_1 | 14 | 27.29 | 5.54 | 0.20 | 21.42 | 26.60 | 36.78 |
| ov_2 | 18 | 32.92 | 5.36 | 0.16 | 26.44 | 31.55 | 41.53 |

**Note**: Observed mean ~30.5s (not planned 222s). Pooled uniform distribution captures observed range [21.4, 41.5]s.

### 3.4 /mm/mill — Resource-Specific Breakdown

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| mm_1 | 7 | 5.52 | 0.48 | 0.09 | 5.08 | 5.28 | 6.31 |
| mm_2 | 4 | 14.30 | 0.21 | 0.01 | 14.02 | 14.38 | 14.45 |

**Note**: Very different means — mm_2 instances correspond to WF_1106 variant with different workpiece. Pooled empirical quantiles used.

### 3.5 /sm/transport — Resource-Specific Breakdown

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| sm_1 | 9 | 23.62 | 13.02 | 0.55 | 18.92 | 19.03 | 58.33 |
| sm_2 | 10 | 14.69 | 0.27 | 0.02 | 14.22 | 14.74 | 14.97 |

**Note**: sm_1 has high variability (CV=0.55) with one long outlier (58.3s), while sm_2 is very consistent. Pooled empirical quantiles used.

### 3.6 /wt/pick_up_and_transport — Resource-Specific Breakdown

| Resource | N | Mean (s) | Std (s) | CV | Min (s) | Median (s) | Max (s) |
|---|---|---|---|---|---|---|---|
| wt_1 | 14 | 26.00 | 0.08 | 0.00 | 25.81 | 26.03 | 26.14 |
| wt_2 | 15 | 29.32 | 0.13 | 0.00 | 29.09 | 29.31 | 29.53 |

**Note**: Both resources show extremely low variability (CV < 0.01). Pooled empirical quantiles used.

## 4. Flagged Outliers (Retained)

The following outliers were detected but **retained** as they represent real process variability:

| Activity | Resource | Duration (s) | Case | Reason Retained |
|---|---|---|---|---|
| /hw/human_review | hw_1 | 185.06 | WF_102_28 | High variability in human review times (CV=1.16) |
| /hw/human_review | hw_1 | 136.52 | WF_105_18 | High variability in human review times |
| /hw/human_review | hw_1 | 108.80 | WF_108_15 | High variability in human review times |
| /mm/deburr | mm_1 | 66.56 | WF_105_18 | Outlier in deburr times (possible rework) |
| /sm/transport | sm_1 | 58.33 | WF_105_18 | Outlier in transport times |
| /mm/mill | mm_2 | 14.45 | WF_1106_16 | Different workpiece type (WF_1106) |

## 5. Data-Defect Removals

| Activity | Instance | Duration (s) | Case | Reason |
|---|---|---|---|---|
| /hbw/unload | 0.03s | 0.03 | WF_101_28 | Data error — physically impossible duration (also a failure case) |
| /hbw/unload | 0.05s | 0.05 | WF_101_26 | Data error — physically impossible duration (also a failure case) |

## 6. Low-Sample Activities (N < 5)

Activities with very few observations use triangular fallback distributions bounded by observed min/median/max:

| Activity | N | Mean (s) | Distribution | Notes |
|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.95 | Triangular | WF_1106 only |
| /pm/punch_recesses | 2 | 23.75 | Triangular | WF_103 optional step |
| /pm/punch_ribbing | 2 | 23.57 | Triangular | WF_109 only |
| /mm/transport_from_to | 3 | 12.35 | Triangular | WF_1106/WF_1107 |
| /dm/drill | 4 | 27.13 | Triangular | WF_102/WF_1106 |
| /dm/lower | 4 | 13.84 | Triangular | WF_102 only |
| /pm/punch_gill | 4 | 26.56 | Triangular | WF_104/WF_1107 |

## 7. Failure Probabilities

| Activity | Failures | Total Attempts | Failure Probability |
|---|---|---|---|
| /hbw/unload | 2 | 37 | 0.0541 |
| /vgr/pick_up_and_transport | 3 | 104 | 0.0288 |
| All other activities | 0 | — | 0.0000 |

## 8. Distribution Fitting Summary

| Activity | N | Recommended Family | Fit Method |
|---|---|---|---|
| /hbw/store_empty_bucket | 34 | Uniform | Parametric (KS passed) |
| /hbw/unload | 35 | Triangular | Parametric (KS passed) |
| /ov/burn | 32 | Uniform | Parametric (KS passed) |
| /vgr/pick_up_and_transport | 101 | Triangular | Fallback (no parametric passed KS) |
| /wt/pick_up_and_transport | 29 | Empirical Quantiles | N < 30 |
| /mm/deburr | 19 | Empirical Quantiles | N < 30 |
| /sm/transport | 19 | Empirical Quantiles | N < 30 |
| /hw/human_review | 15 | Empirical Quantiles | N < 30 |
| /hbw/get_empty_bucket | 14 | Empirical Quantiles | N < 30 |
| /sm/sort | 13 | Empirical Quantiles | N < 30 |
| /hbw/store | 13 | Empirical Quantiles | N < 30 |
| /mm/mill | 11 | Empirical Quantiles | N < 30 |
| /ov/temper | 8 | Triangular | N < 30, fallback |
| /mm/drill | 8 | Triangular | N < 30, fallback |
| /dm/drill | 4 | Triangular | N < 30, fallback |
| /dm/lower | 4 | Triangular | N < 30, fallback |
| /pm/punch_gill | 4 | Triangular | N < 30, fallback |
| /mm/transport_from_to | 3 | Triangular | N < 30, fallback |
| /dm/cylindrical_drill | 2 | Triangular | N < 30, fallback |
| /pm/punch_recesses | 2 | Triangular | N < 30, fallback |
| /pm/punch_ribbing | 2 | Triangular | N < 30, fallback |

## 9. Key Observations

1. **/ov/burn**: Observed mean (30.5s) is much shorter than planned preheat target (222s). The planned time represents a preheat target, not actual burn duration. Digital twin uses observed behavior.

2. **/hw/human_review**: Highest variability (CV=1.16) with range from 0.3s to 185s. This reflects real human operator variability.

3. **/vgr/pick_up_and_transport**: Bimodal behavior — vgr_1 serves shop-floor-1 with variable distances (CV=0.42), while vgr_2 serves shop-floor-2 with consistent distances (CV=0.10).

4. **/wt/pick_up_and_transport**: Extremely consistent (CV < 0.01 for both resources), suggesting automated/robotic operation.

5. **Low-sample activities**: DM and PM activities have very few observations due to variant-specific routing. Triangular fallbacks provide reasonable bounds.
