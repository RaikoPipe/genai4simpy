# Durations & Processing Times Report

## 1. Overview

This report documents service time extraction and failure probability estimation for all 20 activities observed in the Fischertechnik Lab B event log. Service times are computed as `operation_end_time − time:timestamp` on `start` lifecycle rows, excluding queueing time.

**Data scope:** 1,383 log rows, 461 activity instances, 38 cases, 99-minute observation window.

**Exclusions:**
- 9 failed instances (1.95%) excluded from service time estimation (failed operations may have truncated/anomalous durations).
- 6 zero-duration `/hw/human_review` instances excluded (start and end timestamps identical — data quality artifact).
- Completed activities from early-exit cases **included** (those activities were performed normally before exit).

## 2. Service Time Statistics

All durations in **seconds**.

| Activity | N | Mean | Std | CV | Min | Max | Planned (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|---|
| `/dm/cylindrical_drill` | 4 | 30.82 | 2.65 | 0.09 | 26.91 | 32.81 | 47.0 | triang (n=4) | 0.000 |
| `/dm/lower` | 4 | 13.93 | 0.11 | 0.01 | 13.81 | 14.03 | 14.0 | triang (n=4) | 0.000 |
| `/hbw/get_empty_bucket` | 15 | 39.40 | 5.11 | 0.13 | 33.59 | 51.72 | 46.0 | empirical_quantiles (n=15) | 0.000 |
| `/hbw/store` | 14 | 37.73 | 2.80 | 0.07 | 33.77 | 42.23 | 46.0 | empirical_quantiles (n=14) | 0.000 |
| `/hbw/store_empty_bucket` | 35 | 36.82 | 5.86 | 0.16 | 9.30 | 44.34 | 47.0 | empirical_quantiles (n=35) | 0.054 |
| `/hbw/unload` | 36 | 39.87 | 5.75 | 0.14 | 32.53 | 52.36 | 52.0 | triang (n=36) | 0.053 |
| `/hw/human_review` | 24 | 20.92 | 24.74 | 1.18 | 0.11 | 98.14 | 102.0 | empirical_quantiles (n=24) | 0.000 |
| `/mm/deburr` | 25 | 14.39 | 0.61 | 0.04 | 13.84 | 16.45 | 14.0 | empirical_quantiles (n=25) | 0.000 |
| `/mm/drill` | 7 | 11.13 | 5.46 | 0.49 | 5.28 | 15.66 | 22.0 | triang (n=7) | 0.000 |
| `/mm/mill` | 19 | 7.61 | 4.13 | 0.54 | 4.91 | 14.66 | 5.0 | empirical_quantiles (n=19) | 0.000 |
| `/mm/transport_from_to` | 3 | 15.67 | 6.39 | 0.41 | 11.75 | 23.05 | 12.0 | triang (n=3) | 0.000 |
| `/ov/burn` | 33 | 34.15 | 33.83 | 0.99 | 9.25 | 218.69 | 222.0 | weibull_min (n=33) | 0.000 |
| `/ov/temper` | 14 | 52.69 | 1.28 | 0.02 | 50.92 | 54.36 | 56.0 | empirical_quantiles (n=14) | 0.000 |
| `/pm/punch_gill` | 3 | 27.75 | 0.46 | 0.02 | 27.45 | 28.28 | 35.0 | triang (n=3) | 0.000 |
| `/pm/punch_recesses` | 5 | 23.35 | 0.18 | 0.01 | 23.16 | 23.61 | 39.0 | triang (n=5) | 0.000 |
| `/pm/punch_ribbing` | 5 | 24.75 | 3.70 | 0.15 | 22.83 | 31.36 | 39.0 | triang (n=5) | 0.000 |
| `/sm/sort` | 16 | 14.11 | 9.43 | 0.67 | 8.73 | 47.39 | 12.0 | empirical_quantiles (n=16) | 0.000 |
| `/sm/transport` | 21 | 19.87 | 7.21 | 0.36 | 14.09 | 44.47 | 15.0 | empirical_quantiles (n=21) | 0.000 |
| `/vgr/pick_up_and_transport` | 126 | 37.94 | 11.70 | 0.31 | 11.03 | 55.31 | 40.0 | empirical_quantiles (n=126) | 0.008 |
| `/wt/pick_up_and_transport` | 37 | 27.45 | 1.69 | 0.06 | 25.92 | 29.85 | 22.0 | empirical_quantiles (n=37) | 0.098 |

**Total successful instances used:** 452 (after excluding 9 failures and 6 zero-duration human_review instances).

## 3. Distribution Fitting Summary

### Fitting Methodology

The `fit_activity_durations` tool applies a three-stage gate:
1. **Moment/tail gate:** Candidate parametric distributions must match empirical moments and tail behavior.
2. **Bootstrap KS test:** Surviving distributions pass a Kolmogorov-Smirnov test via bootstrap resampling.
3. **Fallback:** If no parametric fit passes, empirical quantiles are used. For N < 10, triangular distributions are used.

### Distribution Assignments

| Distribution Family | Activities | Rationale |
|---|---|---|
| `empirical_quantiles` | `/hbw/get_empty_bucket`, `/hbw/store`, `/hbw/store_empty_bucket`, `/hw/human_review`, `/mm/deburr`, `/mm/mill`, `/ov/temper`, `/sm/sort`, `/sm/transport`, `/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport` | N ≥ 10 but no parametric distribution passed the full gate (moments + tail + bootstrap KS). Empirical quantile table preserves observed variability. |
| `weibull_min` | `/ov/burn` | N=33, passed all gates. Captures high variability (CV=0.99) with heavy right tail. |
| `triang` | `/dm/cylindrical_drill`, `/dm/lower`, `/hbw/unload`, `/mm/drill`, `/mm/transport_from_to`, `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` | N < 10 (or N=36 for `/hbw/unload` which failed parametric gate). Triangular distribution used as low-sample fallback. |

### Low-Sample Activities (N ≤ 5)

Six activities have ≤5 observations. Triangular distributions were fitted from the available data:

| Activity | N | Mean (s) | Planned (s) | Notes |
|---|---|---|---|---|
| `/mm/transport_from_to` | 3 | 15.67 | 12.0 | Only 3 observations; triangular fit from data. |
| `/pm/punch_gill` | 3 | 27.75 | 35.0 | Only 3 observations; very low variability (CV=0.02). |
| `/dm/cylindrical_drill` | 4 | 30.82 | 47.0 | 4 observations; low variability (CV=0.09). |
| `/dm/lower` | 4 | 13.93 | 14.0 | 4 observations; extremely low variability (CV=0.01). |
| `/pm/punch_recesses` | 5 | 23.35 | 39.0 | 5 observations; very low variability (CV=0.01). |
| `/pm/punch_ribbing` | 5 | 24.75 | 39.0 | 5 observations; moderate variability (CV=0.15). |

**Decision:** Triangular distributions from observed data were retained rather than using planned durations as deterministic fallbacks. The observed means differ substantially from planned values for several activities (e.g., `/dm/cylindrical_drill`: observed 30.8s vs planned 47s; `/pm/punch_recesses`: observed 23.3s vs planned 39s). The observed data, though limited, provides a more accurate reflection of actual processing times.

**Pooling consideration:** The three punching activities (`/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing`) were evaluated for pooling. Their observed means differ (23.3, 27.8, 24.7 seconds) and planned durations differ (39, 35, 39 seconds), suggesting they are distinct operations. Pooling was not performed.

## 4. Failure Probabilities

Failure probabilities are computed from `lifecycle:state` on `complete` rows: `P(failure | activity attempted)`.

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| `/hbw/store_empty_bucket` | 37 | 2 | 0.0541 |
| `/hbw/unload` | 38 | 2 | 0.0526 |
| `/wt/pick_up_and_transport` | 41 | 4 | 0.0976 |
| `/vgr/pick_up_and_transport` | 127 | 1 | 0.0079 |
| All other activities | 218 | 0 | 0.0000 |
| **Total** | **461** | **9** | **0.0195** |

**Key observations:**
- `/wt/pick_up_and_transport` has the highest failure rate (9.76%), with 4 failures out of 41 attempts.
- `/hbw/unload` and `/hbw/store_empty_bucket` each have 2 failures (~5.3%).
- 16 of 20 activities had zero failures in the observation window.

## 5. Flagged Outliers (Retained)

The following outliers were detected but **retained** as they represent genuine process variability:

| Activity | Value (s) | Flag Reason |
|---|---|---|
| `/ov/burn` | 218.69 | Extreme value (max); planned duration is 222s, so this is within expected range despite high CV |
| `/hw/human_review` | 98.14 | High value relative to mean (20.9s); human review times are inherently variable |
| `/sm/sort` | 47.39 | High value relative to mean (14.1s); possible re-sorting or jam |
| `/sm/transport` | 44.47 | High value relative to mean (19.9s); possible transport delay |
| `/hbw/store_empty_bucket` | 9.30 | Low value (min); possible rapid cycle |

## 6. Data Quality Notes

### Zero-Duration Instances (Excluded)

6 instances of `/hw/human_review` had zero service time (start and end timestamps identical). These were excluded from service time estimation as data quality artifacts. The remaining 24 instances were used for fitting.

### No Negative Durations

No negative durations were detected in the dataset.

### Planned vs. Observed Discrepancies

Several activities show notable differences between planned and observed durations:

| Activity | Planned (s) | Observed Mean (s) | Difference |
|---|---|---|---|
| `/ov/burn` | 222.0 | 34.15 | −84.6% (high variability; planned may include idle/wait time) |
| `/hw/human_review` | 102.0 | 20.92 | −79.5% (high variability; many quick reviews) |
| `/dm/cylindrical_drill` | 47.0 | 30.82 | −34.4% |
| `/pm/punch_recesses` | 39.0 | 23.35 | −40.1% |
| `/pm/punch_ribbing` | 39.0 | 24.75 | −36.5% |
| `/mm/mill` | 5.0 | 7.61 | +52.2% |
| `/wt/pick_up_and_transport` | 22.0 | 27.45 | +24.8% |

Observed durations are used for all model parameters; planned durations serve as reference only.

## 7. Assumptions

1. **Grouping by activity name:** Service times are grouped by activity name, not activity × resource. Resources within the same class (e.g., `vgr_1` and `vgr_2`) are assumed functionally identical.
2. **Failed instances excluded:** Failed operation durations are excluded from service time estimation as they may be truncated or anomalous.
3. **Early-exit activities included:** Completed activities from cases that exited early are included in service time estimation — those activities were performed normally.
4. **No pooling performed:** Despite small samples for some activities, pooling was not performed because observed means differ across candidate groups (punching, drilling, transport activities).
5. **Triangular fallback for N < 10:** Activities with fewer than 10 observations use triangular distributions fitted from observed data rather than deterministic planned durations.
6. **Zero-duration exclusion:** 6 zero-duration `/hw/human_review` instances are treated as data quality artifacts and excluded from estimation.
