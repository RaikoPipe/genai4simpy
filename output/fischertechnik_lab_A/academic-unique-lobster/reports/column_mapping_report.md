# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows | 576 (3 lifecycle rows × 192 activity instances) |
| Columns | 20 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (response_status_code: 418 × 7, 401 × 1) |
| Duplicate rows | 0 |
| Missing values | 2629 cells (22.8%) — concentrated in failure-only columns |

## Column Mapping Table

| Column | Data Type | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|---|
| `time:timestamp` | datetime (ISO 8601) | Timestamp of each lifecycle transition | Event timestamp (scheduled, start, complete) | ✅ Yes | Keep |
| `operation_end_time` | datetime (ISO 8601) | End of service on the 'complete' row; equals `time:timestamp` on 'scheduled'/'start' rows | Service end time (used with start-row `time:timestamp` to compute service time) | ✅ Yes | Keep |
| `lifecycle:transition` | categorical {scheduled, start, complete} | Lifecycle phase of the activity instance | Determines which timestamp to use: scheduled→queue entry, start→service start, complete→service end | ✅ Yes | Keep |
| `lifecycle:state` | categorical {assigned, inProgress, success, failure} | Outcome on 'complete' row (success/failure); intermediate states on other rows | Success/failure indicator for activity instances | ✅ Yes | Keep |
| `identifier:id` | string (e.g. `a_32024`) | Unique ID linking the 3 lifecycle rows of one activity instance | Instance key for grouping lifecycle rows | ✅ Yes | Keep |
| `event_id` | int64 (2444–2646) | Event-level ID shared across the 3 lifecycle rows of one instance | Redundant with `identifier:id` | ❌ No | Drop |
| `case` | string (e.g. `WF_103_29`) | Workpiece / order identifier | Case ID in simulation | ✅ Yes | Keep |
| `case:concept:name` | string | Duplicate of `case` column | Redundant | ❌ No | Drop |
| `concept:name` | string (e.g. `/vgr/pick_up_and_transport`) | Activity / operation name | Activity type in simulation | ✅ Yes | Keep |
| `org:resource` | string (e.g. `vgr_1`, `hbw_2`) | Executing machine; suffix `_1`/`_2` denotes shop floor | Resource in simulation | ✅ Yes | Keep |
| `process_model_id` | string (e.g. `WF_101`–`WF_1107`) | Product variant / workflow model | Variant / route selector in simulation | ✅ Yes | Keep |
| `planned_operation_time` | string (timedelta, e.g. `0 days 00:00:46`) | Nominal planned duration of the operation | Reference duration (not observed service time) | ✅ Yes | Keep |
| `complete_service_time` | string (timedelta, e.g. `0:00:52.062541`) | Wall-clock time from scheduled→complete (includes queueing) | Derived metric; only on 'complete' rows | ❌ No | Drop (derivable) |
| `requested_service_url` | string (HTTP URL with query params) | REST API call that triggered the activity; encodes resource, positions, business_key | Redundant with other columns | ❌ No | Drop |
| `parameters` | string (JSON-like) | Activity parameters (positions, quantities, etc.) | Not needed for discrete-event simulation | ❌ No | Drop |
| `SubProcessID` | string (UUID) | Sub-process identifier; 385 missing (only on scheduled/start rows) | Not needed for simulation | ❌ No | Drop |
| `current_task` | string (natural language) | Human-readable task description; 390 missing | Not needed for simulation | ❌ No | Drop |
| `response_status_code` | float64 {200, 418, 401} | HTTP status on 'complete' row: 200=OK, 418=precondition not met, 401=not authorised | Failure detail; only on 'complete' rows | ❌ No | Drop (derivable from lifecycle:state) |
| `human_workstation_green_button_pressed` | float64 {0, 1} | Sparse binary flag for human workstation interaction; 534 missing | Not needed for simulation | ❌ No | Drop |
| `unsatisfied_condition_description` | string (JSON) | Precondition failure details; 552 missing (only on failed 'complete' rows) | Failure diagnostics; not needed for simulation | ❌ No | Drop |

## Log Schema (Lifecycle Layout)

The event log uses a **lifecycle layout** where each activity instance spans up to 3 rows:

| Schema Field | Column | Value |
|---|---|---|
| Case ID | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Enabled (queue entry) | `lifecycle:transition` | `scheduled` |
| Service start | `lifecycle:transition` | `start` |
| Service end | `lifecycle:transition` | `complete` |
| Timestamp column | `time:timestamp` | Per-row timestamp |
| End time column | `operation_end_time` | Service end (on 'complete' row) |
| State column | `lifecycle:state` | — |
| Success values | — | `["success"]` |
| Failure values | — | `["failure"]` |

### Time Computations
- **Waiting time** = `time:timestamp` on 'start' row − `time:timestamp` on 'scheduled' row
- **Service time** = `operation_end_time` − `time:timestamp` on 'start' row
- **Complete service time** = `time:timestamp` on 'complete' row − `time:timestamp` on 'scheduled' row (includes queueing)

### Failure Handling
- 8 of 192 instances failed (4.2%)
- Failed instances have `lifecycle:state` = `failure` on the 'complete' row
- Retries appear as new activity instances (new `identifier:id`) of the same `case`
- Failure codes: 418 (precondition not met, 7 cases), 401 (not authorised, 1 case)

## Excluded Columns (11)

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id` |
| `case:concept:name` | Duplicate of `case` |
| `complete_service_time` | Derivable from timestamps |
| `requested_service_url` | Redundant; encodes info already in other columns |
| `parameters` | Not needed for discrete-event simulation |
| `SubProcessID` | Not needed; partially missing |
| `current_task` | Natural language description; partially missing |
| `response_status_code` | Derivable from `lifecycle:state` |
| `human_workstation_green_button_pressed` | Sparse; not simulation-relevant |
| `unsatisfied_condition_description` | Failure diagnostics only; not needed |

## Cleaning Summary

**Proposed cleaning:**
- Drop 10 non-simulation-relevant columns (see Excluded Columns above)
- No rows to drop: no missing values in key columns (`case`, `identifier:id`, `time:timestamp`, `lifecycle:transition`, `org:resource`, `concept:name`)
- No duplicate rows detected

**Columns retained (10):**
`time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `identifier:id`, `case`, `concept:name`, `org:resource`, `process_model_id`, `planned_operation_time`

## Remaining Ambiguities

None. All column roles are unambiguous given the authoritative context.
