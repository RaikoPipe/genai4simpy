# Column Mapping Report

## Dataset Summary

| Property | Value |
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
| Time window | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 UTC |
| Duration | 5,461.5 s (~91 min) |
| Success rate | 374 / 379 (98.7%) |
| Failures | 5 (lifecycle:state = "failure") |

## Column Mapping Table

| Column | Semantic Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes |
| `operation_end_time` | Service completion timestamp | End of service time (paired with `time:timestamp` on 'start' row) | Yes |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Encodes activity instance phases | Yes |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | Outcome on 'complete' row (success or failure) | Yes |
| `identifier:id` | Activity instance ID (e.g. `a_28559`) | Links the 3 lifecycle rows of one activity instance | Yes |
| `case` | Workpiece / order ID (e.g. `WF_104_18`) | Case identifier | Yes |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`) | Variant column | Yes |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity type | Yes |
| `org:resource` | Executing machine (e.g. `hbw_2`, `vgr_1`) | Resource | Yes |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Reference duration (not observed) | Yes |
| `complete_service_time` | Wall-clock time scheduled → complete (includes queueing) | Derived metric | Yes |
| `response_status_code` | HTTP status on complete row: 200 (OK), 418 (precondition), 401 (unauthorised) | Failure detail | Yes |

## Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (95.5% missing), not needed for simulation |
| `parameters` | Raw JSON parameter payload; redundant with activity/resource |
| `requested_service_url` | Redundant; reconstructable from activity + resource |
| `SubProcessID` | Internal subprocess UUID; not simulation-relevant |
| `current_task` | Human-readable description; redundant |
| `unsatisfied_condition_description` | Failure details already captured by `lifecycle:state` + `response_status_code` |
| `case:concept:name` | Exact duplicate of `case` |
| `event_id` | Internal event identifier; not needed |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans up to three rows:

| Schema Field | Column | Value |
|---|---|---|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Enabled (queue entry) | `lifecycle:transition` = `scheduled` | Queue entry timestamp in `time:timestamp` |
| Service start | `lifecycle:transition` = `start` | Service start timestamp in `time:timestamp` |
| Service end | — | `operation_end_time` on the 'start' row |
| Completion | `lifecycle:transition` = `complete` | Outcome in `lifecycle:state` |
| Outcome column | `lifecycle:state` | `success` / `failure` |

**Timing semantics:**
- **Waiting time** = `time:timestamp` on 'start' row − `time:timestamp` on 'scheduled' row
- **Service time** = `operation_end_time` − `time:timestamp` on 'start' row
- **Complete service time** = `time:timestamp` on 'complete' row − `time:timestamp` on 'scheduled' row (includes queueing)

**Failure semantics:**
- 5 out of 379 activity instances failed (`lifecycle:state` = "failure")
- `response_status_code` on failure rows: 418 (precondition not met, 3 cases), 401 (not authorised, 2 cases)
- Failed operations may be retried as a new activity instance of the same case

## Cleaning Summary

- **Rows removed:** 0 (no duplicates, no missing key values)
- **Columns removed:** 8 (non-simulation-relevant)
- **Columns retained:** 12

## Remaining Ambiguities

None. The schema is fully determined by the lifecycle layout and the authoritative semantics provided.
