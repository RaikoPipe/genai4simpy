# Column Mapping Report

## Dataset Summary

| Metric | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (before cleaning) | 1383 |
| Rows (after cleaning) | 1383 |
| Columns (before cleaning) | 20 |
| Columns (after cleaning) | 12 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Successful outcomes | 452 |
| Failed outcomes | 9 |

## Simulation Window

| Parameter | Value |
|---|---|
| T0 (first event) | 2021-06-30T15:24:34.013477+00:00 |
| T (last event) | 2021-06-30T17:03:17.726000+00:00 |
| Duration | ~5944 seconds (~99 minutes) |

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO 8601 timestamp of each lifecycle event | Timestamp (lifecycle event time) | Yes | Keep |
| `operation_end_time` | ISO 8601 timestamp when service ended | End timestamp (service completion) | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition column | Yes | Keep |
| `lifecycle:state` | Outcome state: assigned/inProgress/success/failure | Outcome column | Yes | Keep |
| `identifier:id` | Unique activity instance ID (e.g. a_13068) | Instance link (groups 3 lifecycle rows) | Yes | Keep |
| `process_model_id` | Product variant / workflow model (WF_101..WF_1107) | Variant column | Yes | Keep |
| `case` | Workpiece/order ID (e.g. WF_104_8) | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity column | Yes | Keep |
| `org:resource` | Executing machine (e.g. vgr_1, mm_2) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. "0 days 00:00:47") | Reference duration | Yes | Keep |
| `response_status_code` | HTTP status: 200=OK, 418=precondition fail, 401=unauthorized | Failure detail | Yes | Keep |
| `complete_service_time` | Wall-clock time from scheduled to complete | Derived metric (includes queueing) | Yes | Keep |
| `human_workstation_green_button_pressed` | Sparse binary flag for HW green button | Not needed | No | Dropped |
| `parameters` | JSON-like activity parameters | Not simulation-relevant | No | Dropped |
| `requested_service_url` | Full HTTP URL of service request | Not simulation-relevant | No | Dropped |
| `SubProcessID` | UUID subprocess identifier | Not simulation-relevant | No | Dropped |
| `current_task` | Human-readable task description | Not simulation-relevant | No | Dropped |
| `unsatisfied_condition_description` | Failure precondition details | Not simulation-relevant | No | Dropped |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | Dropped |
| `event_id` | Sequential event identifier | Not simulation-relevant | No | Dropped |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans exactly 3 rows linked by `identifier:id`:

| Schema Parameter | Value |
|---|---|
| Layout | Lifecycle |
| Case column | `case` |
| Activity column | `concept:name` |
| Resource column | `org:resource` |
| Variant column | `process_model_id` |
| Lifecycle column | `lifecycle:transition` |
| Instance column | `identifier:id` |
| Enabled value (queue entry) | `scheduled` |
| Start value (service begins) | `start` |
| Complete value (service ends) | `complete` |
| State column | `lifecycle:state` |
| Success values | `["success"]` |
| Failure values | `["failure"]` |
| Start timestamp | `time:timestamp` (on the "start" row) |
| End timestamp | `operation_end_time` |

### Lifecycle Flow

```
scheduled ──► start ──► complete
  (queued)    (service   (outcome:
              begins)    success/failure)
```

- **Waiting time** = `time:timestamp` on "start" row − `time:timestamp` on "scheduled" row
- **Service time** = `operation_end_time` − `time:timestamp` on "start" row
- **Complete service time** = `time:timestamp` on "complete" row − `time:timestamp` on "scheduled" row (includes queueing)

### Outcome Details

- `lifecycle:state` on "scheduled" rows: `assigned`
- `lifecycle:state` on "start" rows: `inProgress`
- `lifecycle:state` on "complete" rows: `success` (452) or `failure` (9)
- `response_status_code` on failures: 418 (precondition not met, 7 occurrences) or 401 (not authorised, 2 occurrences)

## Cleaning Summary

| Operation | Details |
|---|---|
| Columns dropped | 8: `human_workstation_green_button_pressed`, `parameters`, `requested_service_url`, `SubProcessID`, `current_task`, `unsatisfied_condition_description`, `case:concept:name`, `event_id` |
| Rows dropped | 0 (no missing values in key columns, no duplicates) |
| Output | `eventlog_cleaned.parquet` (1383 rows × 12 columns) |

## Remaining Ambiguities

- None identified. The lifecycle structure is clean: exactly 461 instances × 3 transitions = 1383 rows, with consistent state transitions and no missing timestamps.
