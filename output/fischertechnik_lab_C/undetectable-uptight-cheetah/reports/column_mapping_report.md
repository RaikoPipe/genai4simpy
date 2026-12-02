# Column Mapping Report — Fischertechnik Lab C

## Dataset Summary

| Metric | Value |
|---|---|
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Activities | 21 |
| Resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 (~5,462 s) |
| Success rate | 374 / 379 (98.7 %) |

## Log Schema

- **Layout**: Lifecycle (3 transitions per activity instance: `scheduled` → `start` → `complete`)
- **Instance key**: `identifier:id` (links the 3 lifecycle rows of one activity instance)
- **Case key**: `case` (workpiece/process instance, e.g. `WF_101_25`)
- **Activity**: `concept:name` (e.g. `/vgr/pick_up_and_transport`)
- **Resource**: `org:resource` (e.g. `hbw_2`, `vgr_1`)
- **Variant**: `process_model_id` (e.g. `WF_101`)
- **Timestamps**:
  - `time:timestamp` — event timestamp (scheduled, start, complete)
  - `operation_end_time` — computed end time for the activity instance
- **Lifecycle**:
  - `lifecycle:transition` — `scheduled` (enabled/queue entry), `start` (service start), `complete` (service end)
  - `lifecycle:state` — `assigned` (scheduled), `inProgress` (start), `success` / `failure` (complete)
- **Outcome**: `lifecycle:state` with success = `["success"]`, failure = `["failure"]`

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp (start_col) | Yes | Keep |
| `operation_end_time` | Computed end time of activity | End timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle phase (scheduled/start/complete) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | State (assigned/inProgress/success/failure) | State/outcome column | Yes | Keep |
| `event_id` | Numeric ID per activity instance | Instance identifier (numeric) | No | Keep (redundant with identifier:id) |
| `identifier:id` | String ID per activity instance (e.g. a_26595) | Instance column | Yes | Keep |
| `process_model_id` | Product variant / workflow type (WF_101–WF_1107) | Variant column | Yes | Keep |
| `case` | Workpiece/process instance (e.g. WF_101_25) | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity column | Yes | Keep |
| `org:resource` | Resource executing the activity (e.g. hbw_2) | Resource column | Yes | Keep |
| `planned_operation_time` | Target duration for the activity | Duration target | Yes | Keep |
| `requested_service_url` | HTTP URL of the service request | — | No | Dropped |
| `parameters` | JSON-like string of activity parameters | — | No | Dropped |
| `case:concept:name` | Duplicate of `case` column | — | No | Dropped |
| `SubProcessID` | UUID of subprocess (67 % missing) | — | No | Dropped |
| `current_task` | Human-readable task description (67 % missing) | — | No | Dropped |
| `response_status_code` | HTTP status code (200/401/418) (67 % missing) | — | No | Dropped |
| `complete_service_time` | Full response time including queueing (67 % missing) | — | No | Dropped |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (94 % missing) | — | No | Dropped |
| `unsatisfied_condition_description` | Error descriptions for failed conditions (99 % missing) | — | No | Dropped |

## Excluded Columns (9 dropped)

| Column | Reason |
|---|---|
| `requested_service_url` | Internal HTTP endpoint; not needed for simulation |
| `parameters` | Context-only routing parameters; not used for simulation logic |
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | 67 % missing; UUID not useful for simulation |
| `current_task` | 67 % missing; human-readable description only |
| `response_status_code` | 67 % missing; HTTP status codes not simulation-relevant |
| `complete_service_time` | 67 % missing; redundant with timestamps |
| `human_workstation_green_button_pressed` | 94 % missing; not simulation-relevant |
| `unsatisfied_condition_description` | 99 % missing; error diagnostics only |

## Cleaning Summary

- **Rows removed**: 0 (no duplicates, no missing key values)
- **Columns removed**: 9 (non-simulation-relevant)
- **Columns retained**: 11

## Remaining Ambiguities

- `event_id` is retained but redundant with `identifier:id`; both uniquely identify activity instances.
- `operation_end_time` is present on all rows; for `start` transitions it represents `operation_end_time` = `time:timestamp` + actual processing duration. For `scheduled` and `complete` transitions it may differ. Actual duration should be computed from `start` transitions only: `operation_end_time − time:timestamp` where `lifecycle:transition == 'start'`.
- `planned_operation_time` is a string in format `"0 days HH:MM:SS"`; needs parsing to timedelta for simulation use.
