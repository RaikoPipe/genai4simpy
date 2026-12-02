# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Shape | 1383 rows × 20 columns |
| Activity instances | 461 (each with 3 lifecycle transitions) |
| Cases (workpieces) | 38 |
| Activities | 20 distinct |
| Resources | 15 distinct |
| Product variants | 9 (`process_model_id`) |
| Time span | 2021-06-30 15:24:34 → 17:23:18 (~99 min) |
| Duplicate rows | 0 |
| Missing values | 6358 cells (22.99% of total) |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO8601) | Timestamp for each lifecycle transition | Yes | Keep (start_col) |
| `operation_end_time` | Operation completion timestamp | End-of-service timestamp (on start rows, `operation_end_time − time:timestamp` = actual processing duration) | Yes | Keep |
| `lifecycle:transition` | Lifecycle phase: scheduled/start/complete | Lifecycle column for activity instance decomposition | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | State at transition: assigned/inProgress/success/failure | Outcome column (success/failure) | Yes | Keep (state_col) |
| `event_id` | Activity instance ID (shared across 3 lifecycle rows) | Instance column linking lifecycle rows | Yes | Keep (instance_col) |
| `identifier:id` | Unique activity identifier (e.g., `a_13068`) | Redundant with `event_id` | No | Drop |
| `case` | Workpiece ID (e.g., `WF_101_13`) | Case / entity identifier | Yes | Keep (case_col) |
| `case:concept:name` | Duplicate of `case` | Redundant | No | Drop |
| `concept:name` | Activity name (e.g., `/hbw/unload`, `/mm/mill`) | Activity identifier | Yes | Keep (activity_col) |
| `org:resource` | Resource executing the activity (e.g., `hbw_2`, `mm_1`) | Resource identifier | Yes | Keep (resource_col) |
| `process_model_id` | Product variant / workflow type (e.g., `WF_101`) | Variant / product type | Yes | Keep (variant_col) |
| `planned_operation_time` | Planned duration (e.g., `0 days 00:00:47`) | Planned processing time | Yes | Keep (parse to seconds) |
| `complete_service_time` | Full response time: scheduled→complete (e.g., `0:00:57.015523`) | Response time including queueing | Yes | Keep (on complete rows only) |
| `requested_service_url` | REST API URL with activity parameters | Contains routing info (redundant with activity+resource) | No | Drop |
| `parameters` | JSON-like activity parameters (positions, slots, etc.) | Detailed routing config | No | Drop |
| `SubProcessID` | UUID for subprocess (66.8% missing) | Internal orchestration ID | No | Drop |
| `current_task` | Human-readable task description (67.8% missing) | Descriptive label | No | Drop |
| `response_status_code` | HTTP status (200/401/418; 66.7% missing) | API response code | No | Drop |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (93.7% missing) | Human interaction flag | No | Drop |
| `unsatisfied_condition_description` | Error descriptions for failures (98.0% missing) | Failure diagnostics | No | Drop |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Parameter | Value |
|---|---|
| **Layout** | Lifecycle (one row per transition) |
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `enabled_value` | `scheduled` (queue entry / request) |
| `start_value` | `start` (service begins) |
| `complete_value` | `complete` (service ends) |
| `start_col` | `time:timestamp` |
| `end_col` | *(derived from complete row's `time:timestamp`)* |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Lifecycle Structure

Each `event_id` has exactly 3 rows:
1. **scheduled** → state `assigned` → `time:timestamp` = queue entry time
2. **start** → state `inProgress` → `time:timestamp` = service start; `operation_end_time` = service end
3. **complete** → state `success` or `failure` → `time:timestamp` = completion time; `complete_service_time` = scheduled→complete duration

### Duration Computation

- **Actual processing duration**: `operation_end_time − time:timestamp` on **start** rows only (service time excluding queueing)
- **Complete service time**: `complete_service_time` on **complete** rows (full response time including queueing delay)
- **Waiting time**: `time:timestamp` (start row) − `time:timestamp` (scheduled row)

### Outcome Distribution

| Outcome | Count | Percentage |
|---|---|---|
| success | 452 | 98.05% |
| failure | 9 | 1.95% |

The 9 failure entries are retained as they reflect real factory behavior.

## Excluded Columns

The following 10 columns are excluded from the simulation model:

| Column | Reason |
|---|---|
| `identifier:id` | Redundant with `event_id` |
| `case:concept:name` | Duplicate of `case` |
| `requested_service_url` | Redundant with activity + resource + variant |
| `parameters` | Detailed routing config not needed for simulation |
| `SubProcessID` | Internal orchestration UUID, mostly missing |
| `current_task` | Human-readable description, mostly missing |
| `response_status_code` | API-level status, mostly missing |
| `human_workstation_green_button_pressed` | Specific to human workstation, mostly missing |
| `unsatisfied_condition_description` | Failure diagnostics, mostly missing |

## Cleaning Summary

- **Columns to drop**: `identifier:id`, `case:concept:name`, `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`
- **Drop missing in**: None (all key columns have 0 missing values)
- **Drop duplicates**: No (0 duplicate rows)
- **Rows to retain**: All 1383 rows (461 instances × 3 transitions)

## Remaining Ambiguities

None. All column roles and the log schema are fully determined.
