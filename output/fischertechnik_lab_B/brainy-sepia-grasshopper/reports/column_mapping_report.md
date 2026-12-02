# Column Mapping Report

## Dataset Summary
- **Rows:** 1383 (461 activity instances × 3 lifecycle transitions each)
- **Columns:** 20
- **Activity instances:** 461
- **Cases (workpieces):** 38
- **Activities:** 20 distinct
- **Resources:** 15 distinct
- **Product variants (process models):** 9
- **Time span:** 2021-06-30 15:24:34 → 2021-06-30 17:03:18 (~5944 s)
- **Outcomes:** 452 success, 9 failure

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | Keep |
| `operation_end_time` | Service end timestamp | End of service (paired with start row's `time:timestamp`) | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Encodes activity instance phases | Yes | Keep |
| `lifecycle:state` | Outcome on complete row: success/failure; assigned/inProgress on others | Activity outcome | Yes | Keep |
| `identifier:id` | Unique activity instance ID (e.g. a_17597) | Links the 3 lifecycle rows of one instance | Yes | Keep |
| `event_id` | Numeric event identifier | Redundant with identifier:id | No | Drop |
| `case` | Workpiece/order ID (e.g. WF_101_13) | Case identifier | Yes | Keep |
| `case:concept:name` | Duplicate of `case` | Redundant | No | Drop |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity identifier | Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g. WF_101) | Variant column | Yes | Keep |
| `org:resource` | Executing machine (e.g. vgr_1, hbw_2) | Resource identifier | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (string, e.g. "0 days 00:00:47") | Reference duration (not observed) | No | Drop |
| `complete_service_time` | Wall-clock from scheduled → complete (includes queueing) | Derived metric | No | Drop |
| `requested_service_url` | Full HTTP URL of the service request | Contains resource/activity info already captured | No | Drop |
| `parameters` | JSON-like string of operation parameters | Operational detail, not needed for simulation | No | Drop |
| `SubProcessID` | UUID sub-process identifier (924 missing) | Not needed | No | Drop |
| `current_task` | Human-readable task description (937 missing) | Not needed | No | Drop |
| `response_status_code` | HTTP status on complete row: 200/418/401 | Failure detail (redundant with lifecycle:state) | No | Drop |
| `human_workstation_green_button_pressed` | Binary button press (1296 missing) | Sparse, not simulation-relevant | No | Drop |
| `unsatisfied_condition_description` | Failure reason details (1356 missing) | Diagnostic only | No | Drop |

## Log Schema

- **Layout:** Lifecycle (one activity instance = 3 rows: scheduled → start → complete)
- **Case column:** `case`
- **Activity column:** `concept:name`
- **Resource column:** `org:resource`
- **Variant column:** `process_model_id`
- **Lifecycle column:** `lifecycle:transition`
- **Instance column:** `identifier:id`
- **Enabled value (queue entry):** `scheduled`
- **Start value (service begins):** `start`
- **Complete value (service ends):** `complete`
- **State column:** `lifecycle:state`
- **Success values:** `["success"]`
- **Failure values:** `["failure"]`
- **Start timestamp:** `time:timestamp` (on the 'start' row)
- **End timestamp:** `operation_end_time`

## Excluded Columns (11)
`event_id`, `case:concept:name`, `planned_operation_time`, `complete_service_time`, `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`

## Cleaning Summary
- No duplicate rows.
- Drop 11 non-simulation-relevant columns.
- No missing values in key schema columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `identifier:id`).

## Remaining Ambiguities
None. The schema is fully determined and validated by the set_log_schema call (0 warnings, all 461 instances observed with enabled times).
