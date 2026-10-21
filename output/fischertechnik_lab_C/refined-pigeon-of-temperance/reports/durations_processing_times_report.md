# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Methodology

- **Source**: "start" lifecycle rows only from `eventlog_cleaned.parquet`
- **Formula**: `duration = operation_end_time − time:timestamp` (in seconds)
- **Grouping**: Per-activity (pooling across resources within each class)
- **Exclusions**:
  - Partial cases: `WF_101_26`, `WF_101_28`, `WF_1107_15` (3 cases, only 1 activity each)
  - Failure instances: 5 instances with `lifecycle:state = "failure"` (2 × `/hbw/unload` from excluded partial cases, 3 × `/vgr/pick_up_and_transport`)
  - `/hbw/unload` 0.03s outlier from `WF_101_28` (data error; planned ~30s, observed 0.03s)
- **Included**: All WF_104 rework instances (not duplicates — genuine rework cycles)
- **Fitting gate**: Parametric fit only if N ≥ 30 AND passes moment/tail gate AND bootstrap KS test (B=99). Otherwise empirical quantiles (N ≥ 10) or triangular fallback (N < 10).

## 2. Per-Activity Duration Summary

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.13 | 39.08 | 46.83 | triang (fallback, N<10) | 0.000 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.40 | 15.81 | 41.95 | triang (fallback, N<10) | 0.000 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.00 | 13.83 | 13.84 | triang (fallback, N<10) | 0.000 |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.11 | 32.95 | 48.11 | empirical_quantiles (N<30) | 0.000 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.09 | 30.73 | 40.19 | empirical_quantiles (N<30) | 0.000 |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.10 | 31.73 | 44.03 | uniform (KS p=0.26) | 0.000 |
| `/hbw/unload` | 34 | 37.99 | 5.07 | 0.13 | 31.59 | 51.20 | triang (KS p=0.37) | 0.000 |
| `/hw/human_review` | 15 | 46.81 | 54.25 | 1.16 | 0.33 | 185.06 | empirical_quantiles (N<30) | 0.000 |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.70 | 13.84 | 66.56 | empirical_quantiles (N<30) | 0.000 |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.66 | 5.08 | 32.20 | triang (fallback, N<10) | 0.000 |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.51 | 5.08 | 14.45 | empirical_quantiles (N<30) | 0.000 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.13 | 0.01 | 12.20 | 12.45 | triang (fallback, N<10) | 0.000 |
| `/ov/burn` | 32 | 30.45 | 6.05 | 0.20 | 21.42 | 41.53 | uniform (KS p=0.17) | 0.000 |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.01 | 51.44 | 53.00 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.07 | 23.86 | 27.69 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.00 | 23.67 | 23.83 | triang (fallback, N<10) | 0.000 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.01 | 23.34 | 23.80 | triang (fallback, N<10) | 0.000 |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.28 | 8.58 | 21.27 | empirical_quantiles (N<30) | 0.000 |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.52 | 14.22 | 58.33 | empirical_quantiles (N<30) | 0.000 |
| `/vgr/pick_up_and_transport` | 101 | 36.27 | 11.97 | 0.33 | 10.84 | 52.20 | triang (KS p=0.09) | 0.029 |
| `/wt/pick_up_and_transport` | 29 | 27.72 | 1.69 | 0.06 | 25.81 | 29.53 | empirical_quantiles (N<30) | 0.000 |

## 3. Distribution Fit Details

### Parametric Fits (N ≥ 30, passed gate)

| Activity | Distribution | Params | KS p-value | AIC |
|---|---|---|---|---|
| `/hbw/store_empty_bucket` | uniform | loc=31.734, scale=12.297 | 0.26 | 174.64 |
| `/hbw/unload` | triang | c≈0, loc=31.593, scale=20.565 | 0.37 | 197.43 |
| `/ov/burn` | uniform | loc=21.421, scale=20.111 | 0.17 | 196.08 |
| `/vgr/pick_up_and_transport` | triang | c=0.977, loc=4.833, scale=47.717 | 0.09 | 751.38 |

### Empirical Quantile Fallbacks (10 ≤ N < 30)

Activities with 10–29 observations use empirical quantile tables (inverse-CDF sampling). These preserve the exact observed mean, spread, and range:

- `/hbw/get_empty_bucket` (N=14)
- `/hbw/store` (N=13)
- `/hw/human_review` (N=15)
- `/mm/deburr` (N=19)
- `/mm/mill` (N=11)
- `/sm/sort` (N=13)
- `/sm/transport` (N=19)
- `/wt/pick_up_and_transport` (N=29)

### Triangular Fallbacks (N < 10)

Activities with fewer than 10 observations use triangular(min, median, max) as a bounded empirical fallback:

- `/dm/cylindrical_drill` (N=2)
- `/dm/drill` (N=4)
- `/dm/lower` (N=4)
- `/mm/drill` (N=8)
- `/mm/transport_from_to` (N=3)
- `/ov/temper` (N=8)
- `/pm/punch_gill` (N=4)
- `/pm/punch_recesses` (N=2)
- `/pm/punch_ribbing` (N=2)

## 4. Failure Probabilities

| Activity | Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/vgr/pick_up_and_transport` | 104 | 3 | 0.0288 |

All other activities had 0 failures among their attempts (after excluding partial cases).

**Failure instances excluded from duration estimation:**
- `WF_104_17` / `/vgr/pick_up_and_transport` (vgr_1) — complete/failure
- `WF_1107_13` / `/vgr/pick_up_and_transport` (vgr_1) — complete/failure
- `WF_103_27` / `/vgr/pick_up_and_transport` (vgr_1) — complete/failure
- `WF_101_26` / `/hbw/unload` (hbw_2) — complete/failure (also excluded as partial case)
- `WF_101_28` / `/hbw/unload` (hbw_2) — complete/failure (also excluded as partial case)

## 5. Flagged Outliers (Retained)

The following outliers were flagged by the fitting tool but **retained** as they represent genuine process variability:

| Activity | Value (s) | Reason |
|---|---|---|
| `/hw/human_review` | 185.06 | Long review time (WF_105_17); genuine variability |
| `/hw/human_review` | 115.72 | Long review time (WF_101_29); genuine variability |
| `/hw/human_review` | 113.86 | Long review time (WF_104_17); genuine variability |
| `/mm/deburr` | 66.56 | Long deburr time; genuine variability |
| `/sm/transport` | 58.33 | Long transport time; genuine variability |

## 6. Data-Defect Removals

| Activity | Case | Value (s) | Reason |
|---|---|---|---|
| `/hbw/unload` | WF_101_28 | 0.03 | Data error: planned time ~30s, observed 0.03s is implausible |
| `/hbw/unload` | WF_101_26 | 0.05 | Partial case: only 1 activity recorded, incomplete workpiece |
| `/hbw/unload` | WF_1107_15 | 46.91 | Partial case: only 1 activity recorded, incomplete workpiece |

## 7. Key Observations

1. **`/ov/burn`**: Observed mean is ~30.5s, NOT the planned 222s. The actual burn cycle is much shorter than planned. Distribution: uniform(21.42, 41.53).

2. **`/hw/human_review`**: Very high CV (1.16) with a bimodal pattern — many short reviews (0.3–7s) and several long reviews (56–185s). This reflects the human-in-the-loop nature of the activity.

3. **`/vgr/pick_up_and_transport`**: Highest volume activity (N=101). Triangular fit with wide range (4.83–52.53s) captures the variability in transport distances.

4. **`/wt/pick_up_and_transport`**: Very low CV (0.06), nearly deterministic. Two clusters around 26s and 29s likely reflect different transport distances.

5. **Low-sample activities**: 9 activities have N < 10. Triangular fallbacks are used; these should be revisited with more data.

6. **Resource pooling**: Activities on multi-resource classes (mm, ov, sm, vgr, wt) pool observations across resources. Single-resource activities (dm_2, hw_1, pm_1, hbw_1, hbw_2) use all their observations directly.
