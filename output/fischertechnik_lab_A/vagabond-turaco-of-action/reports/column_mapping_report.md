# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows | 576 |
| Columns | 20 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (418: precondition not met, 401: not authorised) |
| Time span | 2021-07-06 15:08:27 to 2021-07-06 15:61:51 (~53 min) |

## Log Schema

The log uses a **lifecycle layout** where each activity instance spans up to 3 rows:

| Schema Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `start_col` | `time:timestamp` (on `start` row) |
| `end_col` | `operation_end_time` (on `start` row) |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

**Lifecycle transitions per instance:**
1. `scheduled` → request queued at resource (`lifecycle:state` = "assigned")
2. `start` → service begins (`lifecycle:state` = "inProgress")
3. `complete` → service ends (`lifecycle:state` = "success" or "failure")

**Timing:**
- Waiting time = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- Service time = `operation_end_time` on `start` row − `time:timestamp` on `start` row
- Complete service time = `complete_service_time` (only on `complete` row; spans scheduled→complete)

## Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp | Yes | Keep |
| `operation_end_time` | Planned/actual end of service (per row) | End timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle column | Yes | Keep |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | State column | Yes | Keep |
| `identifier:id` | Unique activity instance ID (e.g., a_31551) | Instance column | Yes | Keep |
| `event_id` | Event-level ID (shared across lifecycle rows of one instance) | Event ID | No | Drop |
| `case` | Workpiece/order ID (e.g., WF_101_30) | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g., /hbw/unload, /vgr/pick_up_and_transport) | Activity column | Yes | Keep |
| `process_model_id` | Product variant/workflow model (e.g., WF_101) | Variant column | Yes | Keep |
| `org:resource` | Executing machine (e.g., vgr_1, hbw_2) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g., "0 days 00:00:46") | Reference duration | No | Drop |
| `complete_service_time` | Total time scheduled→complete (only on complete row) | Derived metric | No | Drop |
| `response_status_code` | HTTP status: 200 (success), 418 (precondition), 401 (unauth) | Failure detail | No | Drop |
| `requested_service_url` | Full REST API URL with parameters | Raw request data | No | Drop |
| `parameters` | JSON-like activity parameters (positions, quantities) | Raw parameters | No | Drop |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | Drop |
| `SubProcessID` | UUID sub-process identifier (sparse, 385 missing) | Raw process ID | No | Drop |
| `current_task` | Human-readable task description (sparse, 390 missing) | Description | No | Drop |
| `human_workstation_green_button_pressed` | Binary button press indicator (sparse, 534 missing) | Raw sensor data | No | Drop |
| `unsatisfied_condition_description` | Failure condition details (sparse, 552 missing) | Failure detail | No | Drop |

## Excluded Columns (11)

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id` for simulation purposes |
| `planned_operation_time` | Reference/nominal duration, not observed service time |
| `complete_service_time` | Derived metric (includes queueing), redundant with timestamps |
| `response_status_code` | Failure detail, outcome already captured in `lifecycle:state` |
| `requested_service_url` | Raw REST API URL, not needed for simulation |
| `parameters` | Raw parameter strings, not needed for simulation |
| `case:concept:name` | Exact duplicate of `case` column |
| `SubProcessID` | Sparse UUID, not relevant for discrete-event simulation |
| `current_task` | Sparse human-readable description, not needed |
| `human_workstation_green_button_pressed` | Sparse sensor data, not simulation-relevant |
| `unsatisfied_condition_description` | Sparse failure details, not needed for simulation |

## Cleaning Summary

- **No duplicate rows** detected
- **No missing values** in key columns (case, activity, resource, timestamps, lifecycle)
- **Missing values** only in excluded columns (SubProcessID, current_task, response_status_code, etc.)
- **Proposed cleaning:** Drop the 11 non-simulation-relevant columns listed above
- **No rows to drop** — all 576 rows have valid key data

## Data Quality Notes

- 8 failures (4.2%) out of 192 activity instances
- Failure codes: 418 (precondition not met, 7 instances), 401 (not authorised, 1 instance)
- Retries appear as new activity instances of the same case
- Resource naming convention: prefix (machine type) + suffix (_1 or _2 for shop floor)
- All 192 activity instances have complete lifecycle triples (scheduled, start, complete)

## Remaining Ambiguities

None identified. The log schema is fully determined and consistent with the data semantics.
