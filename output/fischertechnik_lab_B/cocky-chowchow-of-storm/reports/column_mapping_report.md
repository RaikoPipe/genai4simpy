# Column Mapping Report — Fischertechnik Manufacturing Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Rows (raw) | 1,383 |
| Columns (raw) | 20 |
| Activity instances | 461 (3 lifecycle rows each: scheduled / start / complete) |
| Cases (workpieces) | 38 |
| Product variants | 9 (`process_model_id`) |
| Activities | 20 (`concept:name`) |
| Resources | 15 (`org:resource`) |
| Time span | 2021-06-30 15:24:34 → 2021-06-30 17:03:58 (~99 min) |
| Success outcomes | 452 |
| Failure outcomes | 9 |
| Duplicate rows | 0 |

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Lifecycle event timestamp (ISO8601) | Timestamp for each lifecycle transition | Yes | Keep — maps to `start_col` in lifecycle schema |
| `operation_end_time` | End of service for the activity instance | Service end time (on `start` row: actual processing end) | Yes | Keep — maps to `end_col` |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Lifecycle column | Yes | Keep — maps to `lifecycle_col` |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | State column | Yes | Keep — maps to `state_col` |
| `event_id` | Integer ID shared across 3 lifecycle rows per instance | Redundant instance identifier | No | **Drop** (use `identifier:id` instead) |
| `identifier:id` | String ID shared across 3 lifecycle rows per instance | Instance column (links lifecycle rows) | Yes | Keep — maps to `instance_col` |
| `process_model_id` | Product variant code (WF_101, WF_102, …) | Variant column | Yes | Keep — maps to `variant_col` |
| `case` | Workpiece ID (e.g. WF_101_13) | Case column | Yes | Keep — maps to `case_col` |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity column | Yes | Keep — maps to `activity_col` |
| `requested_service_url` | Full HTTP URL of the service request | Contains resource, positions, business_key | No | **Drop** (redundant with other columns) |
| `org:resource` | Resource executing the activity (vgr_1, hbw_2, …) | Resource column | Yes | Keep — maps to `resource_col` |
| `planned_operation_time` | Planned duration (e.g. "0 days 00:00:47") | Planned processing time | Yes | Keep — parse to seconds |
| `parameters` | JSON-like string with position/NFC parameters | Activity parameters | No | **Drop** (not needed for simulation) |
| `case:concept:name` | Duplicate of `case` | Redundant | No | **Drop** (identical to `case`) |
| `SubProcessID` | UUID on `start` rows only (459/461 non-null) | Internal subprocess reference | No | **Drop** (sparse, not simulation-relevant) |
| `current_task` | Human-readable task description on `start` rows | Descriptive label | No | **Drop** (sparse, not simulation-relevant) |
| `response_status_code` | HTTP status on `complete` rows (200/401/418) | Completion status code | No | **Drop** (redundant with `lifecycle:state`) |
| `complete_service_time` | Total response time (scheduled→complete) on `complete` rows | Queue + processing time | No | **Drop** (derivable from timestamps) |
| `human_workstation_green_button_pressed` | Binary flag on hw_1 activities | Human interaction signal | No | **Drop** (edge-case detail) |
| `unsatisfied_condition_description` | Error description on 9 failure instances | Failure reason | No | **Drop** (diagnostic only) |

## 3. Log Schema

The event log uses a **lifecycle layout** with 3 rows per activity instance:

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

### Lifecycle Row Semantics

| Lifecycle Row | `time:timestamp` | `operation_end_time` | Notes |
|---|---|---|---|
| `scheduled` | Queue entry time | Predicted completion (scheduled + planned) | Waiting time = start − scheduled |
| `start` | Service start time | Service end time | **Actual duration** = operation_end_time − time:timestamp |
| `complete` | Completion event time | Same as time:timestamp | `complete_service_time` = scheduled→complete total |

### Duration Computation

- **Actual processing duration**: Computed from `start` rows only:
  `actual_duration = operation_end_time − time:timestamp` (on lifecycle:transition == 'start')
- **Complete service time** (queue + processing): Available on `complete` rows as `complete_service_time` string, or computed as `time:timestamp(complete) − time:timestamp(scheduled)`
- **Waiting time**: `time:timestamp(start) − time:timestamp(scheduled)`

### Failure Handling

9 activity instances ended with `lifecycle:state == "failure"` (all on `complete` rows). These reflect real factory behavior and are **retained** in the dataset.

## 4. Excluded Columns

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id` |
| `requested_service_url` | Redundant; resource/positions already in dedicated columns |
| `parameters` | Not needed for simulation |
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | Sparse (66.8% missing), internal UUID |
| `current_task` | Sparse (67.7% missing), descriptive only |
| `response_status_code` | Redundant with `lifecycle:state` |
| `complete_service_time` | Derivable from timestamps |
| `human_workstation_green_button_pressed` | Edge-case detail (87% missing) |
| `unsatisfied_condition_description` | Diagnostic only (96.6% missing) |

## 5. Cleaning Summary

**Proposed cleaning operations:**
1. **Drop columns**: `event_id`, `requested_service_url`, `parameters`, `case:concept:name`, `SubProcessID`, `current_task`, `response_status_code`, `complete_service_time`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`
2. **Drop missing**: None — all schema-relevant columns have 0 missing values
3. **Drop duplicates**: None — 0 duplicate rows detected

**After cleaning:**
- Columns: 10 → 10 (keep: `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `identifier:id`, `process_model_id`, `case`, `concept:name`, `org:resource`, `planned_operation_time`)
- Rows: 1,383 (unchanged)

## 6. Remaining Ambiguities

- **`operation_end_time` on `scheduled` rows**: Contains a predicted completion time (scheduled timestamp + planned duration). This is not the actual end time; the actual end time is only meaningful on `start` rows. Downstream consumers must filter by `lifecycle:transition == 'start'` when computing actual duration.
- **`operation_end_time` on `complete` rows**: Equals `time:timestamp` (zero difference). Not useful for duration computation.
- **`planned_operation_time` format**: Stored as `"0 days HH:MM:SS"` (pandas Timedelta string). Must be parsed to seconds for simulation use.
- **Failure semantics**: 9 failures are on `complete` rows with `lifecycle:state == "failure"`. The `start` rows for these instances still have valid timestamps and durations. Failures should be treated as completed (but unsuccessful) activity instances.
