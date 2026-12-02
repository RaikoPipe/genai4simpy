# Column Mapping Report

## Dataset Summary

| Property | Value |
|----------|-------|
| Source file | `work_files/eventlog.parquet` |
| Rows | 576 |
| Columns | 20 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 → 2021-07-06 16:01:31 (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (418: precondition not met, 401: not authorised) |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance is represented by up to 3 rows linked by `identifier:id`:

| Role | Column | Value |
|------|--------|-------|
| Case ID | `case` | Workpiece/order identifier (e.g., `WF_101_30`) |
| Activity | `concept:name` | Activity name (e.g., `/hbw/unload`) |
| Resource | `org:resource` | Executing machine (e.g., `hbw_2`) |
| Variant | `process_model_id` | Product variant/workflow model (e.g., `WF_101`) |
| Lifecycle column | `lifecycle:transition` | Transition type |
| Instance ID | `identifier:id` | Links lifecycle rows of one activity instance |
| Request (queue entry) | `lifecycle:transition = 'scheduled'` | Activity queued at resource |
| Service start | `lifecycle:transition = 'start'` | Service begins |
| Service end | `operation_end_time` | Timestamp on 'start' row (actual service completion) |
| Completion | `lifecycle:transition = 'complete'` | Lifecycle complete row |
| Outcome | `lifecycle:state` | `'success'` or `'failure'` (on complete row) |

**Key timing relationships:**
- **Service time** = `operation_end_time` − `time:timestamp` (on 'start' row)
- **Queueing time** = `time:timestamp` (on 'start' row) − `time:timestamp` (on 'scheduled' row)
- **Complete service time** = `time:timestamp` (on 'complete' row) − `time:timestamp` (on 'scheduled' row)

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle transition time | **Required** | Keep |
| `operation_end_time` | Service completion timestamp | End of service time | **Required** | Keep |
| `lifecycle:transition` | Lifecycle phase (scheduled/start/complete) | Activity instance state | **Required** | Keep |
| `lifecycle:state` | Outcome (success/failure/assigned/inProgress) | Activity result | **Required** | Keep |
| `identifier:id` | Activity instance ID (e.g., `a_31551`) | Links lifecycle rows | **Required** | Keep |
| `event_id` | Event identifier (integer) | Links lifecycle rows | **Required** | Keep |
| `case` | Case/workpiece ID (e.g., `WF_101_30`) | Case identifier | **Required** | Keep |
| `concept:name` | Activity name (e.g., `/hbw/unload`) | Activity type | **Required** | Keep |
| `org:resource` | Executing resource (e.g., `hbw_2`) | Resource/machine | **Required** | Keep |
| `process_model_id` | Product variant/workflow (e.g., `WF_101`) | Variant/route | **Required** | Keep |
| `planned_operation_time` | Nominal planned duration | Reference duration | Informative | Keep |
| `complete_service_time` | Total scheduled→complete time | Includes queueing delay | Informative | Keep |
| `response_status_code` | HTTP status (200/418/401) | Failure detail | Informative | Keep |
| `case:concept:name` | Duplicate of `case` | Redundant | Irrelevant | Drop |
| `SubProcessID` | UUID subprocess identifier | Sparse (385 missing) | Irrelevant | Drop |
| `current_task` | Human-readable task description | Sparse (390 missing) | Irrelevant | Drop |
| `requested_service_url` | Full HTTP service URL | Redundant with activity+resource | Irrelevant | Drop |
| `parameters` | JSON activity parameters | Redundant | Irrelevant | Drop |
| `human_workstation_green_button_pressed` | Green button press (binary) | Sparse (534 missing), not needed | Irrelevant | Drop |
| `unsatisfied_condition_description` | Failure condition details | Sparse (552 missing) | Irrelevant | Drop |

## Excluded Columns (8)

| Column | Reason |
|--------|--------|
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | Sparse UUID, no simulation use |
| `current_task` | Sparse human-readable description |
| `requested_service_url` | Redundant (activity + resource + params) |
| `parameters` | Redundant JSON parameters |
| `human_workstation_green_button_pressed` | Sparse binary, not simulation-relevant |
| `unsatisfied_condition_description` | Sparse failure details |

## Cleaning Summary

**Proposed cleaning operations:**
1. **Drop 8 irrelevant columns**: `case:concept:name`, `SubProcessID`, `current_task`, `requested_service_url`, `parameters`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`
2. **No rows to drop**: No missing values in key columns (case, activity, resource, timestamps, lifecycle)
3. **No duplicates**: 0 duplicate rows detected

**Columns retained for simulation (12):**
- Core schema (10): `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `identifier:id`, `event_id`, `case`, `concept:name`, `org:resource`, `process_model_id`
- Informative (2): `planned_operation_time`, `complete_service_time`, `response_status_code`

## Remaining Ambiguities

1. **`operation_end_time` on 'scheduled' and 'complete' rows**: The `operation_end_time` column is populated on all 3 lifecycle rows. For 'scheduled' and 'complete' rows, it appears to carry the same value as the 'start' row's `operation_end_time` (the actual service completion time). This is consistent with the schema where service time = `operation_end_time` − `time:timestamp` on the 'start' row.

2. **Retry handling**: Failed operations (8 cases) appear to be retried as new activity instances of the same case. The log schema captures retries naturally as separate instances with different `identifier:id` values.

3. **Resource suffixes**: Resources like `hbw_1`/`hbw_2` denote different shop floors. The suffix is part of the resource identity and should be preserved.
