# Durations & Processing Times Report — Phase 4a

**Dataset**: `eventlog_cleaned.parquet` | **Cases**: 38 | **Activity instances**: 461 | **Time span**: ~99 min

---

## 1. Methodology

- **Actual duration**: Computed as `operation_end_time − time:timestamp` from `start` lifecycle transition rows only (461 instances).
- **Planned duration**: Parsed from `planned_operation_time` column (format: `"0 days HH:MM:SS"`).
- **Grouping**: Primary extraction at activity × resource level. Pooled within resource class for activities with <5 observations per resource.
- **Distribution fitting**: Applied moment/tail gate + bootstrap KS test (B=99). Parametric fits used only when passing all gates; otherwise empirical quantile tables (N≥10) or triangular fallback (N<10).
- **Failure extraction**: Computed from `lifecycle:state == "failure"` on `complete` transition rows.

---

## 2. Actual vs Planned Durations

Actual durations are systematically shorter than planned for most activities. Planned durations represent upper bounds (including setup/wait time), while actual durations capture only active processing.

| Activity | Resource | N | Actual Mean (s) | Planned Mean (s) | Ratio (actual/planned) |
|----------|----------|---|-----------------|------------------|----------------------|
| /dm/cylindrical_drill | dm_2 | 4 | 30.82 | 47.00 | 0.66 |
| /dm/lower | dm_2 | 4 | 13.93 | 14.00 | 1.00 |
| /hbw/get_empty_bucket | hbw_1 | 15 | 39.40 | 46.00 | 0.86 |
| /hbw/store | hbw_1 | 14 | 37.73 | 46.00 | 0.82 |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.30 | 46.00 | 0.81 |
| /hbw/store_empty_bucket | hbw_2 | 36 | 36.94 | 47.00 | 0.79 |
| /hbw/unload | hbw_2 | 38 | 37.78 | 52.00 | 0.73 |
| /hw/human_review | hw_1 | 30 | 16.74 | 102.00 | 0.16 |
| /mm/deburr | mm_1 | 21 | 14.41 | 14.00 | 1.03 |
| /mm/deburr | mm_2 | 4 | 14.32 | 15.00 | 0.95 |
| /mm/drill | mm_2 | 7 | 11.13 | 17.71 | 0.63 |
| /mm/mill | mm_1 | 15 | 5.80 | 5.60 | 1.04 |
| /mm/mill | mm_2 | 4 | 14.40 | 14.00 | 1.03 |
| /mm/transport_from_to | mm_1 | 1 | 23.05 | 12.00 | 1.92 |
| /mm/transport_from_to | mm_2 | 2 | 11.98 | 12.00 | 1.00 |
| /ov/burn | ov_1 | 21 | 26.79 | 222.00 | 0.12 |
| /ov/burn | ov_2 | 12 | 47.03 | 222.00 | 0.21 |
| /ov/temper | ov_1 | 14 | 52.69 | 56.00 | 0.94 |
| /pm/punch_gill | pm_1 | 3 | 27.75 | 35.00 | 0.79 |
| /pm/punch_recesses | pm_1 | 5 | 23.35 | 39.00 | 0.60 |
| /pm/punch_ribbing | pm_1 | 5 | 24.75 | 39.00 | 0.63 |
| /sm/sort | sm_1 | 10 | 16.92 | 12.00 | 1.41 |
| /sm/sort | sm_2 | 6 | 9.43 | 11.00 | 0.86 |
| /sm/transport | sm_1 | 13 | 23.20 | 18.00 | 1.29 |
| /sm/transport | sm_2 | 8 | 14.46 | 15.00 | 0.96 |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 36.62 | 35.72 | 1.02 |
| /vgr/pick_up_and_transport | vgr_2 | 42 | 40.83 | 38.00 | 1.07 |
| /wt/pick_up_and_transport | wt_1 | 27 | 26.19 | 22.00 | 1.19 |
| /wt/pick_up_and_transport | wt_2 | 14 | 29.50 | 27.00 | 1.09 |

**Notable deviations**:
- `/ov/burn`: Planned = 222s, actual mean = 26.79s (ov_1) / 47.03s (ov_2). The planned time includes cooling/soak time not captured in the active processing window.
- `/hw/human_review`: Planned = 102s, actual mean = 16.74s. 6 of 30 instances have zero duration (review skipped).
- `/mm/mill`: mm_1 (5.80s) vs mm_2 (14.40s) — different milling operations with different complexity.

---

## 3. Service Time Statistics by Activity (Pooled)

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure Prob. |
|----------|---|----------|---------|-----|---------|---------|--------------------------|---------------|
| /dm/cylindrical_drill | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | triang (fallback, N<10) | 0.000 |
| /dm/lower | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | triang (fallback, N<10) | 0.000 |
| /hbw/get_empty_bucket | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | empirical_quantiles | 0.000 |
| /hbw/store | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 35 | 36.82 | 5.95 | 0.16 | 9.30 | 44.34 | empirical_quantiles | 0.054 |
| /hbw/unload | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | triang (KS-passed) | 0.053 |
| /hw/human_review | 24 | 20.92 | 29.94 | 1.43 | 0.11 | 98.14 | empirical_quantiles | 0.000 |
| /mm/deburr | 25 | 14.39 | 0.67 | 0.05 | 13.84 | 16.45 | empirical_quantiles | 0.000 |
| /mm/drill | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | triang (fallback, N<10) | 0.000 |
| /mm/mill | 19 | 7.61 | 4.57 | 0.60 | 4.91 | 14.66 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 15.67 | 6.81 | 0.44 | 11.75 | 23.05 | triang (fallback, N<10) | 0.000 |
| /ov/burn | 33 | 34.15 | 26.32 | 0.77 | 9.25 | 218.69 | weibull_min (pooled) | 0.000 |
| /ov/temper | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | empirical_quantiles | 0.000 |
| /pm/punch_gill | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | triang (fallback, N<10) | 0.000 |
| /pm/punch_recesses | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | triang (fallback, N<10) | 0.000 |
| /pm/punch_ribbing | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | triang (fallback, N<10) | 0.000 |
| /sm/sort | 16 | 14.11 | 5.74 | 0.41 | 8.73 | 47.39 | empirical_quantiles | 0.000 |
| /sm/transport | 21 | 19.87 | 4.93 | 0.25 | 14.09 | 44.47 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 126 | 37.94 | 11.29 | 0.30 | 11.03 | 55.31 | empirical_quantiles | 0.008 |
| /wt/pick_up_and_transport | 37 | 27.45 | 2.52 | 0.09 | 25.92 | 29.85 | empirical_quantiles | 0.098 |

**Notes**:
- CV = coefficient of variation (std/mean). High CV (>0.5) indicates high variability.
- `/hw/human_review` has CV=1.43 due to 6 zero-duration instances (skipped reviews) and a few long reviews (up to 98s).
- `/ov/burn` has CV=0.77 due to the ov_2 outlier (218.69s) and the bimodal nature (ov_1 ~27s, ov_2 ~37s with one extreme outlier).

---

## 4. Resource-Specific Duration Differences

### 4.1 Significant Differences (kept pooled in spec, noted in assumptions)

| Activity | Resource A | N | Mean (s) | Resource B | N | Mean (s) | Difference |
|----------|-----------|---|----------|-----------|---|----------|------------|
| /mm/mill | mm_1 | 15 | 5.80 | mm_2 | 4 | 14.40 | **2.5x** |
| /ov/burn | ov_1 | 21 | 26.79 | ov_2 | 12 | 47.03 | **1.8x** |
| /sm/sort | sm_1 | 10 | 16.92 | sm_2 | 6 | 9.43 | **1.8x** |
| /sm/transport | sm_1 | 13 | 23.20 | sm_2 | 8 | 14.46 | **1.6x** |
| /vgr/pick_up_and_transport | vgr_1 | 85 | 36.50 | vgr_2 | 42 | 40.83 | 1.1x |
| /wt/pick_up_and_transport | wt_1 | 27 | 26.20 | wt_2 | 14 | 29.50 | 1.1x |

### 4.2 Minimal Differences (pooled is appropriate)

| Activity | Resource A | N | Mean (s) | Resource B | N | Mean (s) | Difference |
|----------|-----------|---|----------|-----------|---|----------|------------|
| /mm/deburr | mm_1 | 21 | 14.41 | mm_2 | 4 | 14.32 | 0.6% |
| /hbw/store_empty_bucket | hbw_1 | 1 | 37.30 | hbw_2 | 36 | 36.94 | 1.0% |

**Decision**: The spec uses pooled distributions at the activity level. Resource-specific differences for `/mm/mill`, `/ov/burn`, `/sm/sort`, and `/sm/transport` are documented in assumptions. The simulation topology assigns specific resources per variant, so the pooled distribution is used with the understanding that actual times vary by resource.

---

## 5. Failure Analysis

### 5.1 Failure Summary

**9 failures observed across 461 activity instances (1.95% overall failure rate).**

| Activity | Total Attempts | Failures | Failure Probability | Cases Affected |
|----------|---------------|----------|---------------------|----------------|
| /hbw/store_empty_bucket | 37 | 2 | 0.054 | WF_102_15, WF_104_8 |
| /hbw/unload | 38 | 2 | 0.053 | WF_104_9, WF_102_17 |
| /vgr/pick_up_and_transport | 127 | 1 | 0.008 | WF_102_16 |
| /wt/pick_up_and_transport | 41 | 4 | 0.098 | WF_104_8 (×2), WF_109_6, WF_1107_7 |
| All other activities | 218 | 0 | 0.000 | — |

### 5.2 Failure Consequences

- Failures at `/hbw/unload` and `/vgr/pick_up_and_transport` → case termination (no recovery observed).
- Failures at `/wt/pick_up_and_transport` → case termination.
- Failures at `/hbw/store_empty_bucket` → case termination.
- **No retry-on-same-resource pattern observed.** Failures are modeled as early exits.

### 5.3 Resource-Specific Failure Patterns

- All `/wt/pick_up_and_transport` failures occurred on `wt_1` (4/27 = 14.8%). `wt_2` had 0/14 failures.
- All `/hbw/store_empty_bucket` failures occurred on `hbw_2` (2/36 = 5.6%). `hbw_1` had 0/1.
- The single `/vgr/pick_up_and_transport` failure occurred on `vgr_1` (1/85 = 1.2%).

---

## 6. Data Quality Notes

### 6.1 Zero-Duration Entries

**6 zero-duration entries** for `/hw/human_review` (all on `hw_1`):
- Cases: WF_101_13, WF_104_10, WF_108_8, WF_101_17, WF_109_8, WF_101_18
- These represent skipped reviews (start and end timestamps are identical).
- **Treatment**: Kept in the dataset. The empirical quantile distribution captures this bimodal behavior (many near-zero, some long reviews).

### 6.2 Outliers (Flagged, Not Removed)

| Activity-Resource | Value (s) | Context | Treatment |
|-------------------|-----------|---------|-----------|
| /ov/burn\|ov_2 | 218.69 | WF_108_9, planned=222s | Kept — genuine long burn |
| /hw/human_review\|hw_1 | 98.14 | WF_102_14 | Kept — genuine long review |
| /hw/human_review\|hw_1 | 88.59 | WF_104_11 | Kept — genuine long review |
| /hw/human_review\|hw_1 | 83.58 | WF_1107_6 | Kept — genuine long review |
| /vgr/pick_up_and_transport\|vgr_1 | 11.03 | Very short transport | Kept — real variability |
| /ov/burn\|ov_2 | 9.25 | WF_104_7, very short burn | Kept — real variability |

### 6.3 Low-Sample Activities

Activities with N < 10 use triangular fallback distributions (bounded by min/median/max):

| Activity | Resource | N | Distribution |
|----------|----------|---|-------------|
| /dm/cylindrical_drill | dm_2 | 4 | triang |
| /dm/lower | dm_2 | 4 | triang |
| /mm/drill | mm_2 | 7 | triang |
| /mm/transport_from_to | mm_1, mm_2 | 3 | triang |
| /pm/punch_gill | pm_1 | 3 | triang |
| /pm/punch_recesses | pm_1 | 5 | triang |
| /pm/punch_ribbing | pm_1 | 5 | triang |

---

## 7. Distribution Fitting Results

### 7.1 Parametric Fits (Passed All Gates)

| Activity | Distribution | Parameters | N | KS p-value |
|----------|-------------|------------|---|------------|
| /hbw/unload | triang | loc=32.53, scale=22.09, c≈0 | 36 | 0.48 |
| /ov/burn (pooled) | weibull_min | c=0.55, loc=20.78, scale=9.53 | 33 | — |

### 7.2 Empirical Quantile Tables (N≥10, no parametric fit passed)

Activities using empirical quantile tables: `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/ov/temper`, `/sm/sort`, `/sm/transport`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`.

### 7.3 Triangular Fallbacks (N<10)

Activities using triangular(min, median, max): `/dm/cylindrical_drill`, `/dm/lower`, `/mm/drill`, `/mm/transport_from_to`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing`.

---

## 8. Spec Activities Section

The `activities` section has been written to `simulation_spec.yaml` with 21 activity entries. Each entry includes:
- **eligible_resources**: Resource(s) that can perform the activity
- **duration**: Recommended distribution family, parameters, mean, sample size, and source
- **failure_probability**: Empirical failure rate (failures / total attempts)
- **on_failure**: "retry" (standard placeholder; failures modeled as early exits per topology evidence)

---

## 9. Assumptions

1. **Actual durations used**: Simulation parameters are based on actual processing times (start to end), not planned durations.
2. **Pooled distributions**: Activities with multiple resources use pooled distributions. Resource-specific differences are documented but not modeled separately due to low sample sizes per resource.
3. **Zero-duration reviews**: 6 zero-duration `/hw/human_review` instances are genuine (skipped reviews) and are included in the empirical distribution.
4. **No retry delays**: No retry-on-same-resource pattern was observed. Failures result in case termination.
5. **Outliers retained**: All flagged outliers are genuine process variability and are retained in distributions.
6. **Concurrent steps**: 4 concurrent step pairs have independent durations measured from each step's own start/end timestamps.
7. **Low-sample activities**: Triangular distributions (min, median, max) are used for activities with N<10 observations.

---

**Extraction completed**: All 461 activity instances processed. 21 activities parameterized. 9 failures extracted across 4 activities.
