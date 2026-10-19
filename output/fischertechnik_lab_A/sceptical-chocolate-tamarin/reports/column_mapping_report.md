# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows | 576 (3 lifecycle rows per activity instance) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | ~53 minutes (t₀ = 2021-07-06 15:08:27 UTC) |
| Outcome | 184 success, 8 failure |

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO-8601 timestamp of each lifecycle event | Event clock (enabled/start/complete times) | Yes | Keep |
| `operation_end_time` | ISO-8601 timestamp when service finished | Service end timestamp (paired with `time:timestamp` on 'start' row for service time) | Yes | Keep |
| `lifecycle:transition` | One of `scheduled`, `start`, `complete` | Lifecycle state machine | Yes | Keep |
| `lifecycle:state` | `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome indicator | Yes | Keep |
| `event_id` | Unique per activity instance (3 rows share same ID) | Internal event identifier | No | Drop |
| `identifier:id` | Links the 3 lifecycle rows of one activity instance (e.g. `a_33965`) | Instance key | Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g. `WF_101`) | Variant column | Yes | Keep |
| `case` | Workpiece/order identifier (e.g. `WF_101_30`) | Case ID | Yes | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity type | Yes | Keep |
| `requested_service_url` | REST URL with resource, positions, and business key | Raw service request; redundant with other columns | No | Drop |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Reference duration (not observed) | No | Drop |
| `parameters` | JSON-like string with activity-specific parameters | Raw parameters; not needed for simulation | No | Drop |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | Drop |
| `SubProcessID` | UUID sub-process identifier; 385 missing values | Internal workflow engine detail | No | Drop |
| `current_task` | Human-readable task description; 390 missing values | Descriptive only | No | Drop |
| `response_status_code` | HTTP status on complete row: 200 (success), 418 (precondition), 401 (unauthorized); 384 missing | Failure detail (redundant with `lifecycle:state`) | No | Drop |
| `complete_service_time` | Duration from scheduled to complete (includes queueing); 384 missing | Derived metric; not needed as input | No | Drop |
| `human_workstation_green_button_pressed` | Binary flag for HW button press; 534 missing | Sparse operational detail | No | Drop |
| `unsatisfied_condition_description` | JSON describing failed preconditions; 552 missing | Diagnostic detail for failures | No | Drop |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans up to three rows:

| Schema Field | Column | Value |
|---|---|---|
| Case ID | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Enabled (queue entry) | `lifecycle:transition` = `scheduled` | `time:timestamp` on this row = request time |
| Service start | `lifecycle:transition` = `start` | `time:timestamp` on this row = service start |
| Service end | — | `operation_end_time` (on any row of the instance) |
| Completion | `lifecycle:transition` = `complete` | — |
| Outcome | `lifecycle:state` | `success` / `failure` |

**Derived times:**
- **Waiting time** = `time:timestamp`(start row) − `time:timestamp`(scheduled row)
- **Service time** = `operation_end_time` − `time:timestamp`(start row)
- **Complete service time** = `time:timestamp`(complete row) − `time:timestamp`(scheduled row)

## Excluded Columns (12)

`event_id`, `requested_service_url`, `planned_operation_time`, `parameters`, `case:concept:name`, `SubProcessID`, `current_task`, `response_status_code`, `complete_service_time`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`

## Cleaning Summary

- **Columns to drop:** 12 non-simulation-relevant columns (see above).
- **Duplicate rows:** 0 detected.
- **Missing values in key columns:** None in `case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`, `operation_end_time`.
- **Outcome:** 184 successful, 8 failed activity instances. Retries appear as new activity instances of the same case.

## Remaining Ambiguities

- None identified. The lifecycle schema is fully consistent: 192 instances × 3 transitions = 576 rows, with all key columns populated.
