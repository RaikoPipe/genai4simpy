# Quantities & Quality Report — Fischertechnik Lab B

## 1. Quantities

**NOT APPLICABLE.** Each case in the event log represents a single workpiece. No batch sizes, multi-unit processing, or quantity multipliers are observed. All 38 cases process exactly one unit.

---

## 2. Activity-Level Failures

### 2.1 Summary

| Metric | Value |
|---|---|
| Total activity instances | 461 |
| Successful completions | 452 |
| Failed completions | 9 |
| **Overall failure rate** | **1.95%** (95% CI: [1.03%, 3.67%]) |

Failures are identified by `lifecycle:state = "failure"` on the `complete` transition row, with `response_status_code` indicating the failure type.

### 2.2 Failure Types

| Status Code | Meaning | Count | Share |
|---|---|---|---|
| 418 | Precondition not met | 7 | 77.8% |
| 401 | Not authorised | 2 | 22.2% |

### 2.3 Failure Rates per Activity

Only 4 of 20 activities experienced failures. Rates are reported as empirical proportions with **Wilson score 95% confidence intervals** (appropriate for small counts).

| Activity | Failures | Attempts | Rate | 95% CI (Wilson) | Status Code |
|---|---|---|---|---|---|
| `/wt/pick_up_and_transport` | 4 | 41 | 9.76% | [3.86%, 22.55%] | 418 |
| `/hbw/store_empty_bucket` | 2 | 37 | 5.41% | [1.50%, 17.70%] | 418 |
| `/hbw/unload` | 2 | 38 | 5.26% | [1.46%, 17.29%] | 401 |
| `/vgr/pick_up_and_transport` | 1 | 127 | 0.79% | [0.14%, 4.33%] | 418 |
| **All other 16 activities** | **0** | **218** | **0.00%** | — | — |

### 2.4 Failure Instances Detail

| Instance ID | Activity | Resource | Case | Variant | Status | Retried? |
|---|---|---|---|---|---|---|
| a_13354 | /hbw/store_empty_bucket | hbw_2 | WF_102_15 | WF_102 | 418 | No |
| a_13611 | /hbw/store_empty_bucket | hbw_2 | WF_104_8 | WF_104 | 418 | No |
| a_14015 | /wt/pick_up_and_transport | wt_1 | WF_104_8 | WF_104 | 418 | Yes (a_14239) |
| a_14055 | /wt/pick_up_and_transport | wt_1 | WF_104_8 | WF_104 | 418 | Yes (a_14239) |
| a_15150 | /hbw/unload | hbw_2 | WF_104_9 | WF_104 | 401 | No |
| a_15339 | /vgr/pick_up_and_transport | vgr_1 | WF_102_16 | WF_102 | 418 | No |
| a_16268 | /hbw/unload | hbw_2 | WF_102_17 | WF_102 | 401 | No |
| a_16539 | /wt/pick_up_and_transport | wt_1 | WF_109_6 | WF_109 | 418 | Yes (a_16822) |
| a_17498 | /wt/pick_up_and_transport | wt_1 | WF_1107_7 | WF_1107 | 418 | Yes (a_17555) |

### 2.5 Retry Behavior

- **5 of 9 failures** were retried within the same case (all on `/wt/pick_up_and_transport`). Retries eventually succeeded.
- **4 of 9 failures** were not retried, resulting in case termination (early exit).
- In case `WF_104_8`, `/wt/pick_up_and_transport` was attempted 4 times: success → failure → failure → success.
- The two `/hbw/unload` failures (status 401) were the first activity in their respective cases and were not retried, causing immediate case termination.

### 2.6 Modelling Recommendation

Given the low failure counts (n ≤ 4 per activity), failure probabilities should be modelled as **empirical rates** rather than fitted distributions. For simulation purposes:

- `/wt/pick_up_and_transport`: p_failure ≈ 0.098 (highest risk activity)
- `/hbw/store_empty_bucket`: p_failure ≈ 0.054
- `/hbw/unload`: p_failure ≈ 0.053
- `/vgr/pick_up_and_transport`: p_failure ≈ 0.008
- All other activities: p_failure ≈ 0.0 (insufficient evidence for non-zero rate)

When a failure occurs, the activity is retried (if not the first activity in the case). Unretried failures at `/hbw/unload` cause immediate case abandonment.

---

## 3. Early Exits (Case-Level Quality)

### 3.1 Summary

| Metric | Value |
|---|---|
| Total cases | 38 |
| Cases completing `/hbw/store` | 14 |
| **Early exits** | **24** |
| **Early exit rate** | **63.2%** |

Early exits represent cases that stopped mid-process (quality gate rejection or other abandonment), not right-censoring from the observation window.

### 3.2 Early Exit Rates by Variant

| Variant | Cases | Completed | Early Exits | Exit Rate |
|---|---|---|---|---|
| WF_101 | 6 | 2 | 4 | 66.7% |
| WF_102 | 5 | 2 | 3 | 60.0% |
| WF_103 | 5 | 0 | 5 | 100.0% |
| WF_104 | 5 | 2 | 3 | 60.0% |
| WF_105 | 4 | 2 | 2 | 50.0% |
| WF_108 | 3 | 2 | 1 | 33.3% |
| WF_109 | 4 | 0 | 4 | 100.0% |
| WF_1106 | 4 | 2 | 2 | 50.0% |
| WF_1107 | 2 | 2 | 0 | 0.0% |

These rates are consistent with the `early_exit_probability` values already captured in the variant spec.

### 3.3 Early Exit Points

The last successfully completed activity before exit:

| Exit Activity | Count | Share |
|---|---|---|
| `/hw/human_review` | 15 | 62.5% |
| `/ov/burn` | 2 | 8.3% |
| `/sm/sort` | 2 | 8.3% |
| `/vgr/pick_up_and_transport` | 1 | 4.2% |
| `/dm/lower` | 1 | 4.2% |
| `/dm/cylindrical_drill` | 1 | 4.2% |
| No successful completion | 2 | 8.3% |

**Key finding:** 62.5% of early exits occur after `/hw/human_review`, strongly suggesting this activity serves as a quality gate where rejected workpieces are scrapped. The 2 cases with no successful completions both failed at `/hbw/unload` (status 401) as their first activity.

### 3.4 Modelling Recommendation

Early exit probabilities are already parameterised per variant in the `variants` spec section (`early_exit_probability` and `early_exit_after`). The empirical data validates these parameters:

- WF_103 and WF_109 have 100% early exit rates (all cases exit before `/hbw/store`)
- WF_1107 has 0% early exit rate (both cases completed)
- The dominant exit point `/hw/human_review` is correctly captured in `early_exit_after` for most variants

---

## 4. Data Quality Notes

- **Small sample warning:** Failure counts per activity are very low (n ≤ 4). Wilson score intervals are wide, especially for `/wt/pick_up_and_transport` (CI spans 3.86%–22.55%). These should be treated as preliminary estimates.
- **No yield/scrap rates** beyond early exits: All 452 successful activity completions produced valid outputs. No partial defects or rework loops were observed beyond the retry pattern described above.
- **Status 401 failures** (2 occurrences) only appear on `/hbw/unload` and always cause immediate case termination. These may represent a system-level authorization issue rather than a stochastic process failure.
