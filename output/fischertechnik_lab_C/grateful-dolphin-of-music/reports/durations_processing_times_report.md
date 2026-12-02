# Durations & Processing Times Report

## 1. Overview

This report documents the extraction of service times (processing durations) for all 21 activities in the Fischertechnik Lab C manufacturing process. Durations are computed as `time:timestamp(complete) − time:timestamp(start)` (actual observed processing time) from the cleaned event log.

**Total paired instances:** 379 activity instances with both start and complete timestamps.

**Exclusions:**
- 5 failure-state instances excluded from duration estimation (2× `/hbw/unload`, 3× `/vgr/pick_up_and_transport`)
- The `/hbw/unload` 0.03s outlier (case WF_101_28) is one of the failure instances, already excluded
- Even incomplete cases contribute valid durations for activities that were fully observed within the window

## 2. Empirical Statistics Per Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 44.05 | 5.77 | 0.131 | 39.98 | 48.13 | triang | 0.000 |
| `/dm/drill` | 4 | 27.91 | 10.94 | 0.392 | 16.61 | 42.74 | triang | 0.000 |
| `/dm/lower` | 4 | 14.94 | 0.24 | 0.016 | 14.74 | 15.21 | triang | 0.000 |
| `/hbw/get_empty_bucket` | 14 | 39.72 | 4.57 | 0.115 | 33.80 | 50.02 | empirical_quantiles | 0.000 |
| `/hbw/store` | 13 | 38.61 | 3.57 | 0.092 | 31.51 | 42.41 | empirical_quantiles | 0.000 |
| `/hbw/store_empty_bucket` | 34 | 38.23 | 3.68 | 0.096 | 31.75 | 45.16 | uniform | 0.000 |
| `/hbw/unload` | 35 | 39.34 | 5.21 | 0.132 | 31.62 | 52.35 | triang | 0.054 |
| `/hw/human_review` | 17 | 42.53 | 52.98 | 1.246 | 0.83 | 186.44 | empirical_quantiles | 0.000 |
| `/mm/deburr` | 19 | 18.11 | 11.95 | 0.660 | 14.76 | 67.43 | empirical_quantiles | 0.000 |
| `/mm/drill` | 8 | 14.91 | 9.17 | 0.615 | 6.16 | 33.74 | triang | 0.000 |
| `/mm/mill` | 11 | 9.86 | 4.78 | 0.485 | 5.96 | 16.76 | empirical_quantiles | 0.000 |
| `/mm/transport_from_to` | 3 | 14.18 | 1.87 | 0.132 | 13.07 | 16.33 | triang | 0.000 |
| `/ov/burn` | 32 | 31.52 | 6.21 | 0.197 | 22.32 | 43.13 | uniform | 0.000 |
| `/ov/temper` | 8 | 53.69 | 2.66 | 0.050 | 52.30 | 59.66 | triang | 0.000 |
| `/pm/punch_gill` | 4 | 27.32 | 1.57 | 0.058 | 25.10 | 28.52 | triang | 0.000 |
| `/pm/punch_recesses` | 2 | 24.70 | 0.12 | 0.005 | 24.62 | 24.79 | triang | 0.000 |
| `/pm/punch_ribbing` | 2 | 24.43 | 0.31 | 0.013 | 24.21 | 24.65 | triang | 0.000 |
| `/sm/sort` | 13 | 13.25 | 3.42 | 0.258 | 9.94 | 23.18 | empirical_quantiles | 0.000 |
| `/sm/transport` | 19 | 20.33 | 9.96 | 0.490 | 15.51 | 60.30 | empirical_quantiles | 0.000 |
| `/vgr/pick_up_and_transport` | 101 | 38.66 | 13.37 | 0.346 | 12.12 | 82.65 | lognorm | 0.029 |
| `/wt/pick_up_and_transport` | 29 | 31.66 | 2.37 | 0.075 | 25.92 | 35.96 | empirical_quantiles | 0.000 |

**Notes:**
- N values reflect success-state instances only (failure instances excluded)
- `/hbw/unload` N=35 excludes 2 failure instances (0.03s and 0.05s durations)
- `/vgr/pick_up_and_transport` N=101 excludes 3 failure instances
- CV = Coefficient of Variation (std/mean)

## 3. Special Cases

### 3.1 `/ov/burn` — Observed vs. Planned Duration
- **Observed mean:** 31.52s (n=32)
- **Planned duration:** 222s (from system metadata)
- **Decision:** Use observed mean (31.52s) for digital twin of actual behavior
- **Distribution:** Uniform(22.32, 43.13) — bimodal pattern suggests two sub-populations (ov_1 vs ov_2), but pooled due to identical resource classes

### 3.2 `/hbw/unload` — Failure Instances Excluded
- 2 failure instances excluded: WF_101_28 (0.031s) and WF_101_26 (0.047s)
- These are real scrap cases, not representative of normal processing
- The 0.03s outlier mentioned in the extraction plan is one of these failure instances
- Remaining 35 success instances: mean=39.34s, std=5.21s

### 3.3 `/vgr/pick_up_and_transport` — Failure Instances Excluded
- 3 failure instances excluded: WF_103_27 (80.90s), WF_104_17 (23.02s), WF_1107_13 (82.98s)
- Remaining 101 success instances: mean=38.66s, std=13.37s
- Failure probability: 3/104 = 0.029

## 4. Low-N Activities (≤5 observations)

| Activity | N | Mean (s) | Notes |
|---|---|---|---|
| `/dm/cylindrical_drill` | 2 | 44.05 | WF_1106 variant only |
| `/pm/punch_recesses` | 2 | 24.70 | WF_103 variant only |
| `/pm/punch_ribbing` | 2 | 24.43 | WF_109 variant only |
| `/mm/transport_from_to` | 3 | 14.18 | WF_1106/WF_1107 variants |
| `/dm/drill` | 4 | 27.91 | WF_1106 variant only |
| `/dm/lower` | 4 | 14.94 | WF_102 variant only |
| `/pm/punch_gill` | 4 | 27.32 | WF_104/WF_1107 variants |

**Distribution fitting:** Triangular distributions used for N<10 (insufficient data for parametric fits). These should be treated as low-confidence estimates.

## 5. Flagged Outliers (Retained)

The following outliers were detected but **retained** as they represent real process variability:

| Activity | Value (s) | Reason |
|---|---|---|
| `/hw/human_review` | 186.44 | High variability in review times (CV=1.25) |
| `/mm/deburr` | 67.43 | Long deburr time (CV=0.66) |
| `/sm/transport` | 60.30 | Long transport time (CV=0.49) |
| `/vgr/pick_up_and_transport` | 82.65 | Long transport time (CV=0.35) |

## 6. Data Quality Notes

- All durations computed from actual start/complete timestamps (not planned times)
- Negative durations: 0 detected
- Zero durations: 0 detected (after excluding failure instances)
- Resources within each class are functionally identical; durations pooled by activity name
- Distribution fitting used moment/tail gate and bootstrap KS testing; empirical quantiles used when parametric fits failed
