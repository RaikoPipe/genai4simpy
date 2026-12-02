# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|-----------|-------|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1,383 |
| Rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 17:02:39 UTC (~99 min) |
| Success rate | 452/461 (98.0%) |
| Failure count | 9 |

## Log Layout

The event log uses a **lifecycle layout**: each activity instance is represented by 3 rows corresponding to the transitions `scheduled` → `start` → `complete`. The column `event_id` links the three rows of one activity instance.

## Column Mapping Table

| Raw Column | Simulation Role | Meaning | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Case ID | Workpiece identifier (e.g., `WF_101_13`) | ✅ Yes | Keep |
| `concept:name` | Activity | Operation name (e.g., `/vgr/pick_up_and_transport`) | ✅ Yes | Keep |
| `org:resource` | Resource | Machine executing the activity (e.g., `vgr_1`, `hbw_2`) | ✅ Yes | Keep |
| `time:timestamp` | Timestamp | ISO-8601 timestamp of each lifecycle transition | ✅ Yes | Keep (parse to seconds) |
| `operation_end_time` | End Timestamp | ISO-8601 timestamp when operation completed | ✅ Yes | Keep (parse to seconds) |
| `lifecycle:transition` | Lifecycle | Transition state: `scheduled`, `start`, `complete` | ✅ Yes | Keep |
| `lifecycle:state` | Outcome | Result: `assigned`, `inProgress`, `success`, `failure` | ✅ Yes | Keep |
| `process_model_id` | Variant | Product variant / workflow type (e.g., `WF_101`) | ✅ Yes | Keep |
| `planned_operation_time` | Planned Duration | Expected duration as string (e.g., `0 days 00:00:47`) | ✅ Yes | Keep (parse to seconds) |
| `identifier:id` | Instance ID | Unique activity instance identifier (e.g., `a_13068`) | ✅ Yes | Keep |
| `event_id` | Instance Link | Integer linking 3 lifecycle rows per instance | ❌ No | **Drop** (redundant with `identifier:id`) |
| `requested_service_url` | — | HTTP URL of the service request | ❌ No | **Drop** |
| `parameters` | — | JSON-like activity parameters (positions, quantities) | ❌ No | **Drop** |
| `SubProcessID` | — | UUID sub-process identifier (924 missing) | ❌ No | **Drop** |
| `current_task` | — | Human-readable task description (937 missing) | ❌ No | **Drop** |
| `response_status_code` | — | HTTP status code: 200, 401, 418 (922 missing) | ❌ No | **Drop** |
| `complete_service_time` | — | Full response time including queueing (922 missing) | ❌ No | **Drop** |
| `human_workstation_green_button_pressed` | — | Binary flag for HW green button (1296 missing) | ❌ No | **Drop** |
| `unsatisfied_condition_description` | — | Error descriptions for failed conditions (1356 missing) | ❌ No | **Drop** |
| `case:concept:name` | — | Duplicate of `case` column | ❌ No | **Drop** |

## Log Schema

| Schema Field | Column | Value |
|---|---|---|
| Case column | `case` | — |
| Activity column | `concept:name` | — |
| Resource column | `org:resource` | — |
| Variant column | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `event_id` | — |
| Start timestamp | `time:timestamp` | (on `start` transition row) |
| End timestamp | `operation_end_time` | (on `complete` transition row) |
| Enabled value | — | `scheduled` |
| Start value | — | `start` |
| Complete value | — | `complete` |
| State column | `lifecycle:state` | — |
| Success values | — | `success` |
| Failure values | — | `failure` |

## Duration Computation

- **Actual service duration**: Computed from `start` transition only:
  `actual_duration = operation_end_time − time:timestamp` where `lifecycle:transition == 'start'`
  (Note: `operation_end_time` is present on the `start` row and records when the operation actually ended.)
- **Complete service time** (queueing + service): Available in the dropped `complete_service_time` column; represents the full response time from `scheduled` to `complete`.
- **Waiting time**: Observable as `start_time − scheduled_time` (difference between `time:timestamp` on `start` row and `time:timestamp` on `scheduled` row).

## Cleaning Summary

- **Columns dropped**: 10 non-simulation-relevant columns removed.
- **Rows removed**: 0 (no missing values in key columns).
- **Duplicates**: 0 duplicate rows detected.
- **Failures retained**: All 9 failure entries preserved in `lifecycle:state` (reflects real factory behavior).

## Remaining Ambiguities

- None. The lifecycle layout is clean with exactly 3 transitions per instance (461 × 3 = 1,383 rows).
- `operation_end_time` is available on all rows and provides the definitive end timestamp for each activity instance.
- `planned_operation_time` is consistently formatted as `"0 days HH:MM:SS"` and can be parsed to seconds.
