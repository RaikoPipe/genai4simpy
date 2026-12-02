# Column Mapping Report — Fischertechnik Lab A

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Cleaned file | `data/cleaned_event_log.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 (no rows dropped) |
| Columns (raw) | 20 |
| Columns (cleaned) | 22 (8 dropped, 9 parsed from parameters, 1 computed) |
| Activity instances | 192 (3 lifecycle rows each) |
| Cases (workpieces) | 18 |
| Activities | 20 distinct |
| Resources | 15 distinct |
| Process models (variants) | 9 distinct |
| Time span | 2021-07-06 15:08:27 → 15:53:11 UTC (~36 min) |
| Success rate | 184/192 = 95.8% |
| Failure count | 8 (4.2%) |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (UTC) | Lifecycle event time | Yes | Retained |
| `operation_end_time` | Predicted/actual end of operation | Service end time (on start row) | Yes | Retained |
| `lifecycle:transition` | Lifecycle phase: scheduled/start/complete | Lifecycle transition | Yes | Retained |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity state + outcome | Yes | Retained |
| `event_id` | Numeric activity instance ID (192 unique, 3 rows each) | Instance identifier (numeric) | Yes | Retained |
| `identifier:id` | String activity instance ID (e.g. a_31551) | Instance identifier (string) | Yes | Retained |
| `process_model_id` | Workflow variant (WF_101…WF_1107) | Product variant / process model | Yes | Retained |
| `case` | Workpiece ID (e.g. WF_104_20) | Case / entity ID | Yes | Retained |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity type | Yes | Retained |
| `org:resource` | Resource executing the activity (e.g. vgr_1, hbw_2) | Resource | Yes | Retained |
| `planned_operation_time` | Planned duration for the activity (timedelta) | Reference duration | Yes | Retained |
| `response_status_code` | HTTP status: 200 (OK), 401 (auth), 418 (precondition) | Failure type detail | Yes | Retained |
| `actual_duration` | Computed: operation_end_time − time:timestamp (start rows only) | Service duration | Yes | **Computed** |
| `start_position` | Parsed from parameters: start location | Activity parameter | Yes | **Parsed** |
| `end_position` | Parsed from parameters: end location | Activity parameter | Yes | **Parsed** |
| `quantity` | Parsed from parameters: operation count | Activity parameter | Yes | **Parsed** |
| `burn_workpiece_size` | Parsed from parameters: workpiece size for burn | Activity parameter | Yes | **Parsed** |
| `burn_workpiece_thickness` | Parsed from parameters: workpiece thickness | Activity parameter | Yes | **Parsed** |
| `hbw_slot` | Parsed from parameters: HBW slot position | Activity parameter | Yes | **Parsed** |
| `use_nfc` | Parsed from parameters: NFC usage flag | Activity parameter | Yes | **Parsed** |
| `temper_intensity` | Parsed from parameters: temper intensity | Activity parameter | Yes | **Parsed** |
| `sorting_machine_ejection_position` | Parsed from parameters: ejection position | Activity parameter | Yes | **Parsed** |

## Excluded Columns

| Column | Reason |
|---|---|
| `parameters` | Replaced by 9 parsed sub-columns |
| `human_workstation_green_button_pressed` | Sparse (42/576 non-null), out of scope for simulation |
| `complete_service_time` | Not used; actual_duration computed from timestamps instead |
| `requested_service_url` | Redundant — activity, resource, and parameters already captured |
| `SubProcessID` | Internal UUID, no simulation relevance |
| `current_task` | Verbose human-readable description, no simulation relevance |
| `unsatisfied_condition_description` | Sparse failure detail (24/576 non-null), not needed for simulation |
| `case:concept:name` | Exact duplicate of `case` column |

## Cleaning Summary

- **No rows dropped** — all 576 rows retained (192 activity instances × 3 lifecycle transitions).
- **No duplicates removed** — raw data had 0 duplicate rows.
- **8 columns dropped** (see Excluded Columns table).
- **9 columns parsed** from the `parameters` string-dict.
- **1 column computed**: `actual_duration` = `operation_end_time` − `time:timestamp` (on `start` lifecycle rows only).
- **Timestamps parsed** to `datetime64[us, UTC]`.
- **Planned operation time** parsed to `timedelta64[us]`.

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Lifecycle Value | State | Timestamp Meaning |
|---|---|---|
| `scheduled` | `assigned` | Queue entry / request time (enabled time) |
| `start` | `inProgress` | Service start time |
| `complete` | `success` or `failure` | Service completion time |

- **Instance column**: `identifier:id` (links the 3 lifecycle rows of one activity instance)
- **Case column**: `case` (workpiece ID)
- **Activity column**: `concept:name` (20 distinct activities)
- **Resource column**: `org:resource` (15 distinct resources)
- **Variant column**: `process_model_id` (9 workflow variants)
- **Outcome column**: `lifecycle:state` (success = success, failure = failure)
- **Waiting time** is observable: `start` timestamp − `scheduled` timestamp
- **Service duration** is observable: `operation_end_time` − `start` timestamp (or via `actual_duration` column)

## Remaining Ambiguities

1. **`event_id` vs `identifier:id`**: Both uniquely identify activity instances (192 each, 3 rows per instance). They are perfectly correlated. `identifier:id` is retained as the primary instance key; `event_id` is kept for reference.
2. **`response_status_code`**: Only populated on `complete` rows (192/576 non-null). Values: 200 (184), 418 (7), 401 (1). The 8 failures map to non-200 status codes.
3. **`quantity` parameter**: Appears only in punch/sort activities (6/576 non-null). Represents repetition count for punching operations.
4. **`burn_workpiece_size`**: Numeric string values (30, 40, 50, 60) in some activities, categorical (regular, large, maxi, middle) in others. Context-dependent meaning.
