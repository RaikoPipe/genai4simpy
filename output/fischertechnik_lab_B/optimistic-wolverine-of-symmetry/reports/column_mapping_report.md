# Column Mapping Report — Fischertechnik Lab B Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| File | `work_files/eventlog.parquet` |
| Rows × columns | 1383 × 20 |
| Activity instances | 461 (each exactly 3 rows: `scheduled` → `start` → `complete`) |
| Cases (workpieces/orders) | 38 |
| Product variants (`process_model_id`) | 9 (WF_101 … WF_1107) |
| Activities (`concept:name`) | 20 |
| Resources (`org:resource`) | 15 machines |
| Outcomes | 452 success, 9 failure (7× HTTP 418 precondition not met, 2× HTTP 401 not authorised) |
| Time window | 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (horizon ≈ 5943.7 s ≈ 99 min) |
| Missing values | 6358 cell-missing (22.99%), all in non-key columns; **no missing values in any key column** |
| Duplicate rows | 0 |

Key structural facts (verified):
- Every `identifier:id` has exactly the transition tuple `(scheduled, start, complete)`; `event_id` is 1:1 with `identifier:id`.
- `case` = `process_model_id` + `_` + order number (e.g. `WF_101_13`); prefix matches variant on 100% of rows.
- Service time = `operation_end_time` − `time:timestamp` on the **start** row (mean 30.4 s, median 31.9 s, max 218.7 s). `operation_end_time` on start rows equals the complete row's timestamp (max deviation 33 s, only on failed instances).
- `complete_service_time` (complete rows) ≈ scheduled→complete span incl. queueing (max deviation 30.8 s, only on 2 failed instances).
- `planned_operation_time` is the **nominal** duration (22 distinct values), not the observed one.
- Retries of failed operations appear as new instances of the same case (up to 6 instances of one case+activity, e.g. `/hbw/store_empty_bucket` on `hbw_2`).
- Timestamps are ISO-8601 with **mixed precision** (some without microseconds) — parse with `format='ISO8601'`.
- `human_workstation_green_button_pressed` is set only on `/hw/human_review` rows (87 rows / 29 instances).

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event time of the lifecycle row (ISO-8601, mixed precision) | Event timestamp: queue entry (`scheduled`), service start (`start`), service end (`complete`) | Yes | Keep |
| `operation_end_time` | Actual service end time (carried on all rows; meaningful on `start` rows) | Service end; service time = this − start-row `time:timestamp` | Yes | Keep |
| `lifecycle:transition` | `scheduled` / `start` / `complete` | Lifecycle column | Yes | Keep |
| `lifecycle:state` | `assigned` / `inProgress` / `success` / `failure` | Outcome column (success/failure on `complete` rows) | Yes | Keep |
| `identifier:id` | Activity instance id (461 unique, 3 rows each) | Instance link | Yes | Keep |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant identifier | No | Drop (redundant) |
| `case` | Workpiece/order id (38; = variant + `_` + order no.) | Case id | Yes | Keep |
| `case:concept:name` | Identical values to `case` | Redundant | No | Drop |
| `process_model_id` | Product variant / workflow model (9) | Variant | Yes | Keep |
| `concept:name` | Activity name (20, e.g. `/mm/mill`, `/ov/burn`) | Activity | Yes | Keep |
| `org:resource` | Executing machine (15; suffix `_1`/`_2` = shop floor) | Resource | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (22 values) | Planned duration | Yes | Keep |
| `complete_service_time` | scheduled→complete span incl. queueing (complete rows only) | Total response time | Yes | Keep |
| `response_status_code` | 200 OK / 418 precondition not met / 401 not authorised (complete rows only) | Failure detail | Yes | Keep |
| `unsatisfied_condition_description` | Which precondition(s) failed (27 rows) | Failure detail | Yes | Keep |
| `parameters` | Activity parameters (start/end positions, burn size/thickness, hbw slot, use_nfc) | Activity parameters | Yes | Keep |
| `requested_service_url` | REST URL encoding activity + resource + parameters | Redundant with the above | No | Drop |
| `SubProcessID` | Subprocess UUID (924 missing) | Not needed | No | Drop |
| `current_task` | Free-text task description (937 missing) | Not needed | No | Drop |
| `human_workstation_green_button_pressed` | Green-button flag, only on `/hw/human_review` (87 rows) | Not needed (per context) | No | Drop |

## 3. Log Schema (confirmed via `set_log_schema`)

Lifecycle layout — one row per lifecycle transition, rows of one activity instance linked by `identifier:id`:

| Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` |
| end_col | — (service end = `time:timestamp` of the `complete` row; `operation_end_time` on start rows is the equivalent) |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value (queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verification: 461 instances, 38 cases, 20 activities, 15 resources; enabled observed on 100% of instances (waiting times fully observable); 452 success / 9 failure; no warnings.

## 4. Window

- `t0` = 2021-06-30T15:24:34.013477+00:00
- horizon = 5943.71 s (last event 2021-06-30T17:03:37.726+00:00)

## 5. Excluded Columns (proposed, pending confirmation)

`event_id`, `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `human_workstation_green_button_pressed` — all redundant, missing-heavy, or explicitly not needed. No rows are dropped (no missing key values, no duplicates).

## 6. Cleaning Summary

Proposed (not yet applied — awaiting confirmation):
- Drop 6 columns listed in §5.
- No row drops: all key columns (`case`, `identifier:id`, `org:resource`, `time:timestamp`, `lifecycle:transition`, `concept:name`, `process_model_id`) have 0 missing values; 0 duplicate rows.
- No value corrections needed.

## 7. Remaining Ambiguities

1. `operation_end_time` on `scheduled` rows is not the row's own time — it carries the instance's service end; only meaningful on `start` rows.
2. `complete_service_time` deviates from the scheduled→complete span by up to ~31 s on 2 failed instances (`a_13354`, `a_13611`); timestamps are treated as authoritative.
3. Mixed timestamp precision (some rows lack microseconds) — must parse with `format='ISO8601'`.
4. Several activities are served by two resources (`mm_1/mm_2`, `hbw_1/hbw_2`, `ov_1/ov_2`, `sm_1/sm_2`, `vgr_1/vgr_2`, `wt_1/wt_2`) — dispatching/routing rules must be discovered in a later phase.
5. Failed instances (9) are followed by retries as new instances of the same case; the retry policy (immediate vs. delayed) is not encoded in the log.
