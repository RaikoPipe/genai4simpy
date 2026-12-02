# Quantities and Quality Report — Fischertechnik Lab B

## 1. Scope and Data Summary

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` (1,383 rows, 19 columns) |
| Activity instances | 461 (452 success, 9 failure) |
| Cases (workpieces) | 38 |
| Activities | 20 distinct |
| Observation window | 5,943.71 s (~99 min) |
| Overall failure rate | 9/461 = **1.95%** |

## 2. Failure Probability per Activity

Failure probability is computed as `failed_instances / total_instances` for each activity, using all 461 instances (both success and failure).

| Activity | Total | Success | Failures | Failure Probability |
|---|---|---|---|---|
| `/hbw/store_empty_bucket` | 37 | 35 | 2 | **0.0541** |
| `/hbw/unload` | 38 | 36 | 2 | **0.0526** |
| `/wt/pick_up_and_transport` | 41 | 37 | 4 | **0.0976** |
| `/vgr/pick_up_and_transport` | 127 | 126 | 1 | **0.0079** |
| `/dm/cylindrical_drill` | 4 | 4 | 0 | 0.0000 |
| `/dm/lower` | 4 | 4 | 0 | 0.0000 |
| `/hbw/get_empty_bucket` | 15 | 15 | 0 | 0.0000 |
| `/hbw/store` | 14 | 14 | 0 | 0.0000 |
| `/hw/human_review` | 30 | 30 | 0 | 0.0000 |
| `/mm/deburr` | 25 | 25 | 0 | 0.0000 |
| `/mm/drill` | 7 | 7 | 0 | 0.0000 |
| `/mm/mill` | 19 | 19 | 0 | 0.0000 |
| `/mm/transport_from_to` | 3 | 3 | 0 | 0.0000 |
| `/ov/burn` | 33 | 33 | 0 | 0.0000 |
| `/ov/temper` | 14 | 14 | 0 | 0.0000 |
| `/pm/punch_gill` | 3 | 3 | 0 | 0.0000 |
| `/pm/punch_recesses` | 5 | 5 | 0 | 0.0000 |
| `/pm/punch_ribbing` | 5 | 5 | 0 | 0.0000 |
| `/sm/sort` | 16 | 16 | 0 | 0.0000 |
| `/sm/transport` | 21 | 21 | 0 | 0.0000 |

### 2.1 Failure Distribution by Activity

Failures are concentrated in 4 activities:

| Activity | Failures | % of Total Failures |
|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 44.4% |
| `/hbw/store_empty_bucket` | 2 | 22.2% |
| `/hbw/unload` | 2 | 22.2% |
| `/vgr/pick_up_and_transport` | 1 | 11.1% |

The `/wt/pick_up_and_transport` activity has the highest failure probability (9.76%) and accounts for nearly half of all failures. This is the most failure-prone activity in the system.

### 2.2 Failure Distribution by Resource

| Resource | Failures | Activities Affected |
|---|---|---|
| `hbw_2` | 4 | `/hbw/unload` (2), `/hbw/store_empty_bucket` (2) |
| `wt_1` | 4 | `/wt/pick_up_and_transport` (4) |
| `vgr_1` | 1 | `/vgr/pick_up_and_transport` (1) |

All failures occur on `hbw_2`, `wt_1`, or `vgr_1`. No failures observed on `hbw_1`, `vgr_2`, `wt_2`, or any other resource.

## 3. Retry Delay Analysis

### 3.1 Retry Identification

For each failed instance, we searched for the subsequent `start` transition on the same activity and same case, occurring after the failure timestamp.

**4 out of 9 failures** were followed by a retry. **5 failures** had no retry (case exited or continued without retrying the failed activity).

### 3.2 Retry Delays Observed

All 4 retries occurred on `/wt/pick_up_and_transport`:

| Instance | Case | Activity | Resource | Failure Time | Retry Start Time | Delay (s) |
|---|---|---|---|---|---|---|
| `a_14015` | WF_104_8 | `/wt/pick_up_and_transport` | wt_1 | 15:53:17.516 | 15:53:29.433 | **11.9** |
| `a_14055` | WF_104_8 | `/wt/pick_up_and_transport` | wt_1 | 15:54:27.283 | 15:55:39.038 | **71.8** |
| `a_16539` | WF_109_6 | `/wt/pick_up_and_transport` | wt_1 | 16:24:15.519 | 16:24:31.341 | **15.8** |
| `a_17498` | WF_1107_7 | `/wt/pick_up_and_transport` | wt_1 | 16:37:33.469 | 16:37:54.701 | **21.2** |

### 3.3 Retry Delay Statistics

| Statistic | Value |
|---|---|
| Count | 4 |
| Mean | 30.2 s |
| Std Dev | 28.0 s |
| Min | 11.9 s |
| Max | 71.8 s |
| Median | 18.5 s |

The retry delays range from ~12 s to ~72 s, with a mean of 30.2 s. The high standard deviation relative to the mean reflects the small sample size and the outlier at 71.8 s (second consecutive failure on WF_104_8).

### 3.4 Failures Without Retry

5 failed instances had no subsequent retry:

| Instance | Case | Activity | Resource | Reason |
|---|---|---|---|---|
| `a_13354` | WF_102_15 | `/hbw/store_empty_bucket` | hbw_2 | Concurrent step; case continued on main path |
| `a_13611` | WF_104_8 | `/hbw/store_empty_bucket` | hbw_2 | Concurrent step; case continued on main path |
| `a_15150` | WF_104_9 | `/hbw/unload` | hbw_2 | First-step failure; case abandoned (3 events only) |
| `a_15339` | WF_102_16 | `/vgr/pick_up_and_transport` | vgr_1 | Truncation artifact (excluded per context guidance) |
| `a_16268` | WF_102_17 | `/hbw/unload` | hbw_2 | First-step failure; case abandoned (3 events only) |

**Key observations:**
- The 2 `/hbw/store_empty_bucket` failures occurred on concurrent steps (running in parallel with `/ov/burn`). The case continued on the main processing path without retrying the failed concurrent step.
- The 2 `/hbw/unload` failures (WF_104_9, WF_102_17) were first-step failures — the case could not proceed and was abandoned.
- The 1 `/vgr/pick_up_and_transport` failure (WF_102_16) is a truncation artifact and excluded per context guidance.

## 4. Quality Metrics Summary

### 4.1 Failure Probabilities (for simulation)

| Activity | Failure Probability | Sample Size | Notes |
|---|---|---|---|
| `/wt/pick_up_and_transport` | 0.0976 | 41 | Highest failure rate; 4 retries observed |
| `/hbw/store_empty_bucket` | 0.0541 | 37 | Concurrent step; failures don't block main path |
| `/hbw/unload` | 0.0526 | 38 | First-step failures cause case abandonment |
| `/vgr/pick_up_and_transport` | 0.0079 | 127 | Single failure; no retry (truncation artifact) |
| All other activities | 0.0000 | — | No failures observed |

### 4.2 Retry Delay (for simulation)

| Parameter | Value | Source |
|---|---|---|
| Distribution | Empirical (n=4) | All retries on `/wt/pick_up_and_transport` |
| Mean | 30.2 s | 4 observations |
| Values | [11.9, 15.8, 21.2, 71.8] | Seconds |

### 4.3 Early Exits (NOT quality metrics)

24 cases exit early (before reaching `/hbw/store`). These are **routing-level exits** captured in the variant spec (`early_exit_probability` and `early_exit_after` fields). They are **not** activity failures and are not included in quality metrics.

## 5. Assumptions and Caveats

1. **Small sample sizes**: Failure probabilities are based on small samples (2–4 failures per activity). The `/wt/pick_up_and_transport` failure rate of 9.76% has wide confidence intervals.
2. **Retry delays**: Only 4 retry observations exist, all on `/wt/pick_up_and_transport`. No retries observed for other activities. The empirical distribution should be used with caution.
3. **Concurrent step failures**: `/hbw/store_empty_bucket` failures on concurrent steps do not block the main processing path. These may not require retry logic in the simulation.
4. **First-step failures**: `/hbw/unload` failures result in case abandonment (no retry). These represent scrap at entry.
5. **Truncation artifact**: WF_102_16 (a_15339) is excluded as a truncation artifact per context guidance.
6. **Resource-specific failures**: All failures occur on specific resources (`hbw_2`, `wt_1`, `vgr_1`). Resource-specific failure rates could be modeled if sample sizes increase.
7. **No yield/scrap columns**: The dataset does not contain explicit yield or scrap columns. Quality is inferred from `lifecycle:state` transitions.
