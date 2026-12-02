# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 (no rows removed) |
| Columns (raw) | 20 |
| Columns (cleaned) | 20 (8 dropped, 9 parsed from parameters) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Activities | 20 |
| Resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 to 2021-07-06 15:61:51 (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failure count | 8 |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Field | Column | Value |
|---|---|---|
| Case (workpiece) | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant (process model) | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance (links lifecycle rows) | `event_id` | — |
| Timestamp | `time:timestamp` | — |
| Enabled (queue entry) | `lifecycle:transition` | `scheduled` |
| Service start | `lifecycle:transition` | `start` |
| Service end | `lifecycle:transition` | `complete` |
| Outcome column | `lifecycle:state` | — |
| Success values | — | `success` |
| Failure values | — | `failure` |

**Duration computation**: Actual duration is computed from the `start` transition row only:
`actual_duration = operation_end_time − time:timestamp` (where `lifecycle:transition == 'start'`).
The `complete_service_time` column was dropped as it is not used.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Retained |
| `operation_end_time` | Planned/actual end time of operation | Service end time (on start rows) | Yes | Retained |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition indicator | Yes | Retained |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Outcome state | Yes | Retained |
| `event_id` | Unique activity instance ID (int) | Instance identifier linking lifecycle rows | Yes | Retained |
| `process_model_id` | Process model / product variant (e.g. WF_103) | Variant column | Yes | Retained |
| `case` | Workpiece ID (e.g. WF_103_29) | Case identifier | Yes | Retained |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity name | Yes | Retained |
| `org:resource` | Resource name (e.g. vgr_1, hbw_2) | Resource identifier | Yes | Retained |
| `planned_operation_time` | Planned duration (e.g. "0 days 00:00:46") | Reference duration | Yes | Retained |
| `response_status_code` | HTTP status: 200 (OK), 401 (auth), 418 (precondition) | Failure type detail | Yes | Retained |
| `start_position` | Parsed from parameters: start position | Activity parameter | Yes | Parsed from parameters |
| `end_position` | Parsed from parameters: end position | Activity parameter | Yes | Parsed from parameters |
| `quantity` | Parsed from parameters: workpiece quantity | Activity parameter | Yes | Parsed from parameters |
| `workpiece_size` | Parsed from parameters: burn workpiece size | Activity parameter | Yes | Parsed from parameters |
| `workpiece_thickness` | Parsed from parameters: burn thickness | Activity parameter | Yes | Parsed from parameters |
| `hbw_slot` | Parsed from parameters: high-bay warehouse slot | Activity parameter | Yes | Parsed from parameters |
| `use_nfc` | Parsed from parameters: NFC usage flag | Activity parameter | Yes | Parsed from parameters |
| `temper_intensity` | Parsed from parameters: temper intensity | Activity parameter | Yes | Parsed from parameters |
| `sorting_machine_ejection_position` | Parsed from parameters: ejection position | Activity parameter | Yes | Parsed from parameters |

## Excluded Columns

| Column | Reason for Exclusion |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (92.7% missing), out of scope for simulation |
| `SubProcessID` | Sparse (66.8% missing), UUIDs with no simulation relevance |
| `current_task` | Sparse (67.7% missing), human-readable descriptions |
| `requested_service_url` | Redundant — information already in activity/resource/parameters |
| `unsatisfied_condition_description` | Sparse (95.8% missing), failure diagnostic details |
| `complete_service_time` | Not used — actual duration computed from start rows |
| `case:concept:name` | Duplicate of `case` column |
| `identifier:id` | Duplicate of `event_id` column |
| `parameters` | Original string-dict replaced by parsed columns |

## Cleaning Summary

- **Rows removed**: 0 (no row/duplicate removal per specification)
- **Columns dropped**: 8 (`human_workstation_green_button_pressed`, `SubProcessID`, `current_task`, `requested_service_url`, `unsatisfied_condition_description`, `complete_service_time`, `case:concept:name`, `identifier:id`)
- **Columns parsed**: `parameters` string-dict expanded into 9 typed columns
- **Net column change**: 20 → 20 (8 dropped, 1 replaced by 9)

## Remaining Ambiguities

1. **`operation_end_time` on scheduled rows**: On `scheduled` rows, `operation_end_time` differs from the `start` row's `operation_end_time`. The `scheduled` row's value appears to be a predicted end time. Only the `start` row's `operation_end_time` should be used for duration computation.
2. **`response_status_code` distribution**: 184 success (200), 7 precondition failures (418), 1 auth failure (401). The 8 failures map to `lifecycle:state == 'failure'`. Missing on scheduled/start rows (66.7% null).
3. **Parameter sparsity**: Parsed parameter columns are sparse by design — each activity type uses different parameters (e.g., `workpiece_size` only for burn activities, `hbw_slot` only for warehouse activities).