# Quantities and Quality Report — Fischertechnik Lab

## 1. Overview

| Metric | Value |
|--------|-------|
| Total activity instances | 461 |
| Successful completions | 452 |
| Failed completions | 9 |
| Overall failure rate | 1.95% |
| Activities with failures | 4 of 20 |
| Resources with failures | 3 of 15 |
| Cases with at least one failure | 5 of 38 |
| Cases terminated by failure | 3 of 38 |
| Observed retries | 4 (all on `/wt/pick_up_and_transport`) |

## 2. Failure Counts and Probabilities per Activity

| Activity | Total | Failures | Successes | Failure Rate |
|----------|-------|----------|-----------|-------------|
| `/hbw/store_empty_bucket` | 37 | 2 | 35 | 5.41% |
| `/wt/pick_up_and_transport` | 41 | 4 | 37 | 9.76% |
| `/hbw/unload` | 38 | 2 | 36 | 5.26% |
| `/vgr/pick_up_and_transport` | 127 | 1 | 126 | 0.79% |
| `/hbw/get_empty_bucket` | 15 | 0 | 15 | 0.00% |
| `/hbw/store` | 14 | 0 | 14 | 0.00% |
| `/hw/human_review` | 30 | 0 | 30 | 0.00% |
| `/mm/deburr` | 25 | 0 | 25 | 0.00% |
| `/mm/drill` | 7 | 0 | 7 | 0.00% |
| `/mm/mill` | 19 | 0 | 19 | 0.00% |
| `/mm/transport_from_to` | 3 | 0 | 3 | 0.00% |
| `/ov/burn` | 33 | 0 | 33 | 0.00% |
| `/ov/temper` | 14 | 0 | 14 | 0.00% |
| `/pm/punch_gill` | 3 | 0 | 3 | 0.00% |
| `/pm/punch_recesses` | 5 | 0 | 5 | 0.00% |
| `/pm/punch_ribbing` | 5 | 0 | 5 | 0.00% |
| `/sm/sort` | 16 | 0 | 16 | 0.00% |
| `/sm/transport` | 21 | 0 | 21 | 0.00% |
| `/dm/cylindrical_drill` | 4 | 0 | 4 | 0.00% |
| `/dm/lower` | 4 | 0 | 4 | 0.00% |

## 3. Failure Counts and Probabilities per Activity-Resource

| Activity | Resource | Total | Failures | Failure Rate |
|----------|----------|-------|----------|-------------|
| `/hbw/store_empty_bucket` | hbw_1 | 1 | 0 | 0.00% |
| `/hbw/store_empty_bucket` | hbw_2 | 36 | 2 | 5.56% |
| `/wt/pick_up_and_transport` | wt_1 | 27 | 4 | 14.81% |
| `/wt/pick_up_and_transport` | wt_2 | 14 | 0 | 0.00% |
| `/hbw/unload` | hbw_2 | 38 | 2 | 5.26% |
| `/vgr/pick_up_and_transport` | vgr_1 | 85 | 1 | 1.18% |
| `/vgr/pick_up_and_transport` | vgr_2 | 42 | 0 | 0.00% |

**Key observation:** All failures are concentrated on specific resources:
- `wt_1` accounts for all 4 `/wt/pick_up_and_transport` failures (14.81% failure rate)
- `hbw_2` accounts for all 2 `/hbw/store_empty_bucket` failures (5.56%) and all 2 `/hbw/unload` failures (5.26%)
- `vgr_1` accounts for the single `/vgr/pick_up_and_transport` failure (1.18%)

## 4. Failure Details

### 4.1 Individual Failure Events

| Instance ID | Activity | Resource | Case | Variant | Timestamp |
|-------------|----------|----------|------|---------|-----------|
| a_13354 | `/hbw/store_empty_bucket` | hbw_2 | WF_102_15 | WF_102 | 15:43:32 |
| a_13611 | `/hbw/store_empty_bucket` | hbw_2 | WF_104_8 | WF_104 | 15:47:57 |
| a_14015 | `/wt/pick_up_and_transport` | wt_1 | WF_104_8 | WF_104 | 15:53:17 |
| a_14055 | `/wt/pick_up_and_transport` | wt_1 | WF_104_8 | WF_104 | 15:54:27 |
| a_15150 | `/hbw/unload` | hbw_2 | WF_104_9 | WF_104 | 16:07:28 |
| a_15339 | `/vgr/pick_up_and_transport` | vgr_1 | WF_102_16 | WF_102 | 16:10:46 |
| a_16268 | `/hbw/unload` | hbw_2 | WF_102_17 | WF_102 | 16:20:39 |
| a_16539 | `/wt/pick_up_and_transport` | wt_1 | WF_109_6 | WF_109 | 16:24:15 |
| a_17498 | `/wt/pick_up_and_transport` | wt_1 | WF_1107_7 | WF_1107 | 16:37:33 |

### 4.2 Cases with Failures

| Case | Variant | Failure Count | Failure Activities | Case Outcome |
|------|---------|---------------|-------------------|--------------|
| WF_102_15 | WF_102 | 1 | `/hbw/store_empty_bucket` | Completed (continued after failure) |
| WF_104_8 | WF_104 | 3 | `/hbw/store_empty_bucket`, `/wt/pick_up_and_transport` (×2) | Completed (retried wt, continued) |
| WF_104_9 | WF_104 | 1 | `/hbw/unload` | **Terminated** (no subsequent activities) |
| WF_102_16 | WF_102 | 1 | `/vgr/pick_up_and_transport` | **Terminated** (no subsequent activities) |
| WF_102_17 | WF_102 | 1 | `/hbw/unload` | **Terminated** (no subsequent activities) |
| WF_109_6 | WF_109 | 1 | `/wt/pick_up_and_transport` | Completed (retried wt, continued) |
| WF_1107_7 | WF_1107 | 1 | `/wt/pick_up_and_transport` | Completed (retried wt, continued) |

## 5. Retry Behavior

### 5.1 Observed Retries

Retries were observed exclusively on `/wt/pick_up_and_transport` at `wt_1`:

| Case | Failure Time | Retry Time | Delay (s) | Retry Outcome |
|------|-------------|------------|-----------|---------------|
| WF_104_8 | 15:53:17 | 15:54:27 | 69.8 | failure (2nd attempt) |
| WF_104_8 | 15:54:27 | 15:56:08 | 101.2 | success (3rd attempt) |
| WF_109_6 | 16:24:15 | 16:25:00 | 45.3 | success |
| WF_1107_7 | 16:37:33 | 16:38:23 | 50.5 | success |

**Retry delay statistics:**
- Mean delay: 66.7 seconds
- Median delay: 60.2 seconds
- Min delay: 45.3 seconds
- Max delay: 101.2 seconds

**Retry success rate:** 3 of 4 retries succeeded on first retry; 1 case (WF_104_8) required 2 retries before success.

### 5.2 Non-Retried Failures

Failures on other activities were NOT retried:

| Activity | Resource | Failures | Retried? | Outcome |
|----------|----------|----------|----------|---------|
| `/hbw/store_empty_bucket` | hbw_2 | 2 | No | Process continued (case completed) |
| `/hbw/unload` | hbw_2 | 2 | No | Case terminated |
| `/vgr/pick_up_and_transport` | vgr_1 | 1 | No | Case terminated |

### 5.3 Failure Consequences by Activity

| Activity | Consequence | Cases Affected |
|----------|-------------|----------------|
| `/hbw/store_empty_bucket` | Process continues (failure absorbed) | WF_102_15, WF_104_8 |
| `/wt/pick_up_and_transport` | Automatic retry on same resource (wt_1) | WF_104_8, WF_109_6, WF_1107_7 |
| `/hbw/unload` | Case terminated (no recovery) | WF_104_9, WF_102_17 |
| `/vgr/pick_up_and_transport` | Case terminated (no recovery) | WF_102_16 |

## 6. Early Exit Probabilities per Variant

Early exits are cases that did not reach the final `/hbw/store` activity. These represent genuine process variants where the workpiece exits the system before final storage.

| Variant | Total Cases | Completed (/hbw/store) | Early Exited | Early Exit Rate | Exit Points |
|---------|-------------|----------------------|--------------|-----------------|-------------|
| WF_101 | 6 | 2 | 4 | 66.7% | `/hw/human_review` (3), `/vgr/pick_up_and_transport` (1) |
| WF_102 | 5 | 2 | 3 | 60.0% | `/hw/human_review` (1), `/hbw/unload` (1, failure), `/vgr/pick_up_and_transport` (1, failure) |
| WF_103 | 5 | 0 | 5 | 100.0% | `/hw/human_review` (4), `/ov/burn` (1) |
| WF_104 | 5 | 2 | 3 | 60.0% | `/hw/human_review` (1), `/ov/burn` (1), `/hbw/unload` (1, failure) |
| WF_105 | 4 | 2 | 2 | 50.0% | `/sm/sort` (2) |
| WF_108 | 3 | 2 | 1 | 33.3% | `/hw/human_review` (1) |
| WF_109 | 4 | 0 | 4 | 100.0% | `/hw/human_review` (4) |
| WF_1106 | 4 | 2 | 2 | 50.0% | `/hw/human_review` (1), `/dm/cylindrical_drill` (1) |
| WF_1107 | 2 | 2 | 0 | 0.0% | — |

### 6.1 Notes on Early Exits

- **Failure-induced exits:** 3 of 20 early exits are caused by failures (`/hbw/unload` failures on WF_102_17 and WF_104_9, `/vgr/pick_up_and_transport` failure on WF_102_16). These should be modeled as failure outcomes, not structural early exits.
- **Structural early exits:** 17 of 20 early exits represent genuine process variants where the workpiece legitimately exits before `/hbw/store`.
- **WF_103 and WF_109:** All observed cases exit early (100% early exit rate). These variants never reach `/hbw/store` in the observed data.
- **WF_1107:** All observed cases complete (0% early exit rate). This is the only variant with full completion.

## 7. Success/Failure Outcomes per Activity Instance

### 7.1 Summary Statistics

| Outcome | Count | Percentage |
|---------|-------|------------|
| Success | 452 | 98.05% |
| Failure | 9 | 1.95% |
| **Total** | **461** | **100.00%** |

### 7.2 Outcome Distribution by Resource

| Resource | Total Instances | Successes | Failures | Failure Rate |
|----------|----------------|-----------|----------|-------------|
| vgr_1 | 85 | 84 | 1 | 1.18% |
| vgr_2 | 42 | 42 | 0 | 0.00% |
| wt_1 | 27 | 23 | 4 | 14.81% |
| wt_2 | 14 | 14 | 0 | 0.00% |
| hbw_1 | 29 | 29 | 0 | 0.00% |
| hbw_2 | 74 | 72 | 2 | 2.70% |
| hw_1 | 30 | 30 | 0 | 0.00% |
| mm_1 | 36 | 36 | 0 | 0.00% |
| mm_2 | 13 | 13 | 0 | 0.00% |
| ov_1 | 35 | 35 | 0 | 0.00% |
| ov_2 | 12 | 12 | 0 | 0.00% |
| pm_1 | 13 | 13 | 0 | 0.00% |
| sm_1 | 23 | 23 | 0 | 0.00% |
| sm_2 | 14 | 14 | 0 | 0.00% |
| dm_2 | 8 | 8 | 0 | 0.00% |

## 8. Modelling Recommendations

### 8.1 Failure Probabilities

For simulation modeling, use the following empirical failure probabilities:

| Activity-Resource | Failure Probability | Sample Size | Confidence |
|-------------------|-------------------|-------------|------------|
| `/wt/pick_up_and_transport` @ wt_1 | 0.148 | 27 | Moderate |
| `/hbw/store_empty_bucket` @ hbw_2 | 0.056 | 36 | Moderate |
| `/hbw/unload` @ hbw_2 | 0.053 | 38 | Moderate |
| `/vgr/pick_up_and_transport` @ vgr_1 | 0.012 | 85 | Good |
| All other activity-resource combos | 0.000 | varies | Low (no failures observed) |

### 8.2 Retry Modeling

- **`/wt/pick_up_and_transport`**: Model as retry-on-same-resource with exponential backoff. Observed retry delays: 45–101 seconds (mean 66.7s). All retries eventually succeeded.
- **`/hbw/store_empty_bucket`**: No retry observed; failure is absorbed and process continues. Model as non-fatal error.
- **`/hbw/unload`**: No retry observed; failure leads to case termination. Model as fatal error.
- **`/vgr/pick_up_and_transport`**: No retry observed; failure leads to case termination. Model as fatal error.

### 8.3 Low-Sample Caveats

- Activities with 0 observed failures have small sample sizes (3–16 instances). The true failure probability may be non-zero but was not observed in this dataset.
- For activities with 0 failures and N < 10, consider using an upper bound estimate (e.g., 3/N rule: 95% confidence upper bound ≈ 3/N).

## 9. Data Quality Notes

1. **No censored cases:** All 38 cases are fully observed within the data window.
2. **Failure preservation:** All 9 failures are preserved in the cleaned dataset.
3. **Retry detection:** Retries were identified by checking for subsequent instances of the same activity for the same case after a failure. Only `/wt/pick_up_and_transport` exhibited retry behavior.
4. **Case termination:** 3 cases terminated due to failures (no subsequent activities after the failure event).
5. **Sample size limitations:** Failure probabilities for activities with 0 failures should be interpreted with caution due to limited sample sizes.
