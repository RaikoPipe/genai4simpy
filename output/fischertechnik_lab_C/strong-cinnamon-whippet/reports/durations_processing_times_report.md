# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Overview

This report documents the extraction of actual service durations from the cleaned event log for all 21 activities in the Fischertechnik Lab C manufacturing simulation.

**Data Source:** `eventlog_cleaned.parquet` (1,137 rows × 11 columns)
**Duration Definition:** `time:timestamp` on `start` row → `time:timestamp` on `complete` row (execution time on resource only, excludes queueing)
**Grouping Strategy:** By activity name (resources within a class are interchangeable)

## 2. Sample Summary

| Metric | Value |
|---|---|
| Total activity instances (start events) | 379 |
| Successful completions | 374 |
| Failed instances (excluded) | 5 |
| Valid duration observations | 374 |
| Activities | 21 |
| Workpieces (cases) | 37 |
| Variants | 9 |

### Exclusions

| Exclusion | Count | Reason |
|---|---|---|
| Failure instances | 5 | `lifecycle:state = "failure"` — aborted activities, not valid service times |
| `/hbw/unload` near-zero outliers | 2 | Both near-zero observations (0.03s, 0.05s) are failure instances, already excluded |

**Note:** The 2 `/hbw/unload` near-zero observations (0.031s and 0.047s) identified as data errors in the extraction plan are both failure instances and are automatically excluded from duration estimation.

### Failure Instances Detail

| Case | Activity | Resource | Duration (s) |
|---|---|---|---|
| WF_104_17 | /vgr/pick_up_and_transport | vgr_1 | 23.022 |
| WF_101_26 | /hbw/unload | hbw_2 | 0.047 |
| WF_1107_13 | /vgr/pick_up_and_transport | vgr_1 | 82.976 |
| WF_101_28 | /hbw/unload | hbw_2 | 0.031 |
| WF_103_27 | /vgr/pick_up_and_transport | vgr_1 | 80.897 |

## 3. Per-Activity Duration Statistics

All durations in **seconds**. Statistics computed from successful completions only.

| Activity | N | Mean | Std | CV | Min | Median | Max | Recommended Distribution | Failure Rate |
|---|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 44.05 | 5.77 | 0.13 | 39.98 | 44.05 | 48.13 | triang (fallback) | 0.000 |
| /dm/drill | 4 | 27.91 | 10.94 | 0.39 | 16.62 | 26.14 | 42.74 | triang (fallback) | 0.000 |
| /dm/lower | 4 | 14.94 | 0.24 | 0.02 | 14.74 | 14.90 | 15.21 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | 14 | 39.72 | 4.57 | 0.11 | 33.80 | 37.90 | 50.02 | triang | 0.000 |
| /hbw/store | 13 | 38.61 | 3.57 | 0.09 | 31.51 | 40.37 | 42.41 | triang | 0.000 |
| /hbw/store_empty_bucket | 34 | 38.23 | 3.68 | 0.10 | 31.75 | 37.63 | 45.16 | uniform | 0.000 |
| /hbw/unload | 35 | 39.34 | 5.21 | 0.13 | 31.62 | 37.05 | 52.35 | triang | 0.054 |
| /hw/human_review | 17 | 42.53 | 52.98 | 1.25 | 0.83 | 18.87 | 186.44 | expon | 0.000 |
| /mm/deburr | 19 | 18.11 | 11.95 | 0.66 | 14.76 | 15.43 | 67.43 | gamma | 0.000 |
| /mm/drill | 8 | 14.91 | 9.17 | 0.62 | 6.16 | 15.94 | 33.74 | triang (fallback) | 0.000 |
| /mm/mill | 11 | 9.86 | 4.78 | 0.48 | 5.96 | 6.83 | 16.76 | gamma | 0.000 |
| /mm/transport_from_to | 3 | 14.18 | 1.87 | 0.13 | 13.07 | 13.13 | 16.33 | triang (fallback) | 0.000 |
| /ov/burn | 32 | 31.52 | 6.21 | 0.20 | 22.32 | 32.34 | 43.13 | uniform | 0.000 |
| /ov/temper | 8 | 53.69 | 2.66 | 0.05 | 52.30 | 52.41 | 59.66 | triang (fallback) | 0.000 |
| /pm/punch_gill | 4 | 27.32 | 1.57 | 0.06 | 25.10 | 27.82 | 28.52 | triang (fallback) | 0.000 |
| /pm/punch_recesses | 2 | 24.70 | 0.12 | 0.00 | 24.62 | 24.70 | 24.79 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | 2 | 24.43 | 0.31 | 0.01 | 24.21 | 24.43 | 24.65 | triang (fallback) | 0.000 |
| /sm/sort | 13 | 13.25 | 3.42 | 0.26 | 9.94 | 13.19 | 23.18 | gamma | 0.000 |
| /sm/transport | 19 | 20.33 | 9.96 | 0.49 | 15.51 | 17.43 | 60.30 | gamma | 0.000 |
| /vgr/pick_up_and_transport | 101 | 38.66 | 13.37 | 0.35 | 12.12 | 43.47 | 82.65 | lognorm | 0.029 |
| /wt/pick_up_and_transport | 29 | 31.66 | 2.37 | 0.07 | 25.92 | 32.16 | 35.96 | triang | 0.000 |

## 4. Distribution Fitting Details

### Fitting Methodology

- **Parametric gate:** Moments check, tail ratio check, bootstrap KS test (B=99)
- **Minimum N for parametric:** 10 observations
- **Fallback for N < 10:** Triangular distribution bounded by (min, median, max)
- **Failure probability:** Computed as `failed_attempts / total_attempts` per activity

### Parametric Fits (N ≥ 10, passed gate)

| Activity | N | Distribution | Key Parameters | KS p-value | Mean Rel. Err |
|---|---|---|---|---|---|
| /hbw/get_empty_bucket | 14 | triang | loc=33.80, scale=18.43 | 0.88 | 0.6% |
| /hbw/store | 13 | triang | loc=29.61, scale=12.80 | 0.20 | 1.2% |
| /hbw/store_empty_bucket | 34 | uniform | loc=31.75, scale=13.41 | 0.72 | 0.6% |
| /hbw/unload | 35 | triang | loc=30.76, scale=22.92 | 0.20 | 1.6% |
| /hw/human_review | 17 | expon | loc=0.83, scale=41.70 | 0.08 | 0.0% |
| /mm/deburr | 19 | gamma | a=0.255, loc=14.76, scale=22.42 | 0.13 | 13.1% |
| /mm/mill | 11 | gamma | a=0.606, loc=5.96, scale=4.64 | 0.37 | 11.0% |
| /ov/burn | 32 | uniform | loc=22.32, scale=20.81 | 0.48 | 3.8% |
| /sm/sort | 13 | gamma | a=0.641, loc=9.94, scale=4.03 | 0.42 | 5.4% |
| /sm/transport | 19 | gamma | a=0.317, loc=15.51, scale=17.70 | 0.48 | 3.9% |
| /vgr/pick_up_and_transport | 101 | lognorm | s=0.0097, loc=-1330.46, scale=1369.05 | 0.10 | 0.0% |
| /wt/pick_up_and_transport | 29 | triang | loc=24.81, scale=11.38 | 0.08 | 1.7% |

### Triangular Fallbacks (N < 10)

| Activity | N | Min | Median | Max | Mean |
|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 39.98 | 44.05 | 48.13 | 44.05 |
| /dm/drill | 4 | 16.62 | 26.14 | 42.74 | 27.91 |
| /dm/lower | 4 | 14.74 | 14.90 | 15.21 | 14.94 |
| /mm/drill | 8 | 6.16 | 15.94 | 33.74 | 14.91 |
| /mm/transport_from_to | 3 | 13.07 | 13.13 | 16.33 | 14.18 |
| /ov/temper | 8 | 52.30 | 52.41 | 59.66 | 53.69 |
| /pm/punch_gill | 4 | 25.10 | 27.82 | 28.52 | 27.32 |
| /pm/punch_recesses | 2 | 24.62 | 24.70 | 24.79 | 24.70 |
| /pm/punch_ribbing | 2 | 24.21 | 24.43 | 24.65 | 24.43 |

## 5. Key Observations & Special Cases

### /ov/burn: Actual vs Planned Duration
- **Actual observed mean:** 31.52s (uniform, range 22.3–43.1s)
- **Planned duration:** 222s (system target)
- **Decision:** Use actual observed duration. The planned duration is a system target that does not reflect actual oven behavior. This is critical for digital twin fidelity.

### /hw/human_review: High Variability
- **CV = 1.25** — extremely high coefficient of variation
- Range: 0.83s to 186.44s (224× ratio)
- Fitted as exponential (shifted by 0.83s minimum)
- This reflects genuine human variability in review times

### /vgr/pick_up_and_transport: Largest Sample
- **N = 101** — most observed activity (appears in all variants)
- Fitted as lognormal with excellent fit (KS p=0.10, mean rel. err = 0.0%)
- Failure rate: 2.9% (3 failures out of 104 attempts)

### /hbw/unload: Failure Rate
- **Failure rate: 5.4%** (2 failures out of 37 attempts)
- Both failures produced near-zero durations (0.03s, 0.05s) — data errors
- Duration distribution from 35 successful completions: mean 39.34s

## 6. Low-Confidence Activities (N ≤ 4)

The following activities have very few observations and use triangular fallback distributions:

| Activity | N | Confidence | Notes |
|---|---|---|---|
| /dm/cylindrical_drill | 2 | **Low** | Only WF_1106 variant; very narrow range |
| /pm/punch_recesses | 2 | **Low** | Only WF_103 variant; very narrow range |
| /pm/punch_ribbing | 2 | **Low** | Only WF_109 variant; very narrow range |
| /mm/transport_from_to | 3 | **Low** | WF_106/WF_107 variants only |
| /dm/drill | 4 | **Low** | WF_102/WF_108 variants |
| /dm/lower | 4 | **Low** | WF_102 variant only; very low CV (0.016) |
| /pm/punch_gill | 4 | **Low** | WF_104/WF_107 variants; low CV (0.058) |

**Recommendation:** These distributions should be validated with additional data when available. The triangular fallbacks are conservative bounds based on observed min/median/max.

## 7. Outlier Analysis

Outliers were detected using Tukey's method (IQR × 3) but **NOT removed** — they represent genuine process variability:

| Activity | Flagged Outliers | Action |
|---|---|---|
| /hw/human_review | 186.44s (max) | Kept — genuine human variability |
| /mm/deburr | 67.43s (max) | Kept — genuine process variability |
| /sm/transport | 60.30s (max) | Kept — genuine process variability |
| /vgr/pick_up_and_transport | 82.65s (max) | Kept — genuine process variability |

No data-defect removals were performed beyond the 5 failure instances (which include the 2 `/hbw/unload` near-zero observations).

## 8. Resource Pooling Validation

All activities were grouped by activity name (not activity × resource). Resources within each class are interchangeable:

| Resource Class | Resources | Activities |
|---|---|---|
| dm | dm_2 | /dm/cylindrical_drill, /dm/drill, /dm/lower |
| hbw | hbw_1, hbw_2 | /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store |
| hw | hw_1 | /hw/human_review |
| mm | mm_1, mm_2 | /mm/deburr, /mm/drill, /mm/mill, /mm/transport_from_to |
| ov | ov_1, ov_2 | /ov/burn, /ov/temper |
| pm | pm_1 | /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| sm | sm_1, sm_2 | /sm/sort, /sm/transport |
| vgr | vgr_1, vgr_2 | /vgr/pick_up_and_transport |
| wt | wt_1, wt_2 | /wt/pick_up_and_transport |

## 9. Summary

- **374 valid duration observations** across 21 activities extracted from 37 workpieces
- **5 failure instances** excluded (2 `/hbw/unload`, 3 `/vgr/pick_up_and_transport`)
- **12 activities** received parametric fits (N ≥ 10, passed moment/tail/KS gate)
- **9 activities** use triangular fallbacks (N < 10)
- **2 activities** have non-zero failure rates: `/hbw/unload` (5.4%), `/vgr/pick_up_and_transport` (2.9%)
- All distributions written to `simulation_spec.json` activities section
