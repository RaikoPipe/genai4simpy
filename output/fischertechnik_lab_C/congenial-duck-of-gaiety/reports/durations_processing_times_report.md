# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Methodology

Service times were extracted from the event log by pairing `start` → `complete` lifecycle transitions for each activity instance (identified by `identifier:id`). Duration = `complete timestamp − start timestamp` (in seconds).

**Exclusions applied:**
- **5 failure instances** (1.3% of 379 total): excluded from duration estimation. These span 2 activities: `/hbw/unload` (2 failures) and `/vgr/pick_up_and_transport` (3 failures).
- **`/hbw/unload` sub-second outliers:** The 2 failure instances on `/hbw/unload` also had anomalous durations (0.031s and 0.047s). These were excluded as part of the failure exclusion — they are data errors, not valid service times.
- **Early exit cases:** NOT excluded. Their completed activity instances have valid durations.
- **WF_104 rework loop cases:** Included. Their activity durations are valid.

**Grouping:** Service times grouped by activity name only (not by resource), since resources are deterministically assigned per activity per variant.

**Distribution fitting gate:** Parametric fits require N ≥ 30 and must pass moment/tail gate + bootstrap KS test (B=99). Activities with N < 30 use empirical quantile tables (N ≥ 5) or triangular fallback (N < 5).

## 2. Service Time Summary Table

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure p |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 44.05 | 5.77 | 0.13 | 39.98 | 48.13 | triang (fallback, N<5) | 0.000 |
| /dm/drill | 4 | 27.91 | 10.94 | 0.39 | 16.62 | 42.74 | triang (fallback, N<5) | 0.000 |
| /dm/lower | 4 | 14.94 | 0.24 | 0.02 | 14.74 | 15.21 | triang (fallback, N<5) | 0.000 |
| /hbw/get_empty_bucket | 14 | 39.72 | 4.57 | 0.12 | 33.80 | 50.02 | empirical_quantiles | 0.000 |
| /hbw/store | 13 | 38.61 | 3.57 | 0.09 | 31.51 | 42.41 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 34 | 38.23 | 3.68 | 0.10 | 31.75 | 45.16 | uniform | 0.000 |
| /hbw/unload | 35 | 39.34 | 5.21 | 0.13 | 31.62 | 52.35 | triang | 0.054 |
| /hw/human_review | 17 | 42.53 | 52.98 | 1.25 | 0.83 | 186.44 | empirical_quantiles | 0.000 |
| /mm/deburr | 19 | 18.11 | 11.95 | 0.66 | 14.76 | 67.43 | empirical_quantiles | 0.000 |
| /mm/drill | 8 | 14.91 | 9.17 | 0.62 | 6.16 | 33.74 | triang (fallback, N<5) | 0.000 |
| /mm/mill | 11 | 9.86 | 4.78 | 0.48 | 5.96 | 16.76 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 14.18 | 1.87 | 0.13 | 13.07 | 16.33 | triang (fallback, N<5) | 0.000 |
| /ov/burn | 32 | 31.52 | 6.21 | 0.20 | 22.32 | 43.13 | uniform | 0.000 |
| /ov/temper | 8 | 53.69 | 2.66 | 0.05 | 52.30 | 59.66 | triang (fallback, N<5) | 0.000 |
| /pm/punch_gill | 4 | 27.32 | 1.57 | 0.06 | 25.10 | 28.52 | triang (fallback, N<5) | 0.000 |
| /pm/punch_recesses | 2 | 24.70 | 0.12 | 0.00 | 24.62 | 24.79 | triang (fallback, N<5) | 0.000 |
| /pm/punch_ribbing | 2 | 24.43 | 0.31 | 0.01 | 24.21 | 24.65 | triang (fallback, N<5) | 0.000 |
| /sm/sort | 13 | 13.25 | 3.42 | 0.26 | 9.94 | 23.18 | empirical_quantiles | 0.000 |
| /sm/transport | 19 | 20.33 | 9.96 | 0.49 | 15.51 | 60.30 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 101 | 38.66 | 13.37 | 0.35 | 12.12 | 82.65 | lognorm | 0.029 |
| /wt/pick_up_and_transport | 29 | 31.66 | 2.37 | 0.07 | 25.92 | 35.96 | empirical_quantiles | 0.000 |

## 3. Distribution Fit Details

### Parametric Fits (N ≥ 30, passed gate)

| Activity | N | Distribution | Params | KS p-value | AIC |
|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform | loc=31.75, scale=13.41 | 0.72 | 180.53 |
| /hbw/unload | 35 | triang | c=0.21, loc=30.76, scale=22.92 | 0.20 | 209.47 |
| /ov/burn | 32 | uniform | loc=22.32, scale=20.81 | 0.48 | 198.28 |
| /vgr/pick_up_and_transport | 101 | lognorm | s=0.0097, loc=-1330.46, scale=1369.05 | 0.10 | 815.31 |

### Empirical Quantile Tables (5 ≤ N < 30)

Activities with moderate sample sizes use empirical quantile tables for inverse-CDF sampling:
- /hbw/get_empty_bucket (N=14)
- /hbw/store (N=13)
- /hw/human_review (N=17)
- /mm/deburr (N=19)
- /mm/mill (N=11)
- /sm/sort (N=13)
- /sm/transport (N=19)
- /wt/pick_up_and_transport (N=29)

### Triangular Fallbacks (N < 5)

Activities with very few observations use triangular(min, median, max) as a bounded empirical fallback:
- /dm/cylindrical_drill (N=2)
- /dm/drill (N=4)
- /dm/lower (N=4)
- /mm/drill (N=8)
- /mm/transport_from_to (N=3)
- /ov/temper (N=8)
- /pm/punch_gill (N=4)
- /pm/punch_recesses (N=2)
- /pm/punch_ribbing (N=2)

## 4. Failure Instances

| Activity | Failures | Attempts | Failure Rate |
|---|---|---|---|
| /hbw/unload | 2 | 37 | 5.4% |
| /vgr/pick_up_and_transport | 3 | 104 | 2.9% |
| **Total** | **5** | **379** | **1.3%** |

Both activities with failures have `on_failure = "retry"` in the simulation spec.

## 5. Flagged Outliers (Retained)

The following long durations are flagged as statistical outliers (Tukey far fences, k=3) but **retained** as they represent real process variability:

| Activity | Outlier Value (s) | Group Median (s) | Notes |
|---|---|---|---|
| /hw/human_review | 186.44 | 18.87 | High CV (1.25); likely operator-dependent variability |
| /mm/deburr | 67.43 | 15.43 | High CV (0.66); possible setup variation |
| /sm/transport | 60.30 | 17.43 | High CV (0.49); possible queue congestion |

## 6. Data Quality Notes

1. **`/hbw/unload` 0.03s and 0.05s durations:** Two sub-second durations were observed. Both correspond to failure instances and were excluded from estimation via `include_failures=False`. These are data errors (sensor/API timing glitch), not valid service times.

2. **`/ov/burn` actual vs. planned:** Actual observed mean is 31.5s (uniform[22.3, 43.1]). The planned operation time is 222s. We use the actual observed distribution because this is a digital twin of actual behavior.

3. **`/hw/human_review` high variability:** CV = 1.25, with durations ranging from 0.8s to 186.4s. This reflects real operator-dependent review times. Empirical quantile table preserves this heavy-tailed distribution.

4. **Small sample activities:** 9 activities have N < 5 observations. Triangular fallbacks (min, median, max) provide bounded estimates but carry high uncertainty. These should be revisited with more data.

5. **Intra-case concurrency:** 81% of cases exhibit pipelining (overlapping activities). Service times extracted from start→complete timestamps correctly capture actual processing duration regardless of overlaps.
