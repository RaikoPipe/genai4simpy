# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows | 576 |
| Columns | 20 |
| Activity instances | 192 (3 lifecycle rows per instance) |
| Cases (workpieces/orders) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants (process models) | 9 |
| Time span | 2021-07-06 15:08:27 → 2021-07-06 16:01:31 UTC (~53 min) |
| Success rate | 184 / 192 = 95.8% |
| Failure count | 8 (418: precondition not met × 7, 401: not authorised × 1) |

## Log Layout

The event log uses a **lifecycle layout**: each activity execution (instance) is represented by up to three rows linked by `identifier:id`:

| Lifecycle value | `lifecycle:state` | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Request queued at the resource (enabled time) |
| `start` | `inProgress` | Service begins (start time) |
| `complete` | `success` / `failure` | Service ends (completion time) |

Waiting time = `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row.
Service time = `operation_end_time` − `time:timestamp` of `start` row.

## Column Mapping Table

| Column | Semantic Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp for each lifecycle transition | Yes | Keep (start_col) |
| `operation_end_time` | Absolute end of service (ISO 8601, UTC) | Service end timestamp | Yes | Keep (end_col) |
| `lifecycle:transition` | Lifecycle phase: scheduled/start/complete | Lifecycle column | Yes | Keep |
| `lifecycle:state` | State: assigned/inProgress/success/failure | Outcome column | Yes | Keep |
| `identifier:id` | Unique activity instance ID (e.g. `a_31551`) | Instance linking column | Yes | Keep |
| `event_id` | Numeric event identifier (repeated per instance) | Redundant with identifier:id | No | Drop |
| `case` | Workpiece/order ID (e.g. `WF_104_20`) | Case column | Yes | Keep |
| `case:concept:name` | Duplicate of `case` | Redundant | No | Drop |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`) | Variant column | Yes | Keep |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Reference duration (not observed) | Optional | Keep |
| `complete_service_time` | Total time scheduled→complete (includes queueing) | Derived metric | No | Drop |
| `response_status_code` | HTTP status on complete row (200/418/401) | Failure detail | Optional | Keep |
| `requested_service_url` | REST API URL with resource & parameters | Raw system data | No | Drop |
| `parameters` | JSON-like activity parameters (positions, slots) | Raw system data | No | Drop |
| `SubProcessID` | UUID sub-process identifier | Raw system data | No | Drop |
| `current_task` | Human-readable task description | Raw system data | No | Drop |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (sparse, 42 non-null) | Sparse operational detail | No | Drop |
| `unsatisfied_condition_description` | JSON describing failed preconditions (24 non-null) | Failure diagnostics | No | Drop |

## Excluded Columns (10)

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id` |
| `case:concept:name` | Duplicate of `case` |
| `complete_service_time` | Derived metric (includes queueing, not pure service time) |
| `requested_service_url` | Raw system URL, not needed for simulation |
| `parameters` | Raw parameter strings, not needed for simulation |
| `SubProcessID` | Internal UUID, not simulation-relevant |
| `current_task` | Human-readable description, not simulation-relevant |
| `human_workstation_green_button_pressed` | Sparse (42/576), not simulation-relevant |
| `unsatisfied_condition_description` | Failure diagnostics, not simulation-relevant |

## Remaining Ambiguities

- None identified. The lifecycle structure is clean: 192 instances × 3 transitions = 576 rows, with no missing timestamps or identifiers.
