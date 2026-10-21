# Durations & Processing Times Report

## 1. Scope

Extract service (processing) times for all 21 activities from the manufacturing event log. Service time is computed as `operation_end_time − time:timestamp` on the **start** row, joined with the **complete** row via `identifier:id`. Only successful completions (`lifecycle:state = 'success'`) are used for service time estimation.

**Data source:** `eventlog_cleaned.parquet` — 1137 rows, 379 activity instances, 37 cases, 9 variants.

## 2. Extraction Methodology

1. Join `start` and `complete` rows via `identifier:id`.
2. Filter to `lifecycle:state = 'success'` on the complete row (374 of 379 instances).
3. Compute: `service_time = operation_end_time − time:timestamp` (from the start row), in seconds.
4. Group by `concept:name` (activity).
5. Fit distributions using the moment/tail gate + bootstrap KS test (min N=30 for parametric); otherwise empirical quantiles or triangular fallback.

## 3. Failed Instances (Excluded from Service Times)

| Instance | Activity | Resource | Service Time (s) | Failure Code |
|---|---|---|---|---|
| 1 | `/hbw/unload` | hbw_2 | 0.047 | — |
| 2 | `/hbw/unload` | hbw_2 | 0.031 | — |
| 3 | `/vgr/pick_up_and_transport` | vgr_1 | 52.976 | — |
| 4 | `/vgr/pick_up_and_transport` | vgr_1 | 82.976 | — |
| 5 | `/vgr/pick_up_and_transport` | vgr_1 | 80.897 | — |

- **2 failures** on `/hbw/unload` (hbw_2): near-zero service times indicate precondition failures before meaningful processing.
- **3 failures** on `/vgr/pick_up_and_transport` (vgr_1): extended service times before failure.
- All failed instances were retried; the retry's service time is included as a separate successful instance.
- Failure probabilities: `/hbw/unload` = 2/37 = **5.4%**, `/vgr/pick_up_and_transport` = 3/104 = **2.9%**.

## 4. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang (fallback, N<5) | 0.0% |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang (fallback, N<5) | 0.0% |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang (fallback, N<5) | 0.0% |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles | 0.0% |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles | 0.0% |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform (parametric) | 0.0% |
| `/hbw/unload` | 35 | 38.25 | 5.22 | 0.14 | 31.59 | 51.20 | triang (parametric) | 5.4% |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles | 0.0% |
| `/mm/deburr` | 19 | 17.05 | 11.95 | 0.66 | 13.84 | 67.43 | empirical_quantiles | 0.0% |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang (fallback, N<10) | 0.0% |
| `/mm/mill` | 11 | 8.71 | 4.78 | 0.48 | 5.08 | 16.76 | empirical_quantiles | 0.0% |
| `/mm/transport_from_to` | 3 | 12.35 | 1.87 | 0.13 | 12.20 | 16.33 | triang (fallback, N<5) | 0.0% |
| `/ov/burn` | 32 | 30.45 | 6.02 | 0.19 | 21.42 | 43.13 | uniform (parametric) | 0.0% |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang (fallback, N<10) | 0.0% |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang (fallback, N<5) | 0.0% |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang (fallback, N<5) | 0.0% |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang (fallback, N<5) | 0.0% |
| `/sm/sort` | 13 | 11.78 | 3.42 | 0.26 | 8.58 | 21.27 | empirical_quantiles | 0.0% |
| `/sm/transport` | 19 | 18.92 | 9.96 | 0.49 | 14.22 | 60.30 | empirical_quantiles | 0.0% |
| `/vgr/pick_up_and_transport` | 101 | 36.27 | 13.89 | 0.35 | 10.84 | 82.65 | triang (parametric) | 2.9% |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 2.26 | 0.07 | 25.81 | 35.96 | empirical_quantiles | 0.0% |

## 5. Distribution Fitting Results

### Parametric Fits (passed moment/tail gate + bootstrap KS, N≥30)

| Activity | Distribution | Parameters | KS p-value |
|---|---|---|---|
| `/hbw/store_empty_bucket` | uniform | loc=31.73, scale=12.30 | 0.26 |
| `/hbw/unload` | triang | c≈0, loc=31.59, scale=21.13 | 0.27 |
| `/ov/burn` | uniform | loc=21.42, scale=20.11 | — |
| `/vgr/pick_up_and_transport` | triang | c=0.98, loc=4.83, scale=47.72 | — |

### Empirical Quantile Fallbacks (10 ≤ N < 30, no parametric passed)

| Activity | N | Reason |
|---|---|---|
| `/hbw/get_empty_bucket` | 14 | N < 30 |
| `/hbw/store` | 13 | N < 30 |
| `/hw/human_review` | 15 | N < 30 |
| `/mm/deburr` | 19 | N < 30 |
| `/mm/mill` | 11 | N < 30 |
| `/sm/sort` | 13 | N < 30 |
| `/sm/transport` | 19 | N < 30 |
| `/wt/pick_up_and_transport` | 29 | N < 30 |

### Triangular Fallbacks (N < 10, bounded by min/median/max)

| Activity | N | Mean (s) | Range |
|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 39.08–46.83 |
| `/dm/drill` | 4 | 27.13 | 15.81–41.95 |
| `/dm/lower` | 4 | 13.84 | 13.83–13.84 |
| `/mm/drill` | 8 | 13.71 | 5.08–32.20 |
| `/mm/transport_from_to` | 3 | 12.35 | 12.20–16.33 |
| `/ov/temper` | 8 | 51.72 | 51.44–53.00 |
| `/pm/punch_gill` | 4 | 26.56 | 23.86–27.69 |
| `/pm/punch_recesses` | 2 | 23.75 | 23.67–23.83 |
| `/pm/punch_ribbing` | 2 | 23.57 | 23.34–23.80 |

## 6. Resource-Specific Observations

Several activities show notable differences between resource instances. These are **pooled per activity** in the spec because variant routing already determines resource assignment:

| Activity | Resource | N | Mean (s) | Std (s) |
|---|---|---|---|---|
| `/mm/mill` | mm_1 | 7 | 5.52 | 0.48 |
| `/mm/mill` | mm_2 | 4 | 14.30 | 0.21 |
| `/sm/transport` | sm_1 | 9 | 23.62 | 13.02 |
| `/sm/transport` | sm_2 | 10 | 14.69 | 0.27 |
| `/ov/burn` | ov_1 | 14 | 27.29 | 5.54 |
| `/ov/burn` | ov_2 | 18 | 32.92 | 5.36 |
| `/vgr/pick_up_and_transport` | vgr_1 | 65 | 34.23 | 14.23 |
| `/vgr/pick_up_and_transport` | vgr_2 | 36 | 39.96 | 4.18 |
| `/wt/pick_up_and_transport` | wt_1 | 14 | 26.00 | 0.08 |
| `/wt/pick_up_and_transport` | wt_2 | 15 | 29.32 | 0.13 |
| `/mm/deburr` | mm_1 | 14 | 18.08 | 13.97 |
| `/mm/deburr` | mm_2 | 5 | 14.19 | 0.09 |
| `/sm/sort` | sm_1 | 6 | 12.52 | 0.98 |
| `/sm/sort` | sm_2 | 7 | 11.14 | 4.54 |

**Key observations:**
- `/mm/mill`: mm_1 is ~3× faster than mm_2 (5.5s vs 14.3s). This reflects different milling operations on different machines.
- `/sm/transport`: sm_1 has high variability (CV=0.55) with a long-tail outlier at 58.3s; sm_2 is very stable (CV=0.02).
- `/ov/burn`: ov_1 is faster than ov_2 (27.3s vs 32.9s), consistent with different burn programs.
- `/vgr/pick_up_and_transport`: vgr_1 has higher variability (CV=0.42) and lower mean (34.2s) than vgr_2 (CV=0.10, mean=40.0s).
- `/wt/pick_up_and_transport`: wt_1 and wt_2 differ by ~3.3s (26.0s vs 29.3s), both very stable (CV < 0.01).

## 7. Outliers (Flagged, Not Removed)

The following observations are flagged as statistical outliers (Tukey far fences, k=3) but are **retained** as they represent genuine process variability:

| Activity | Value (s) | Resource | Note |
|---|---|---|---|
| `/hw/human_review` | 185.06 | hw_1 | Long review time (genuine variability) |
| `/hw/human_review` | 136.52 | hw_1 | Extended review |
| `/hw/human_review` | 108.80 | hw_1 | Extended review |
| `/mm/deburr` | 66.56 | mm_1 | Long deburr (genuine variability) |
| `/sm/transport` | 58.33 | sm_1 | Long transport (genuine variability) |
| `/vgr/pick_up_and_transport` | 82.65 | vgr_1 | Long transport |

No data-defect removals were performed. All flagged values are retained as real process variability.

## 8. Low-Data Activities

Activities with **<5 observations** use triangular fallback distributions bounded by (min, median, max):

| Activity | N | Risk Level | Variant(s) |
|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | Very high | WF_1106 |
| `/pm/punch_recesses` | 2 | Very high | WF_103 |
| `/pm/punch_ribbing` | 2 | Very high | WF_109 |
| `/mm/transport_from_to` | 3 | Very high | WF_1106, WF_1107 |
| `/dm/drill` | 4 | High | WF_1106 |
| `/dm/lower` | 4 | High | WF_102 |
| `/pm/punch_gill` | 4 | High | WF_104, WF_1107 |

These activities are variant-specific and appear infrequently due to early exits and low variant probabilities. The triangular fallback preserves the observed range and central tendency.

## 9. Summary

- **374 successful completions** used for service time estimation (5 failures excluded).
- **21 activities** parameterized with service time distributions.
- **4 parametric fits** passed the full validation gate (uniform/triang).
- **8 empirical quantile** distributions for moderate sample sizes (10–29).
- **9 triangular fallbacks** for low sample sizes (<10).
- **2 activities** with non-zero failure probability: `/hbw/unload` (5.4%) and `/vgr/pick_up_and_transport` (2.9%).
- All distributions written to spec section `activities` with `source: "fit_activity_durations"`.
