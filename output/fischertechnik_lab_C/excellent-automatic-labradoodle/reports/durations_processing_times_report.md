# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Methodology

| Parameter | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (1,137 rows, 379 activity instances, 37 cases) |
| Duration computation | `operation_end_time` − `time:timestamp` from **start** transition rows only |
| Unit | Seconds |
| Outlier handling | `/hbw/unload`: 2 sub-second outliers (0.03s, 0.05s) excluded as data errors |
| Failure handling | 5 failures across 379 instances (1.3%); included in duration extraction |
| Cases used | All 379 activity instances (including incomplete cases) minus 2 outliers = 377 |

## 2. Per-Activity Duration Statistics

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | 5.48 | 0.128 | 39.08 | 46.83 | triang (N<10) | 0.000 |
| `/dm/drill` | 4 | 27.13 | 10.93 | 0.403 | 15.81 | 41.95 | triang (N<10) | 0.000 |
| `/dm/lower` | 4 | 13.84 | 0.01 | 0.001 | 13.83 | 13.84 | triang (N<10) | 0.000 |
| `/hbw/get_empty_bucket` | 14 | 38.38 | 4.23 | 0.110 | 32.95 | 48.11 | empirical_quantiles | 0.000 |
| `/hbw/store` | 13 | 37.20 | 3.44 | 0.092 | 30.73 | 40.19 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 34 | 37.01 | 3.70 | 0.100 | 31.73 | 44.03 | uniform | 0.000 |
| `/hbw/unload` | 35 | 38.25 | 5.22 | 0.136 | 31.59 | 51.20 | triang | 0.054 |
| `/hw/human_review` | 17 | 41.30 | 53.08 | 1.285 | 0.00 | 185.06 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 19 | 17.05 | 12.00 | 0.704 | 13.84 | 66.56 | empirical_quantiles | 0.000 |
| `/mm/drill` | 8 | 13.71 | 9.06 | 0.661 | 5.08 | 32.20 | triang (N<10) | 0.000 |
| `/mm/mill` | 11 | 8.71 | 4.45 | 0.511 | 5.08 | 14.45 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | 3 | 12.35 | 0.13 | 0.011 | 12.20 | 12.45 | triang (N<10) | 0.000 |
| `/ov/burn` | 32 | 30.45 | 6.05 | 0.199 | 21.42 | 41.53 | uniform | 0.000 |
| `/ov/temper` | 8 | 51.72 | 0.52 | 0.010 | 51.44 | 53.00 | triang (N<10) | 0.000 |
| `/pm/punch_gill` | 4 | 26.56 | 1.81 | 0.068 | 23.86 | 27.69 | triang (N<10) | 0.000 |
| `/pm/punch_recesses` | 2 | 23.75 | 0.11 | 0.005 | 23.67 | 23.83 | triang (N<10) | 0.000 |
| `/pm/punch_ribbing` | 2 | 23.57 | 0.32 | 0.014 | 23.34 | 23.80 | triang (N<10) | 0.000 |
| `/sm/sort` | 13 | 11.78 | 3.35 | 0.284 | 8.58 | 21.27 | empirical_quantiles | 0.000 |
| `/sm/transport` | 19 | 18.92 | 9.82 | 0.519 | 14.22 | 58.33 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | 104 | 36.37 | 12.03 | 0.331 | 10.84 | 52.20 | empirical_quantiles | 0.029 |
| `/wt/pick_up_and_transport` | 29 | 27.71 | 1.69 | 0.061 | 25.81 | 29.53 | empirical_quantiles | 0.000 |

## 3. Failure Rates

| Activity | Failures | Total Instances | Failure Probability |
|---|---|---|---|
| `/hbw/unload` | 2 | 37 | 0.054 (5.4%) |
| `/vgr/pick_up_and_transport` | 3 | 104 | 0.029 (2.9%) |
| **Total** | **5** | **379** | **1.3%** |

All 5 failures occurred on `complete` transitions with `lifecycle:state = "failure"`. No failures were observed on other activities.

## 4. Outlier Handling

### 4.1 `/hbw/unload` — Excluded (Data Error)

Two instances had durations of 0.03s and 0.05s, which are clearly data recording errors (the activity involves physical bucket unloading and should take ~30-50s). These 2 instances were excluded from statistics. Remaining N=35.

### 4.2 `/hw/human_review` — High Variability (Retained)

CV = 1.285, range 0.00–185.06s. This reflects genuine variability in human review times (some reviews are quick, others require extended inspection). All instances retained.

### 4.3 `/mm/deburr` — Right-skewed (Retained)

CV = 0.704, max = 66.56s vs median ≈ 14.23s. One long instance (66.56s) is flagged as an outlier by Tukey fences but retained as real process variability.

### 4.4 `/sm/transport` — Right-skewed (Retained)

CV = 0.519, max = 58.33s vs median ≈ 14.97s. One long instance (58.33s) is flagged but retained.

## 5. Low-Count Activities (N ≤ 4)

Six activities have ≤4 instances. Distribution fitting is unreliable for these; triangular distributions were used as fallback:

| Activity | N | Mean (s) | Note |
|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 42.95 | Very low count; triang fallback |
| `/dm/drill` | 4 | 27.13 | Low count; triang fallback |
| `/dm/lower` | 4 | 13.84 | Near-fixed (CV=0.001); triang fallback |
| `/mm/transport_from_to` | 3 | 12.35 | Near-fixed (CV=0.011); triang fallback |
| `/pm/punch_gill` | 4 | 26.56 | Low count; triang fallback |
| `/pm/punch_recesses` | 2 | 23.75 | Very low count; triang fallback |
| `/pm/punch_ribbing` | 2 | 23.57 | Very low count; triang fallback |

## 6. Special Notes

### 6.1 `/ov/burn` — Observed vs Planned

- **Planned duration:** 222s (from `planned_operation_time`)
- **Observed mean:** 30.45s (from actual timestamps)
- **Decision:** Use observed ~30.45s. The planned time is a system configuration target, not actual behavior.

### 6.2 `/vgr/pick_up_and_transport` — Distribution Override

The initial lognorm fit produced degenerate parameters (s≈0.01, loc≈-1330, scale≈1369) due to the optimizer finding a near-deterministic solution. Replaced with empirical quantiles from all 104 observations for numerical stability.

### 6.3 `/dm/lower` and `/mm/transport_from_to` — Near-Fixed Durations

Both activities have CV < 0.01, indicating nearly constant service times. Triangular distributions with very narrow ranges were fitted.

## 7. Summary

- **21 activities** extracted with service time distributions
- **377 valid duration observations** (379 minus 2 data errors)
- **5 activities** with parametric fits (uniform, triang for N<10)
- **11 activities** with empirical quantile tables
- **5 activities** with triangular fallback (N ≤ 4)
- **2 activities** with non-zero failure probabilities (`/hbw/unload`: 5.4%, `/vgr/pick_up_and_transport`: 2.9%)
- All distributions written to `simulation_spec.json` → `activities` section
