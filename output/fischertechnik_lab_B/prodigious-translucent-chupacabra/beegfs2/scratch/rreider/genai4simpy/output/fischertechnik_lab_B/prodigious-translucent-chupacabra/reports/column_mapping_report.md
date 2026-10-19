# Column Mapping Report — Fischertechnik Lab B

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 15:24:34 + 5,944 s (~99 min) |
| Success rate | 452 / 461 (98.0 %) |
| Failures | 9 (response_status_code 418 or 401) |

## Log Schema

The event log uses a **lifecycle layout**: each activity instance is represented by up to three rows linked by `identifier:id`.

| Schema parameter | Column | Value |
|---|---|---|
| Case (workpiece) | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant (product) | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance link | `identifier:id` | — |
| Enabled (queue entry) | `lifecycle:transition` = `scheduled` | — |
| Service start | `lifecycle:transition` = `start` | — |
| Service end | `lifecycle:transition` = `complete` | — |
| Timestamp (all rows) | `time:timestamp` | ISO-8601 strings |
| Service end timestamp | `operation_end_time` | ISO-8601 strings |
| Outcome | `lifecycle:state` | `success` / `failure` |

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row.
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row.
- **Planned duration** = `planned_operation_time` (nominal, not observed).

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO-8601) | Timestamp for each lifecycle transition | Yes | Keep |
| `operation_end_time` | Actual end of service | Service-end timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Lifecycle column | Yes | Keep |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | Outcome column | Yes | Keep |
| `identifier:id` | Unique activity instance ID (e.g. `a_15065`) | Instance link | Yes | Keep |
| `case` | Workpiece/order ID (e.g. `WF_101_13`) | Case ID | Yes | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | Yes | Keep |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g. `WF_101`) | Variant | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:47`) | Reference duration | Yes | Keep |
| `event_id` | Internal event ID (3 per instance) | — | No | Dropped |
| `case:concept:name` | Duplicate of `case` | — | No | Dropped |
| `SubProcessID` | UUID sub-process identifier | — | No | Dropped |
| `current_task` | Human-readable task description | — | No | Dropped |
| `parameters` | JSON-like activity parameters | — | No | Dropped |
| `requested_service_url` | REST API URL with query params | — | No | Dropped |
| `human_workstation_green_button_pressed` | Sparse binary flag (87 non-null) | — | No | Dropped |
| `unsatisfied_condition_description` | Failure precondition details | — | No | Dropped |
| `complete_service_time` | Scheduled→complete elapsed time | Redundant (derivable) | No | Dropped |
| `response_status_code` | HTTP status: 200, 418, 401 | Redundant with `lifecycle:state` | No | Dropped |

## Cleaning Summary

- **Columns dropped (10):** `event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `parameters`, `requested_service_url`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`, `complete_service_time`, `response_status_code`.
- **Rows removed:** 0 (no duplicates; no missing values in key columns).
- **Cleaned output:** `eventlog_cleaned.parquet` (1,383 rows × 10 columns).

## Remaining Ambiguities

- None identified. The lifecycle layout is clean: 461 instances each with exactly 3 transitions (scheduled, start, complete). All key columns are fully populated.
