# Column Mapping Report — Fischertechnik Lab A

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 27 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Process model variants | 9 |
| Time span | 2021-07-06 15:08:27 → 15:61:51 (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failure count | 8 |

The log uses a **lifecycle layout**: each activity instance produces 3 rows (`scheduled`, `start`, `complete`), linked by `event_id`.

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | **Keep** (start_col) |
| `operation_end_time` | Predicted operation completion time | Reference timestamp | No | Keep (informational) |
| `lifecycle:transition` | Transition: scheduled/start/complete | Lifecycle state machine | Yes | **Keep** (lifecycle_col) |
| `lifecycle:state` | State: assigned/inProgress/success/failure | Outcome indicator | Yes | **Keep** (state_col) |
| `event_id` | Activity instance ID (192 unique, 3 rows each) | Instance linkage | Yes | **Keep** (instance_col) |
| `identifier:id` | Internal activity identifier (a_XXXXX) | Redundant ID | No | Keep (informational) |
| `process_model_id` | Process model / product variant (WF_101..1107) | Variant classifier | Yes | **Keep** (variant_col) |
| `case` | Workpiece ID (e.g., WF_104_20) | Case identifier | Yes | **Keep** (case_col) |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity type | Yes | **Keep** (activity_col) |
| `requested_service_url` | REST API call URL with query params | Redundant (params parsed) | No | Keep (informational) |
| `org:resource` | Resource name (e.g., vgr_1, hbw_2, mm_1) | Resource executor | Yes | **Keep** (resource_col) |
| `planned_operation_time` | Planned duration (e.g., 0 days 00:00:46) | Reference duration | Low | **Keep** (reference) |
| `parameters` | String-dict of activity parameters | Source for parsed cols | Yes | **Dropped** (parsed below) |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | Keep (informational) |
| `SubProcessID` | UUID sub-process identifier | Redundant | No | Keep (informational) |
| `current_task` | Human-readable task description | Redundant | No | Keep (informational) |
| `response_status_code` | HTTP status: 200 (OK), 401 (auth), 418 (precondition) | Failure detail | Yes | **Keep** |
| `complete_service_time` | Full scheduled-to-complete duration | Queueing + service time | No | Keep (informational) |
| `human_workstation_green_button_pressed` | Binary button press indicator | Out of scope | No | **Dropped** |
| `unsatisfied_condition_description` | Precondition failure details | Failure diagnostics | No | Keep (informational) |

### Parsed Parameter Columns (from `parameters`)

| New Column | Source Parameter | Meaning | Sim-Relevant |
|---|---|---|---|
| `start_position` | `parameter_start_position` | Starting position for transport/machining | Yes |
| `end_position` | `parameter_end_position` | Ending position for transport/machining | Yes |
| `quantity` | `parameter_quantity` | Number of workpieces/operations | Yes |
| `workpiece_size` | `parameter_burn_workpiece_size` | Workpiece size for burn operations | Yes |
| `workpiece_thickness` | `parameter_burn_workpiece_thickness` | Workpiece thickness (thin/thick) | Yes |
| `hbw_slot` | `parameter_hbw_slot` | High-bay warehouse slot | No |
| `use_nfc` | `parameter_use_nfc` | NFC usage flag | No |
| `temper_intensity` | `parameter_temper_intensity` | Tempering intensity level | No |
| `sorting_machine_ejection_position` | `parameter_sorting_machine_ejection_position` | Ejection position on sorter | No |

---

## 3. Log Schema

The log follows a **lifecycle layout** with three transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| `case_col` | `case` | Workpiece ID (e.g., WF_104_20) |
| `activity_col` | `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) |
| `resource_col` | `org:resource` | Resource name (e.g., vgr_1) |
| `start_col` | `time:timestamp` | Event timestamp (used for all transitions) |
| `end_col` | *(not set)* | Derived from `operation_end_time` on start rows |
| `variant_col` | `process_model_id` | Product variant (e.g., WF_101) |
| `lifecycle_col` | `lifecycle:transition` | Transition type |
| `instance_col` | `event_id` | Links 3 rows per activity instance |
| `enabled_value` | `scheduled` | Queue entry / request time |
| `start_value` | `start` | Service start time |
| `complete_value` | `complete` | Service completion time |
| `state_col` | `lifecycle:state` | Outcome: success/failure |
| `success_values` | `["success"]` | — |
| `failure_values` | `["failure"]` | — |

### Schema Validation

- **192 activity instances** confirmed (each with exactly 3 lifecycle rows)
- **100% enabled observed**: all instances have a `scheduled` row
- **184 success, 8 failure** outcomes
- **Waiting times observable**: `scheduled` → `start` gap available for all instances
- **Actual duration**: computed from `operation_end_time` minus `time:timestamp` on `start` rows only (not `complete_service_time`, which includes queueing delay)

### Sample Instances

| Case | Variant | Activity | Resource | Enabled (s) | Start (s) | End (s) | State |
|---|---|---|---|---|---|---|---|
| WF_101_30 | WF_101 | /hbw/unload | hbw_2 | 0.00 | 3.52 | 57.08 | success |
| WF_101_30 | WF_101 | /vgr/pick_up_and_transport | vgr_2 | 57.09 | 59.51 | 105.87 | success |
| WF_101_30 | WF_101 | /hbw/store_empty_bucket | hbw_2 | 105.92 | 108.43 | 150.40 | success |
| WF_101_30 | WF_101 | /vgr/pick_up_and_transport | vgr_1 | 105.90 | 112.32 | 159.75 | success |
| WF_102_31 | WF_102 | /hbw/unload | hbw_2 | 0.91 | 151.79 | 191.61 | success |

---

## 4. Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (42/576 non-null), out of simulation scope |
| `parameters` | Parsed into individual columns; original string-dict dropped |

---

## 5. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | `human_workstation_green_button_pressed`, `parameters` |
| Columns added | `start_position`, `end_position`, `quantity`, `workpiece_size`, `workpiece_thickness`, `hbw_slot`, `use_nfc`, `temper_intensity`, `sorting_machine_ejection_position` |
| Rows dropped | 0 (no row removal) |
| Duplicates removed | 0 (no duplicates in source) |
| Output | `eventlog_cleaned.parquet` (576 rows × 27 columns) |

---

## 6. Remaining Ambiguities

1. **`operation_end_time` vs actual duration**: Per context, actual service duration = `operation_end_time` − `time:timestamp` on `start` rows only. The `complete_service_time` column measures the full scheduled-to-complete span (includes queueing) and is retained for reference only.
2. **`case:concept:name` duplicates `case`**: Both columns contain identical workpiece IDs. `case` is used as the canonical case column.
3. **Failure diagnostics**: 8 failures map to `response_status_code` values of 401 (1 occurrence, auth error) and 418 (7 occurrences, precondition failed). The `unsatisfied_condition_description` column provides detail on which preconditions failed.
4. **`planned_operation_time`**: Retained as reference but superseded by actual durations computed from start-transition events.
