# Column Mapping Report

## Dataset Summary

| Metric | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:25 (~5,462 s) |
| Failed instances | 5 (1.3%) |
| Successful instances | 374 (98.7%) |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Workpiece / order identifier (e.g. `WF_101_25`) | Case ID | Yes | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | Yes | Keep |
| `org:resource` | Executing machine (e.g. `hbw_2`, `vgr_1`) | Resource | Yes | Keep |
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle timestamp | Yes | Keep |
| `operation_end_time` | Service-end timestamp | End timestamp | Yes | Keep |
| `lifecycle:transition` | Transition: `scheduled` / `start` / `complete` | Lifecycle column | Yes | Keep |
| `identifier:id` | Activity instance ID (e.g. `a_29976`) | Instance link | Yes | Keep |
| `lifecycle:state` | Outcome on `complete`: `success` / `failure` | State column | Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`) | Variant | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Reference duration | Yes | Keep |
| `event_id` | Internal event counter | — | No | Dropped |
| `SubProcessID` | UUID sub-process identifier | — | No | Dropped |
| `current_task` | Human-readable task description | — | No | Dropped |
| `parameters` | JSON activity parameters (positions, NFC, etc.) | — | No | Dropped |
| `requested_service_url` | REST API URL with query params | — | No | Dropped |
| `human_workstation_green_button_pressed` | Sparse binary flag (51 non-null) | — | No | Dropped |
| `unsatisfied_condition_description` | Failure precondition details | — | No | Dropped |
| `response_status_code` | HTTP status: 200, 418, 401 | — | No | Dropped |
| `complete_service_time` | Scheduled→complete duration (includes queue) | — | No | Dropped |
| `case:concept:name` | Duplicate of `case` | — | No | Dropped |

## Log Schema

The log uses a **lifecycle layout** where each activity instance spans up to three rows:

| Schema Field | Column | Value |
|---|---|---|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Timestamp column | `time:timestamp` | — |
| End timestamp column | `operation_end_time` | — |
| Enabled (queue) value | — | `scheduled` |
| Start value | — | `start` |
| Complete value | — | `complete` |
| State column | `lifecycle:state` | — |
| Success values | — | `["success"]` |
| Failure values | — | `["failure"]` |

### Lifecycle Details

- **`scheduled`** row: activity request queued at resource. `time:timestamp` = enabled time. `lifecycle:state` = `assigned`.
- **`start`** row: service begins. `time:timestamp` = service start. `lifecycle:state` = `inProgress`.
- **`complete`** row: service ends. `operation_end_time` = service end. `lifecycle:state` = `success` or `failure`.

**Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row.
**Service time** = `operation_end_time` − `time:timestamp` on `start` row.

## Cleaning Summary

- **Columns dropped (10):** `event_id`, `SubProcessID`, `current_task`, `parameters`, `requested_service_url`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`, `response_status_code`, `complete_service_time`, `case:concept:name`.
- **Rows dropped:** 0 (no missing values in key columns).
- **Duplicates:** 0 duplicate rows detected.

## Remaining Ambiguities

- `planned_operation_time` is stored as a string (e.g. `"0 days 00:00:46"`); downstream tools should parse it as a timedelta.
- Failed instances (5 of 379) have `lifecycle:state` = `failure` on the `complete` row; retries appear as separate activity instances of the same case.
- `org:resource` suffix `_1` / `_2` denotes the shop floor (e.g., `vgr_1` vs `vgr_2`).
