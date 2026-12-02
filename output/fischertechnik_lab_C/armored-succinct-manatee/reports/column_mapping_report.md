# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 12 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 to 2021-07-01 20:39:25 (~5,462 s) |
| Failed instances | 5 (1.3%) |
| Successful instances | 374 (98.7%) |

## Column Mapping Table

| Column | Data Type | Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|---|
| `time:timestamp` | datetime (ISO 8601) | Event timestamp for each lifecycle transition | Timestamp of lifecycle event (scheduled/start/complete) | Yes |
| `operation_end_time` | datetime (ISO 8601) | End of service for the activity instance | Service end timestamp | Yes |
| `lifecycle:transition` | categorical | Lifecycle phase: `scheduled`, `start`, `complete` | Encodes activity instance structure (3 rows per instance) | Yes |
| `lifecycle:state` | categorical | Outcome on complete rows: `success` or `failure`; `assigned` on scheduled; `inProgress` on start | Activity outcome (success/failure) | Yes |
| `identifier:id` | string (e.g., `a_27303`) | Unique activity instance identifier linking the 3 lifecycle rows | Instance key linking scheduled→start→complete | Yes |
| `case` | string (e.g., `WF_104_18`) | Workpiece/order identifier | Case ID | Yes |
| `concept:name` | string (e.g., `/vgr/pick_up_and_transport`) | Activity name with resource prefix | Activity type | Yes |
| `org:resource` | string (e.g., `vgr_1`, `hbw_2`) | Executing machine; suffix `_1`/`_2` denotes shop floor | Resource | Yes |
| `process_model_id` | string (e.g., `WF_103`) | Product variant / workflow model | Variant | Yes |
| `planned_operation_time` | string (timedelta) | Nominal planned duration (e.g., `0 days 00:00:46`) | Reference duration (not observed) | Yes |
| `complete_service_time` | string (timedelta) | Total time from scheduled to complete (includes queueing) | Queue + service time | Yes |
| `response_status_code` | float (200, 401, 418) | HTTP status on complete rows; 200=OK, 418=precondition not met, 401=not authorised | Failure detail code | Yes |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans up to 3 rows:

| Schema Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `start_col` | `time:timestamp` (on the `start` row) |
| `end_col` | `operation_end_time` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Lifecycle Structure

Each activity instance (identified by `identifier:id`) has:

1. **scheduled** row — `lifecycle:state` = `assigned`; `time:timestamp` = queue entry time
2. **start** row — `lifecycle:state` = `inProgress`; `time:timestamp` = service start time
3. **complete** row — `lifecycle:state` = `success` or `failure`; `time:timestamp` = completion time

### Derived Metrics

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row
- **Complete service time** = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row (includes queueing)
- **Planned operation time** = nominal duration (reference, not observed)

### Failure Handling

- 5 out of 379 instances (1.3%) ended with `lifecycle:state` = `failure`
- Failure details in `response_status_code`: 418 (precondition not met, 3 cases), 401 (not authorised, 2 cases)
- Retries appear as new activity instances of the same case

## Excluded Columns

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id`; integer event counter |
| `case:concept:name` | Duplicate of `case` column |
| `SubProcessID` | Sparse (760 missing); UUID subprocess identifier not needed for simulation |
| `current_task` | Sparse (765 missing); human-readable task description |
| `parameters` | Sparse (1 missing); JSON-like activity parameters (positions, sizes) |
| `requested_service_url` | Full HTTP URL with query parameters; redundant with activity/resource/parameters |
| `human_workstation_green_button_pressed` | Very sparse (1086 missing); binary flag for manual intervention |
| `unsatisfied_condition_description` | Very sparse (1122 missing); error details for failed preconditions |

## Cleaning Summary

- **Rows removed**: 0
- **Columns removed**: 8 (non-simulation-relevant)
- **Duplicates**: 0 detected
- **Missing values in key columns**: 0

## Remaining Ambiguities

- `planned_operation_time` is stored as a string (e.g., `"0 days 00:00:46"`); parsing to timedelta is needed for numerical use.
- `complete_service_time` format varies between `"0:00:23.234338"` and `"0 days 00:08:11.117060"`; consistent parsing required.
- `response_status_code` is stored as float (200.0, 401.0, 418.0) rather than integer.
