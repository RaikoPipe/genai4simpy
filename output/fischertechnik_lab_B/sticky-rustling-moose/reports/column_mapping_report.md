# Column Mapping Report — Fischertechnik Lab B Event Log

## 1. Dataset Summary

- **Source:** `eventlog.parquet` (cleaned: `eventlog_cleaned.parquet`)
- **Shape:** 1,383 rows × 20 columns (17 after cleaning)
- **Layout:** lifecycle layout — 3 rows per activity instance (`scheduled` → `start` → `complete`), 461 instances, 38 cases, 20 activities, 15 resources
- **Time span:** 2021-06-30 15:24:34 → 15:24:34 + 5,943.7 s (≈ 1 h 39 min)
- **Outcomes:** 452 success, 9 failure (kept — real factory behavior)
- **Missing values:** 6,358 cells (22.99%) — all in optional/context columns, none in key columns
- **Duplicate rows:** 0

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO 8601, UTC) | Event time; service start on `start` rows, queue entry on `scheduled` rows | Yes | Keep (parse to seconds) |
| `operation_end_time` | Timestamp of service completion (ISO 8601, UTC) | Service end time; preferred over `time:timestamp` of the `complete` row | Yes | Keep (parse to seconds) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | Lifecycle column (request / start / completion) | Yes | Keep |
| `lifecycle:state` | State: `assigned` / `inProgress` / `success` / `failure` | Outcome column (success/failure) | Yes | Keep (incl. 9 failures) |
| `event_id` | Integer event id (461 unique, one per instance) | Redundant with `identifier:id` | No | **Drop** |
| `identifier:id` | Activity-instance id (461 unique, links the 3 lifecycle rows) | Instance column | Yes | Keep |
| `process_model_id` | Process model / product variant (9 values: WF_101…WF_1107) | Variant column | Yes | Keep |
| `case` | Case / work-piece id (38 values, e.g. `WF_104_8`) | Case column | Yes | Keep |
| `concept:name` | Activity name (20 values, e.g. `/mm/mill`, `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `requested_service_url` | Full HTTP service URL incl. resource & position params | Redundant (resource/params already in other columns) | No | **Drop** |
| `org:resource` | Executing resource (15 values: vgr_1/2, hbw_1/2, mm_1/2, ov_1/2, wt_1/2, sm_1, hw_1, dm_1/2) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned processing time (timedelta string, e.g. `0 days 00:00:47`) | Planned duration (parse to seconds; 5–222 s) | Yes | Keep (parse to seconds) |
| `parameters` | Activity parameters (slot, start/end positions, NFC flag) | Activity parameters (positions, slot) | Yes | Keep |
| `case:concept:name` | Duplicate of `case` (identical in all rows) | Redundant | No | **Drop** |
| `SubProcessID` | UUID of the sub-process (only on `start` rows, 459/461) | Context only | No | Keep (not used by schema) |
| `current_task` | Natural-language task description (only on `start` rows) | Context only | No | Keep (not used by schema) |
| `response_status_code` | HTTP status on `complete` rows (200 / 401 / 418) | Corroborates outcome | No | Keep (not used by schema) |
| `complete_service_time` | Full response time scheduled→complete incl. queueing (only on `complete` rows) | **Not** processing time — do not use as duration | No | Keep (not used by schema) |
| `human_workstation_green_button_pressed` | Green-button flag for `/hw/human_review` (29 instances) | Human-activity trigger | Yes | Keep |
| `unsatisfied_condition_description` | Precondition failures (NFC, light barriers, HBW state) on 9 failed instances | Failure cause | Yes | Keep |

## 3. Log Schema (confirmed via `set_log_schema`)

- **Layout:** lifecycle — one row per lifecycle transition
- **case_col:** `case`
- **activity_col:** `concept:name`
- **resource_col:** `org:resource`
- **variant_col:** `process_model_id`
- **lifecycle_col:** `lifecycle:transition`
- **instance_col:** `identifier:id`
- **enabled_value:** `scheduled` (queue entry / request)
- **start_value:** `start` (service start)
- **complete_value:** `complete` (service completion)
- **start_col:** `time:timestamp`
- **end_col:** `operation_end_time`
- **state_col:** `lifecycle:state`, success = `success`, failure = `failure`

**Verified:** 461 instances, 38 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable); `end_missing = 0`; no warnings.

**Duration semantics:**
- Actual processing duration = `operation_end_time` − `time:timestamp` **on `start` rows only** (mean 30.4 s, median 31.9 s, max 218.7 s).
- `complete_service_time` = scheduled→complete (includes queueing; mean queueing 41.0 s, max 1,034.3 s) — **not** used as processing time.
- `planned_operation_time` parsed to seconds (5–222 s).

## 4. Excluded Columns

- `event_id` — redundant with `identifier:id`
- `case:concept:name` — exact duplicate of `case`
- `requested_service_url` — redundant (resource & parameters already in dedicated columns)

## 5. Cleaning Summary

- Dropped 3 columns: `event_id`, `case:concept:name`, `requested_service_url`
- No rows dropped (no missing values in key columns; no duplicate rows)
- 9 failure instances retained (real factory behavior)
- Result: 1,383 rows × 17 columns → `eventlog_cleaned.parquet`

## 6. Remaining Ambiguities

- `operation_end_time` differs slightly from `time:timestamp` on `complete` rows (up to 30.8 s); per context, `operation_end_time` is authoritative for service end.
- `SubProcessID` has 2 missing values on `start` rows (459/461) — context column only, no impact.
- `parameters` has 1 missing value (on a `complete` row) — context column only, no impact.
