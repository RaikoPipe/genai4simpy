# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source | `/beegfs2/.../work_files/eventlog.parquet` |
| Rows | 1,137 |
| Columns | 20 |
| Activity Instances | 379 |
| Cases (workpieces) | 37 |
| Distinct Activities | 21 |
| Distinct Resources | 15 |
| Product Variants | 9 |
| Time Span | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 (~5,462 s) |
| State Outcomes | 374 success, 5 failure |
| Duplicate Rows | 0 |

The log uses a **lifecycle layout**: each activity instance produces up to three rows
(`scheduled`, `start`, `complete`) linked by `identifier:id`.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Keep |
| `operation_end_time` | Service end timestamp | End of service (paired with `time:timestamp` on `start` row) | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Determines row role within an activity instance | Yes | Keep |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | Outcome on `complete` rows (success/failure) | Yes | Keep |
| `event_id` | Event-level ID (379 unique, repeated across lifecycle rows) | Redundant with `identifier:id` | No | Drop |
| `identifier:id` | Activity instance ID (links lifecycle rows) | Instance column linking scheduled→start→complete | Yes | Keep |
| `process_model_id` | Product variant / workflow model (WF_101…WF_1107) | Variant column | Yes | Keep |
| `case` | Workpiece / order ID (e.g. WF_104_18) | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity column | Yes | Keep |
| `requested_service_url` | Full HTTP service URL with resource and parameters | Redundant (resource, activity, params already in separate columns) | No | Drop |
| `org:resource` | Executing machine (e.g. vgr_1, hbw_2) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. "0 days 00:00:46") | Reference duration (not observed service time) | No | Drop |
| `parameters` | Activity parameters (positions, slots, NFC flags) | Auxiliary detail | No | Drop |
| `case:concept:name` | Duplicate of `case` | Redundant | No | Drop |
| `SubProcessID` | Sub-process UUID (sparse, 760 missing) | Auxiliary tracking | No | Drop |
| `current_task` | Human-readable task description (sparse, 765 missing) | Auxiliary detail | No | Drop |
| `response_status_code` | HTTP status on complete rows: 200, 418, 401 | Failure detail (sparse, 758 missing) | No | Drop |
| `complete_service_time` | Duration scheduled→complete (sparse, 758 missing) | Derived metric (includes queueing) | No | Drop |
| `human_workstation_green_button_pressed` | Binary button press (very sparse, 1086 missing) | Auxiliary detail | No | Drop |
| `unsatisfied_condition_description` | Failure reason text (very sparse, 1122 missing) | Failure detail | No | Drop |

## Log Schema

| Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` (on `start` row) |
| `end_col` | `operation_end_time` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

Service time = `operation_end_time` − `time:timestamp` (on the `start` row).
Waiting time = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row).

## Excluded Columns (12)

`event_id`, `requested_service_url`, `planned_operation_time`, `parameters`,
`case:concept:name`, `SubProcessID`, `current_task`, `response_status_code`,
`complete_service_time`, `human_workstation_green_button_pressed`,
`unsatisfied_condition_description`.

These columns are either redundant with retained columns, contain auxiliary detail
not needed for discrete-event simulation, or are derived metrics.

## Cleaning Summary

- **Columns to drop**: 12 non-simulation-relevant columns (see above).
- **Duplicate rows**: 0 — no deduplication needed.
- **Missing key values**: None — all core columns (`case`, `concept:name`,
  `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`,
  `identifier:id`) have zero missing values.

## Remaining Ambiguities

None. The schema is fully determined by the lifecycle layout and the authoritative
data semantics context.
