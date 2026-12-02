# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows | 1,383 |
| Columns | 20 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Activities | 20 |
| Resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min) |
| Duplicate rows | 0 |
| Missing values | 6,358 (23.0% of cells) |

The log uses a **lifecycle layout**: each activity instance produces up to 3 rows
(`scheduled`, `start`, `complete`) linked by `identifier:id`.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO-8601 timestamp of each lifecycle event | Event timestamp (enabled/start/complete) | Yes | Keep — primary time column |
| `operation_end_time` | Timestamp when the operation physically ended | Service end timestamp | Yes | Keep — used as `end_col` |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle transition indicator | Yes | Keep — `lifecycle_col` |
| `lifecycle:state` | Outcome: `assigned`, `inProgress`, `success`, `failure` | Activity outcome | Yes | Keep — `state_col` |
| `event_id` | Sequential integer ID per activity instance | Instance-level integer ID | No | Drop — redundant with `identifier:id` |
| `identifier:id` | Unique string ID linking lifecycle rows of one activity instance | Activity instance identifier | Yes | Keep — `instance_col` |
| `process_model_id` | Workflow model / product variant (e.g., `WF_101`) | Product variant | Yes | Keep — `variant_col` |
| `case` | Workpiece/order ID (e.g., `WF_104_8`) | Case identifier | Yes | Keep — `case_col` |
| `concept:name` | Activity name with resource prefix (e.g., `/vgr/pick_up_and_transport`) | Activity name | Yes | Keep — `activity_col` |
| `requested_service_url` | Full HTTP URL of the service request | Service endpoint detail | No | Drop — not needed for simulation |
| `org:resource` | Executing machine name (e.g., `vgr_1`, `hbw_2`) | Resource identifier | Yes | Keep — `resource_col` |
| `planned_operation_time` | Nominal planned duration (e.g., `0 days 00:00:47`) | Planned service time reference | No | Drop — informational only |
| `parameters` | JSON-like string of operation parameters | Operation parameters | No | Drop — not needed for simulation |
| `case:concept:name` | Duplicate of `case` column | Case name (duplicate) | No | Drop — redundant |
| `SubProcessID` | UUID of subprocess (sparse, 924 missing) | Subprocess identifier | No | Drop — sparse, not needed |
| `current_task` | Human-readable task description (sparse, 937 missing) | Task description | No | Drop — sparse, not needed |
| `response_status_code` | HTTP status: 200 (OK), 418 (precondition), 401 (unauthorized) | Failure detail code | No | Drop — informational |
| `complete_service_time` | Duration from scheduled to complete (includes queueing) | Total lead time | No | Drop — derivable from timestamps |
| `human_workstation_green_button_pressed` | Binary flag for green button press (sparse, 1296 missing) | Human interaction flag | No | Drop — sparse, not needed |
| `unsatisfied_condition_description` | JSON description of failed preconditions (sparse, 1356 missing) | Failure root cause | No | Drop — sparse, not needed |

## Log Schema

The log follows a **lifecycle layout** with three transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| `case_col` | `case` | — |
| `activity_col` | `concept:name` | — |
| `resource_col` | `org:resource` | — |
| `variant_col` | `process_model_id` | — |
| `lifecycle_col` | `lifecycle:transition` | — |
| `instance_col` | `identifier:id` | — |
| `start_col` | `time:timestamp` | — |
| `end_col` | `operation_end_time` | — |
| `enabled_value` | — | `scheduled` |
| `start_value` | — | `start` |
| `complete_value` | — | `complete` |
| `state_col` | `lifecycle:state` | — |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Lifecycle Details

- **scheduled** row: activity request queued at resource; `lifecycle:state` = `assigned`; `time:timestamp` marks queue entry
- **start** row: service begins; `lifecycle:state` = `inProgress`; `time:timestamp` marks service start
- **complete** row: service ends; `lifecycle:state` = `success` or `failure`; `operation_end_time` marks physical end

### Timing

- **Waiting time** = `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` of `start` row
- **Complete service time** = `operation_end_time` − `time:timestamp` of `scheduled` row (includes queueing)

### Outcomes

- 452 out of 461 instances completed successfully (98.0%)
- 9 instances failed (2.0%)
- Failed instances may be retried as a new activity execution of the same case

## Excluded Columns

The following 11 columns are excluded from the simulation model:

1. `event_id` — redundant integer ID
2. `requested_service_url` — service endpoint detail
3. `planned_operation_time` — nominal duration (informational)
4. `parameters` — operation parameters
5. `case:concept:name` — duplicate of `case`
6. `SubProcessID` — sparse subprocess UUID
7. `current_task` — sparse human-readable description
8. `response_status_code` — failure detail code
9. `complete_service_time` — derivable from timestamps
10. `human_workstation_green_button_pressed` — sparse binary flag
11. `unsatisfied_condition_description` — sparse failure root cause

## Cleaning Summary

No cleaning operations are required beyond dropping the 11 non-simulation-relevant columns listed above. The dataset has:
- No duplicate rows
- No missing values in key columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`)
- All 461 activity instances have complete lifecycle transitions

## Assumptions and Ambiguities

1. **`operation_end_time` as service end**: Per the provided context, `operation_end_time` is the physical end of the operation. It is used as `end_col` for service time calculation.
2. **`case` as case identifier**: The `case` column (e.g., `WF_104_8`) identifies individual workpieces/orders. The prefix matches `process_model_id` and the suffix is an instance number.
3. **`concept:name` as activity**: The activity name includes a resource-type prefix (e.g., `/vgr/`, `/mm/`). The full string is used as the activity identifier.
4. **Failures and retries**: Failed operations (`lifecycle:state` = `failure`) may be retried as separate activity instances with a new `identifier:id` but the same `case`.
5. **`planned_operation_time` is nominal**: This column represents the planned/target duration, not the observed service time. It is excluded from simulation.
