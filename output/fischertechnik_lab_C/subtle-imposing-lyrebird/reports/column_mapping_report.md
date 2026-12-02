# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows | 1,137 |
| Columns | 20 |
| Activity instances | 379 |
| Cases (workpieces/orders) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Successful completions | 374 |
| Failed completions | 5 |
| Observation window start | 2021-07-01 18:48:23.227456+00:00 |
| Observation window end | ~2021-07-01 20:19:24.734000+00:00 |
| Observation duration | ~91 minutes (5,461.5 seconds) |

The log uses a **lifecycle layout**: each activity instance produces up to 3 rows
(`scheduled`, `start`, `complete`), linked by `identifier:id`.

---

## Column Mapping Table

| Column | Data Type | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|---|
| `time:timestamp` | datetime | Timestamp of each lifecycle event | Event timestamp (start_col for lifecycle) | Yes | Keep |
| `operation_end_time` | datetime | End of service for the activity instance | Service end timestamp (end_col) | Yes | Keep |
| `lifecycle:transition` | categorical | Lifecycle phase: scheduled/start/complete | Lifecycle column | Yes | Keep |
| `lifecycle:state` | categorical | Outcome: assigned/inProgress/success/failure | State column (success/failure) | Yes | Keep |
| `event_id` | int64 | Event group ID (3 per activity instance) | Alternate instance identifier | No | Drop (redundant with identifier:id) |
| `identifier:id` | string | Unique activity instance ID (e.g. a_28869) | Instance column (links lifecycle rows) | Yes | Keep |
| `process_model_id` | categorical | Product variant / workflow model (WF_101..WF_1107) | Variant column | Yes | Keep |
| `case` | string | Workpiece/order ID (e.g. WF_103_24) | Case column | Yes | Keep |
| `concept:name` | categorical | Activity name (e.g. /vgr/pick_up_and_transport) | Activity column | Yes | Keep |
| `requested_service_url` | string | Full REST API URL with resource and parameters | Raw API call detail | No | Drop |
| `org:resource` | categorical | Executing machine (e.g. vgr_1, hbw_2) | Resource column | Yes | Keep |
| `planned_operation_time` | timedelta (str) | Nominal planned duration of the operation | Reference duration (not observed) | No | Drop |
| `parameters` | string (JSON) | Activity-specific parameters (positions, slots) | Raw parameter detail | No | Drop |
| `case:concept:name` | string | Duplicate of `case` column | Redundant | No | Drop |
| `SubProcessID` | string (UUID) | Sub-process identifier (sparse, 760 missing) | Internal workflow tracking | No | Drop |
| `current_task` | string | Human-readable task description (sparse) | Descriptive text | No | Drop |
| `response_status_code` | float64 | HTTP status: 200=OK, 418=precondition, 401=unauth | Failure detail (on complete rows) | No | Drop (outcome captured by lifecycle:state) |
| `complete_service_time` | timedelta (str) | Total time from scheduled to complete (includes queueing) | Derived metric | No | Drop (can be computed from timestamps) |
| `human_workstation_green_button_pressed` | float64 | Binary flag for HW green button (sparse, 1086 missing) | Sparse operational detail | No | Drop |
| `unsatisfied_condition_description` | string | Error details for failed operations (sparse) | Failure diagnostics | No | Drop |

---

## Log Schema

The log follows a **lifecycle layout** with the following mapping:

| Schema Parameter | Column | Value |
|---|---|---|
| Case column | `case` | Workpiece/order identifier |
| Activity column | `concept:name` | Activity name (21 distinct) |
| Resource column | `org:resource` | Machine name (15 distinct) |
| Variant column | `process_model_id` | Product variant (9 distinct) |
| Lifecycle column | `lifecycle:transition` | scheduled / start / complete |
| Instance column | `identifier:id` | Links the 3 lifecycle rows per activity instance |
| Start timestamp | `time:timestamp` (on "start" row) | Service start time |
| End timestamp | `operation_end_time` | Service end time |
| Enabled timestamp | `time:timestamp` (on "scheduled" row) | Queue entry time |
| State column | `lifecycle:state` | success / failure (on "complete" row) |
| Success values | `["success"]` | — |
| Failure values | `["failure"]` | — |

### Lifecycle Transitions

| Transition | lifecycle:state | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity request queued at resource |
| `start` | `inProgress` | Service begins on resource |
| `complete` | `success` or `failure` | Service ends with outcome |

### Timing

- **Service time** = `operation_end_time` − `time:timestamp` (on the "start" row)
- **Queueing time** = `time:timestamp` (on "start" row) − `time:timestamp` (on "scheduled" row)
- **Complete service time** = `time:timestamp` (on "complete" row) − `time:timestamp` (on "scheduled" row)

### Failures

5 out of 379 activity instances failed (1.3%). Failed instances have:
- `lifecycle:state` = "failure" on the complete row
- `response_status_code` = 418 (precondition not met, 3 cases) or 401 (not authorised, 2 cases)
- Retries appear as new activity instances of the same case

---

## Excluded Columns (11 columns)

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id` |
| `requested_service_url` | Raw API detail, not needed for simulation |
| `planned_operation_time` | Nominal duration, not observed service time |
| `parameters` | Raw parameter JSON, not needed for simulation |
| `case:concept:name` | Duplicate of `case` |
| `SubProcessID` | Sparse internal workflow tracking |
| `current_task` | Sparse descriptive text |
| `response_status_code` | Outcome already captured by `lifecycle:state` |
| `complete_service_time` | Derived metric, computable from timestamps |
| `human_workstation_green_button_pressed` | Sparse, not simulation-relevant |
| `unsatisfied_condition_description` | Sparse failure diagnostics |

---

## Cleaning Summary

Proposed cleaning operations:
1. **Drop 11 non-simulation-relevant columns** (see excluded columns above)
2. **No rows to drop** — all rows have valid values for key schema columns
3. **No duplicate rows** detected

Remaining columns after cleaning (9):
`time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`,
`identifier:id`, `process_model_id`, `case`, `concept:name`, `org:resource`

---

## Remaining Ambiguities

- None identified. The lifecycle layout is clean: 379 instances × 3 transitions = 1,137 rows,
  with exactly 379 of each transition type and consistent state values.
