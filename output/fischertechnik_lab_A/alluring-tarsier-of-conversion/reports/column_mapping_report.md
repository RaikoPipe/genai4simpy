# Column Mapping Report

## Dataset Summary

| Metric | Value |
|--------|-------|
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Activity instances | 192 |
| Lifecycle transitions per instance | 3 (scheduled, start, complete) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Process model variants | 9 |
| Time span | ~53 minutes (3183.2 seconds) |
| Success outcomes | 184 |
| Failure outcomes | 8 |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Keep — primary timestamp |
| `operation_end_time` | Planned operation end time | Reference end time for activity | Yes | Keep — used to compute actual duration from start transition |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition indicator | Yes | Keep — maps to enabled/start/complete |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome state | Yes | Keep — success/failure on complete rows |
| `identifier:id` | Unique activity instance ID (e.g., a_31551) | Instance linking column | Yes | Keep — links 3 lifecycle rows per instance |
| `process_model_id` | Process model / product variant (e.g., WF_101) | Variant column | Yes | Keep — distinguishes product types |
| `case` | Workpiece/case ID (e.g., WF_104_20) | Case identifier | Yes | Keep — groups activity instances by workpiece |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity identifier | Yes | Keep — 20 distinct activities |
| `org:resource` | Resource executing the activity (e.g., vgr_1) | Resource identifier | Yes | Keep — 15 distinct resources |
| `planned_operation_time` | Planned service duration (e.g., "0 days 00:00:46") | Reference planned duration | Low priority | Keep for reference |
| `parameters` | String-dict of operation parameters | Parameter container | Yes | Keep — parse into start_position, end_position, quantity, workpiece_size |
| `response_status_code` | HTTP response code (200, 401, 418) | Failure-type detail | Yes | Keep — provides failure classification beyond lifecycle:state |
| `complete_service_time` | Full scheduled-to-complete duration | Queue + service span | No | Retain but do not use for service time |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Field | Column | Value |
|-------------|--------|-------|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Start timestamp | `time:timestamp` | — |
| End timestamp | `operation_end_time` | — |
| Enabled value | `scheduled` | Queue entry / request |
| Start value | `start` | Service start |
| Complete value | `complete` | Service completion |
| State column | `lifecycle:state` | — |
| Success values | `success` | — |
| Failure values | `failure` | — |

### Lifecycle Mapping

| Transition | State | Meaning |
|-----------|-------|---------|
| `scheduled` | `assigned` | Activity requested / queued |
| `start` | `inProgress` | Service execution begins |
| `complete` | `success` or `failure` | Service execution ends |

### Duration Computation

**Actual service duration** is computed from start-transition events only:
```
actual_duration = operation_end_time − time:timestamp  (where lifecycle:transition == 'start')
```

`complete_service_time` measures the full scheduled-to-complete span (includes queueing delay) and is **not** used for service time.

## Excluded Columns

| Column | Reason |
|--------|--------|
| `human_workstation_green_button_pressed` | Sparse (only 42 non-null), out of scope for simulation |
| `requested_service_url` | Redundant — activity, resource, and parameters already captured |
| `SubProcessID` | Sparse (385 missing), UUIDs with no simulation relevance |
| `current_task` | Sparse (390 missing), natural language descriptions |
| `unsatisfied_condition_description` | Sparse (552 missing), failure diagnostics only |
| `event_id` | Redundant — `identifier:id` serves as instance identifier |
| `case:concept:name` | Duplicate of `case` column |

## Cleaning Summary

- **Rows removed**: 0 (no row/duplicate removal per instructions)
- **Columns dropped**: 7 (see excluded columns above)
- **Columns retained**: 13
- **Output**: `eventlog_cleaned.parquet`

## Remaining Ambiguities

1. **Parameters parsing**: The `parameters` column contains a string-dict format with varying keys (`parameter_start_position`, `parameter_end_position`, `parameter_quantity`, `parameter_burn_workpiece_size`, `parameter_burn_workpiece_thickness`, `parameter_hbw_slot`, `parameter_use_nfc`, `parameter_temper_intensity`, `parameter_sorting_machine_ejection_position`). These should be parsed into separate columns during downstream processing.
2. **Workpiece size**: The context mentions parsing `workpiece_size` from parameters, but the actual parameter keys use `parameter_burn_workpiece_size` (for burn activities) and may not exist for all activity types. This requires activity-specific handling.
3. **Failure classification**: 8 failures map to `response_status_code` values of 401 (auth error, 1 occurrence) and 418 (precondition failed, 7 occurrences). The `unsatisfied_condition_description` column was dropped but contained detailed failure reasons.
