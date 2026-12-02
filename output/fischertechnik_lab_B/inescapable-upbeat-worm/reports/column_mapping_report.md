# Column Mapping Report — Fischertechnik Lab B Event Log

## Dataset Summary

| Metric | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,383 |
| Rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Simulation horizon | ~5,944 s (≈99 min) |
| Success / Failure | 452 / 9 |

The log uses a **lifecycle layout**: each activity instance produces three rows
(`scheduled` → `start` → `complete`).  The `identifier:id` column links the three
rows belonging to one activity instance.

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO-8601) | Lifecycle event time (queue, start, complete) | Yes | Keep; parse to seconds from t₀ |
| `operation_end_time` | Operation end timestamp | Service end time for each instance | Yes | Keep; parse to seconds from t₀ |
| `lifecycle:transition` | Lifecycle state (`scheduled`/`start`/`complete`) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | Outcome (`success`/`failure`/`assigned`/`inProgress`) | Outcome column | Yes | Keep |
| `event_id` | Internal event counter | — | No | **Dropped** |
| `identifier:id` | Activity instance ID (e.g. `a_13068`) | Instance link (groups 3 lifecycle rows) | Yes | Keep |
| `process_model_id` | Product variant / workflow (e.g. `WF_101`) | Variant column | Yes | Keep |
| `case` | Case / workpiece ID (e.g. `WF_101_13`) | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `requested_service_url` | REST service URL with query params | — | No | **Dropped** |
| `org:resource` | Resource executing the activity (e.g. `vgr_1`) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned duration (e.g. `0 days 00:00:47`) | Planned service time | Yes | Keep; parse to seconds |
| `parameters` | Activity parameters (positions, quantities) | — | No | **Dropped** |
| `case:concept:name` | Duplicate of `case` | — | No | **Dropped** |
| `SubProcessID` | UUID sub-process identifier | — | No | **Dropped** |
| `current_task` | Human-readable task description | — | No | **Dropped** |
| `response_status_code` | HTTP status (200/401/418) | — | No | **Dropped** |
| `complete_service_time` | Full response time (scheduled→complete) | Derived response time | Yes | Keep |
| `human_workstation_green_button_pressed` | HW green button flag | — | No | **Dropped** |
| `unsatisfied_condition_description` | Error descriptions for failures | — | No | **Dropped** |

---

## Log Schema

The log follows a **lifecycle layout** with three transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Start column (event time) | `time:timestamp` | — |
| End column | `operation_end_time` | — |
| Enabled value | — | `scheduled` |
| Start value | — | `start` |
| Complete value | — | `complete` |
| State column | `lifecycle:state` | — |
| Success values | — | `["success"]` |
| Failure values | — | `["failure"]` |

### Derived Columns

| Derived Column | Computation | Notes |
|---|---|---|
| `actual_duration` | `operation_end_time` − `time:timestamp` (from the **start** row) | Service time only, excludes queueing |
| `waiting_time` | `time:timestamp` (start row) − `time:timestamp` (scheduled row) | Queue time before service begins |
| `complete_service_time` | Provided in log; equals `time:timestamp` (complete) − `time:timestamp` (scheduled) | Full response time including queueing |

---

## Cleaning Summary

| Operation | Details |
|---|---|
| Columns dropped | 9 columns: `event_id`, `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`, `case:concept:name` |
| Rows dropped | 0 (no missing values in key columns) |
| Duplicates removed | 0 (no duplicate rows) |
| Timestamps | `time:timestamp` and `operation_end_time` parsed to seconds from t₀ |
| Planned duration | `planned_operation_time` parsed from `"0 days HH:MM:SS"` to seconds |
| Failure entries | 9 failure rows retained (reflect real factory behavior) |

---

## Remaining Ambiguities

- **`complete_service_time`** is only present on `complete` rows (922 missing on `scheduled`/`start`). It is redundant with the computed difference between scheduled and complete timestamps.
- **`planned_operation_time`** has 22 distinct values across 20 activities; some activities share planned durations. This is expected for similar operations.
- **Failure cases** (9 of 461) have `lifecycle:state = "failure"` on the complete row. Their `operation_end_time` is still valid and should be used for duration computation.
