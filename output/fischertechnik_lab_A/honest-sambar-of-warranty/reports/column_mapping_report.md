# Column Mapping Report — Fischertechnik Lab A

## Dataset Summary

| Attribute | Value |
|-----------|-------|
| Source file | `eventlog.parquet` |
| Rows | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 28 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 → 15:61:51 (~53 min) |
| Success rate | 184/192 (95.8%) |
| Layout | Lifecycle (scheduled → start → complete) |

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Keep (start_col) |
| `operation_end_time` | Planned/expected operation end time | Reference timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition column | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | Outcome state: assigned/inProgress/success/failure | Outcome indicator | Yes | Keep (state_col) |
| `event_id` | Activity instance ID (3 rows per instance) | Instance linking column | Yes | Keep (instance_col) |
| `identifier:id` | Unique activity identifier (a_XXXXX) | Alternative instance ID | No | Keep (reference) |
| `process_model_id` | Product variant/workflow type (WF_101..WF_1107) | Variant column | Yes | Keep (variant_col) |
| `case` | Workpiece ID (e.g., WF_101_30) | Case/column for workpiece | Yes | Keep (case_col) |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity column | Yes | Keep (activity_col) |
| `requested_service_url` | REST API URL with resource and parameters | Raw service request | No | Keep (reference) |
| `org:resource` | Executing resource (e.g., vgr_1, hbw_2) | Resource column | Yes | Keep (resource_col) |
| `planned_operation_time` | Planned duration (e.g., "0 days 00:00:46") | Planned service time | Yes (low priority) | Keep |
| `parameters` | String-encoded dict with operation parameters | Operation parameters | Yes | Keep (parse into sub-columns) |
| `case:concept:name` | Duplicate of `case` column | Redundant case ID | No | Keep (reference) |
| `SubProcessID` | UUID sub-process identifier | Sub-process grouping | No | Keep (reference) |
| `current_task` | Human-readable task description | Task description | No | Keep (reference) |
| `response_status_code` | HTTP status: 200 (success), 401 (auth), 418 (precondition) | Failure-type detail | Yes | Keep |
| `complete_service_time` | Full scheduled-to-complete duration | Total cycle time (includes queueing) | No | Keep (reference) |
| `human_workstation_green_button_pressed` | Binary flag for green button press | Manual intervention flag | No | **Dropped** |
| `start_position` | Parsed from parameters: start position for transport operations | Transport origin | Yes | Added (parsed) |
| `end_position` | Parsed from parameters: end position for transport operations | Transport destination | Yes | Added (parsed) |
| `quantity` | Parsed from parameters: quantity of items | Quantity | Yes | Added (parsed) |
| `workpiece_size` | Parsed from parameters: burn workpiece size | Workpiece dimension | Yes | Added (parsed) |
| `hbw_slot` | Parsed from parameters: high bay warehouse slot | Resource slot | Yes | Added (parsed) |
| `use_nfc` | Parsed from parameters: NFC usage flag | NFC flag | Yes | Added (parsed) |
| `burn_workpiece_thickness` | Parsed from parameters: burn workpiece thickness | Workpiece dimension | Yes | Added (parsed) |
| `temper_intensity` | Parsed from parameters: temper intensity | Process parameter | Yes | Added (parsed) |
| `sorting_machine_ejection_position` | Parsed from parameters: sorting machine ejection position | Sorting parameter | Yes | Added (parsed) |
| `unsatisfied_condition_description` | String-encoded dict of failed preconditions | Failure diagnostics | No | Keep (reference) |

---

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Field | Column | Value |
|-------------|--------|-------|
| `case_col` | `case` | — |
| `activity_col` | `concept:name` | — |
| `resource_col` | `org:resource` | — |
| `variant_col` | `process_model_id` | — |
| `lifecycle_col` | `lifecycle:transition` | — |
| `instance_col` | `event_id` | — |
| `start_col` | `time:timestamp` | — |
| `end_col` | *(not set)* | Derived from complete row's `time:timestamp` |
| `enabled_value` | — | `scheduled` |
| `start_value` | — | `start` |
| `complete_value` | — | `complete` |
| `state_col` | `lifecycle:state` | — |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Schema Validation

- **Instances**: 192 activity instances (each with 3 lifecycle transitions = 576 rows)
- **Enabled observed**: 100% (all instances have a `scheduled` transition)
- **Waiting times observable**: Yes (enabled time mapped from `scheduled` rows)
- **Service times**: Computed from `start` → `complete` transitions
- **Waiting times**: Computed from `scheduled` → `start` transitions
- **State mapping**: `success` (184) and `failure` (8) from `lifecycle:state` on `complete` rows

### Sample Instances

| Case | Variant | Activity | Resource | Enabled (s) | Start (s) | End (s) | State |
|------|---------|----------|----------|-------------|-----------|---------|-------|
| WF_101_30 | WF_101 | /hbw/unload | hbw_2 | 0.0 | 3.52 | 57.08 | success |
| WF_101_30 | WF_101 | /vgr/pick_up_and_transport | vgr_2 | 57.09 | 59.51 | 105.87 | success |
| WF_101_30 | WF_101 | /hbw/store_empty_bucket | hbw_2 | 105.92 | 108.43 | 150.40 | success |
| WF_101_30 | WF_101 | /vgr/pick_up_and_transport | vgr_1 | 105.90 | 112.32 | 159.75 | success |
| WF_102_31 | WF_102 | /hbw/unload | hbw_2 | 0.91 | 151.79 | 191.61 | success |

---

## Excluded Columns

| Column | Reason |
|--------|--------|
| `human_workstation_green_button_pressed` | Sparse (42 non-null of 576), out of scope for simulation |

---

## Cleaning Summary

| Operation | Detail |
|-----------|--------|
| Columns dropped | 1 (`human_workstation_green_button_pressed`) |
| Rows removed | 0 |
| Duplicates removed | 0 |
| Parameters parsed | `parameters` string-dict expanded into 9 sub-columns: `start_position`, `end_position`, `quantity`, `workpiece_size`, `hbw_slot`, `use_nfc`, `burn_workpiece_thickness`, `temper_intensity`, `sorting_machine_ejection_position` |
| Output | `eventlog_cleaned.parquet` (576 rows × 28 columns) |

---

## Remaining Ambiguities

1. **`operation_end_time`**: This column has 575 unique values across 576 rows. Its relationship to `time:timestamp` on `start` transitions needs clarification — it may represent a planned end time rather than actual.
2. **`parameters` column**: Contains string-encoded Python dicts with varying keys (`parameter_start_position`, `parameter_end_position`, `parameter_quantity`, `parameter_hbw_slot`, `parameter_use_nfc`, `parameter_burn_workpiece_size`, `parameter_burn_workpiece_thickness`, `parameter_temper_intensity`, `parameter_sorting_machine_ejection_position`). These should be parsed into separate columns for simulation use.
3. **`complete_service_time`**: Measures the full scheduled-to-complete span (includes queueing delay). Per instructions, actual service duration should be computed from `start` → `complete` transitions only. This column is retained for reference.
4. **`case:concept:name`**: Identical to `case` column — redundant but retained for reference.
5. **`response_status_code`**: Only populated on `complete` rows (192 non-null). Values: 200 (success), 401 (auth failure), 418 (precondition failure). Provides more granular failure info than `lifecycle:state`.
