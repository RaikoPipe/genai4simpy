# Durations & Processing Times Report — Fischertechnik Lab C

## 1. Extraction Methodology

**Service time computation:** `operation_end_time` − `time:timestamp` (on the `start` lifecycle row). This measures actual processing duration, excluding queueing and hand-off delays.

**Grouping:** By activity name only (not activity × resource). Resources are deterministically assigned per activity via variant routing.

**Inclusion criteria:**
- 374 successful activity instances included (lifecycle:state = "success")
- 5 failed instances excluded (service time may be truncated/invalid)
- Completed steps from 24 early-exit cases included (valid service times)
- Retried activity instances included (independent service times)

**Total:** 21 activities, 379 activity instances across 37 cases (374 successful + 5 failed).

**Unit:** All durations in **seconds**.

## 2. Service Time Statistics by Activity

| Activity | N | Mean (s) | Std (s) | CV | Min (s) | Max (s) | Recommended Distribution | Failure Prob. |
|---|---|---|---|---|---|---|---|---|
| /dm/cylindrical_drill | 2 | 42.953 | 5.480 | 0.128 | 39.078 | 46.828 | triang (fallback) | 0.000 |
| /dm/drill | 4 | 27.129 | 10.935 | 0.403 | 15.812 | 41.954 | triang (fallback) | 0.000 |
| /dm/lower | 4 | 13.840 | 0.008 | 0.001 | 13.828 | 13.844 | triang (fallback) | 0.000 |
| /hbw/get_empty_bucket | 14 | 38.381 | 4.226 | 0.110 | 32.953 | 48.109 | empirical_quantiles | 0.000 |
| /hbw/store | 13 | 37.200 | 3.437 | 0.092 | 30.734 | 40.188 | empirical_quantiles | 0.000 |
| /hbw/store_empty_bucket | 34 | 37.013 | 3.702 | 0.100 | 31.734 | 44.031 | uniform | 0.000 |
| /hbw/unload | 35 | 38.249 | 5.220 | 0.137 | 31.593 | 51.200 | triang | 0.054 |
| /hw/human_review | 15 | 46.810 | 54.253 | 1.159 | 0.328 | 185.063 | empirical_quantiles | 0.000 |
| /mm/deburr | 19 | 17.053 | 11.998 | 0.704 | 13.843 | 66.562 | empirical_quantiles | 0.000 |
| /mm/drill | 8 | 13.711 | 9.056 | 0.661 | 5.078 | 32.203 | triang (fallback) | 0.000 |
| /mm/mill | 11 | 8.713 | 4.451 | 0.511 | 5.078 | 14.453 | empirical_quantiles | 0.000 |
| /mm/transport_from_to | 3 | 12.349 | 0.130 | 0.011 | 12.203 | 12.453 | triang (fallback) | 0.000 |
| /ov/burn | 32 | 30.453 | 6.054 | 0.199 | 21.421 | 41.532 | uniform | 0.000 |
| /ov/temper | 8 | 51.717 | 0.520 | 0.010 | 51.437 | 53.000 | triang (fallback) | 0.000 |
| /pm/punch_gill | 4 | 26.559 | 1.809 | 0.068 | 23.859 | 27.688 | triang (fallback) | 0.000 |
| /pm/punch_recesses | 2 | 23.751 | 0.111 | 0.005 | 23.672 | 23.829 | triang (fallback) | 0.000 |
| /pm/punch_ribbing | 2 | 23.571 | 0.320 | 0.014 | 23.344 | 23.797 | triang (fallback) | 0.000 |
| /sm/sort | 13 | 11.775 | 3.347 | 0.284 | 8.578 | 21.266 | empirical_quantiles | 0.000 |
| /sm/transport | 19 | 18.920 | 9.821 | 0.519 | 14.219 | 58.328 | empirical_quantiles | 0.000 |
| /vgr/pick_up_and_transport | 101 | 36.270 | 11.968 | 0.330 | 10.843 | 52.203 | triang | 0.029 |
| /wt/pick_up_and_transport | 29 | 27.715 | 1.692 | 0.061 | 25.812 | 29.531 | empirical_quantiles | 0.000 |

## 3. Distribution Fitting Results

### 3.1 Parametric Fits (N ≥ 30, passed moment/tail gate + bootstrap KS)

| Activity | N | Distribution | Parameters | KS p-value | AIC |
|---|---|---|---|---|---|
| /hbw/store_empty_bucket | 34 | uniform | loc=31.734, scale=12.297 | 0.26 | 174.64 |
| /hbw/unload | 35 | triang | c≈0, loc=31.593, scale=21.134 | 0.27 | 204.62 |
| /ov/burn | 32 | uniform | loc=21.421, scale=20.111 | 0.17 | 196.08 |
| /vgr/pick_up_and_transport | 101 | triang | c=0.977, loc=4.833, scale=47.717 | 0.09 | 751.38 |

### 3.2 Empirical Quantile Fallbacks (10 ≤ N < 30)

Activities with moderate sample sizes that did not pass the parametric fitting gate:

| Activity | N | Reason |
|---|---|---|
| /hbw/get_empty_bucket | 14 | N < 30; no parametric fit passed moment/tail gate |
| /hbw/store | 13 | N < 30; no parametric fit passed moment/tail gate |
| /hw/human_review | 15 | N < 30; high CV (1.16) makes parametric fits unreliable |
| /mm/deburr | 19 | N < 30; high CV (0.70) with outlier at 66.562s |
| /mm/mill | 11 | N < 30; bimodal pattern (cluster near 5.3s and 14.4s) |
| /sm/sort | 13 | N < 30; no parametric fit passed moment/tail gate |
| /sm/transport | 19 | N < 30; high CV (0.52) with outlier at 58.328s |
| /wt/pick_up_and_transport | 29 | N < 30 (just below threshold); bimodal pattern |

### 3.3 Triangular Fallbacks (N < 10)

Very low sample sizes use triangular(min, median, max) as bounded empirical fallback:

| Activity | N | Note |
|---|---|---|
| /dm/cylindrical_drill | 2 | Very low N; high uncertainty |
| /dm/drill | 4 | Moderate variability (CV=0.40) |
| /dm/lower | 4 | Near-constant (CV=0.001) |
| /mm/drill | 8 | High variability (CV=0.66) |
| /mm/transport_from_to | 3 | Near-constant (CV=0.01) |
| /ov/temper | 8 | Near-constant (CV=0.01) |
| /pm/punch_gill | 4 | Low variability (CV=0.07) |
| /pm/punch_recesses | 2 | Very low N; near-constant |
| /pm/punch_ribbing | 2 | Very low N; near-constant |

## 4. Failure Analysis

| Activity | Total Attempts | Failures | Failure Probability |
|---|---|---|---|
| /hbw/unload | 37 | 2 | 5.41% |
| /vgr/pick_up_and_transport | 104 | 3 | 2.88% |
| All other activities | — | 0 | 0.00% |

**Total failures:** 5 out of 379 instances (1.32%). Failed instances are excluded from service time estimation. Failure types observed: HTTP 418 (precondition not met) and HTTP 401 (unauthorised). On failure, the activity is retried.

## 5. Flagged Outliers (Retained)

The following observations show high values relative to their group medians. These are **retained** as they represent real process variability (not data defects):

| Activity | Value (s) | Median (s) | Ratio | Notes |
|---|---|---|---|---|
| /hw/human_review | 185.063 | 27.125 | 6.8× | High variability in human review times |
| /mm/deburr | 66.562 | 14.235 | 4.7× | Possible edge case in deburring |
| /sm/transport | 58.328 | 14.969 | 3.9× | Long transport time |
| /hbw/unload | 51.200 | 36.046 | 1.4× | Within expected range |

No outliers were removed. All flagged values are genuine process variability.

## 6. Low-Confidence Activities

Activities with **N ≤ 4** have very high estimation uncertainty. Their triangular distributions are bounded by observed (min, median, max) but should be treated as provisional:

- `/dm/cylindrical_drill` (N=2)
- `/pm/punch_recesses` (N=2)
- `/pm/punch_ribbing` (N=2)
- `/dm/drill` (N=4)
- `/dm/lower` (N=4)
- `/pm/punch_gill` (N=4)

## 7. Sanity Check: Observed vs. Planned Durations

The `planned_operation_time` column provides nominal durations. Key observations:

- `/ov/burn`: observed mean 30.45s vs. planned ~30s ✓
- `/ov/temper`: observed mean 51.72s vs. planned ~51.5s ✓
- `/dm/lower`: observed mean 13.84s vs. planned ~13.8s ✓
- `/mm/transport_from_to`: observed mean 12.35s vs. planned ~12.3s ✓
- `/pm/punch_recesses`: observed mean 23.75s vs. planned ~23.7s ✓

Observed means are generally close to planned durations, confirming data quality.

## 8. Summary

- **21 activities** extracted with service time distributions
- **4 parametric fits** passed the full validation gate (N ≥ 30)
- **8 empirical quantile** fallbacks (10 ≤ N < 30)
- **9 triangular fallbacks** (N < 10, bounded by min/median/max)
- **5 failures** excluded from estimation; failure probabilities recorded for `/hbw/unload` (5.41%) and `/vgr/pick_up_and_transport` (2.88%)
- **No data defects** identified; all outliers retained as real variability
- **6 low-confidence activities** (N ≤ 4) flagged for future refinement
