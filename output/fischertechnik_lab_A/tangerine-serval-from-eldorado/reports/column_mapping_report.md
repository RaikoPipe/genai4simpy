# Column Mapping Report — Fischertechnik Lab Manufacturing Event Log

## 1. Dataset Summary

| Attribute | Value |
|-----------|-------|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 19 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 → 15:61:51 (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failure count | 8 |

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | Keep — maps to `start_col` |
| `operation_end_time` | Planned operation completion time | Reference timestamp | Yes | Keep — used to compute actual duration from start transition |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition | Yes | Keep — maps to `lifecycle_col` |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome | Yes | Keep — maps to `state_col` |
| `event_id` | Activity instance ID (integer) | Instance identifier (alternative) | No | Keep — redundant with `identifier:id` |
| `identifier:id` | Activity instance ID (string, e.g. a_33654) | Instance identifier | Yes | Keep — maps to `instance_col` |
| `process_model_id` | Product variant / workflow type (WF_101…WF_1107) | Variant | Yes | Keep — maps to `variant_col` |
| `case` | Workpiece ID (e.g. WF_104_20) | Case identifier | Yes | Keep — maps to `case_col` |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity | Yes | Keep — maps to `activity_col` |
| `requested_service_url` | REST service URL with query params | Service endpoint | No | Keep — reference only |
| `org:resource` | Executing resource (vgr_1, hbw_2, mm_1, …) | Resource | Yes | Keep — maps to `resource_col` |
| `planned_operation_time` | Planned duration (e.g. 0 days 00:00:47) | Planned duration | Low | Keep — reference only |
| `parameters` | String-encoded dict of activity parameters | Parameter container | Yes | Keep — parse into sub-columns |
| `case:concept:name` | Duplicate of `case` column | Case identifier | No | Keep — redundant |
| `SubProcessID` | Sub-process UUID (sparse, 385 missing) | Sub-process grouping | No | Keep — reference only |
| `current_task` | Human-readable task description (sparse, 390 missing) | Task description | No | Keep — reference only |
| `response_status_code` | HTTP status: 200 (success), 401 (auth), 418 (precondition) | Failure detail | Yes | Keep — provides failure-type detail |
| `complete_service_time` | Full scheduled-to-complete duration | Total service span | No | Keep — reference only (includes queueing) |
| `unsatisfied_condition_description` | Precondition failure details (sparse, 552 missing) | Failure diagnosis | No | Keep — reference only |
| `human_workstation_green_button_pressed` | Green button press flag (sparse, 534 missing) | Manual trigger | No | **Dropped** — sparse, out of scope |

## 3. Log Schema

**Layout:** Lifecycle (one activity instance spans 3 rows: scheduled → start → complete)

| Schema Field | Column | Value |
|-------------|--------|-------|
| `case_col` | `case` | — |
| `activity_col` | `concept:name` | — |
| `resource_col` | `org:resource` | — |
| `start_col` | `time:timestamp` | — |
| `end_col` | *(derived)* | `operation_end_time` on the `start` transition row |
| `variant_col` | `process_model_id` | — |
| `lifecycle_col` | `lifecycle:transition` | — |
| `instance_col` | `identifier:id` | — |
| `enabled_value` | — | `scheduled` |
| `start_value` | — | `start` |
| `complete_value` | — | `complete` |
| `state_col` | `lifecycle:state` | — |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

**Duration computation:** Actual service duration = `operation_end_time` − `time:timestamp` where `lifecycle:transition` is `start`. Do NOT use `complete_service_time` (includes queueing delay).

**Waiting time:** Observable as `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row (same `identifier:id`).

## 4. Parsed Parameter Columns

The `parameters` column encodes a Python dict string. Parsed sub-columns:

| Parsed Column | Source Key | Non-null Count | Simulation Role |
|--------------|-----------|----------------|-----------------|
| `start_position` | `parameter_start_position` | 342 | Transport origin |
| `end_position` | `parameter_end_position` | 342 | Transport destination |
| `quantity` | `parameter_quantity` | 33 | Batch quantity |
| `workpiece_size` | `parameter_burn_workpiece_size` | 57 | Burn workpiece size |
| `burn_workpiece_thickness` | `parameter_burn_workpiece_thickness` | 39 | Burn workpiece thickness |
| `hbw_slot` | `parameter_hbw_slot` | 138 | High-bay warehouse slot |
| `use_nfc` | `parameter_use_nfc` | 156 | NFC usage flag |
| `sorting_machine_ejection_position` | `parameter_sorting_machine_ejection_position` | 18 | Sorting machine position |
| `temper_intensity` | `parameter_temper_intensity` | 15 | Tempering intensity |

## 5. Excluded Columns

| Column | Reason |
|--------|--------|
| `human_workstation_green_button_pressed` | Sparse (42/576 non-null), out of scope for simulation |

## 6. Cleaning Summary

| Operation | Detail |
|-----------|--------|
| Columns dropped | 1 (`human_workstation_green_button_pressed`) |
| Rows dropped | 0 |
| Duplicates removed | 0 |
| Output | `eventlog_cleaned.parquet` (576 rows × 19 columns) |

## 7. Remaining Ambiguities

- `case:concept:name` is identical to `case`; retained for reference but not used in schema.
- `event_id` (integer) and `identifier:id` (string) both identify activity instances; `identifier:id` is used as `instance_col`.
- `complete_service_time` measures the full scheduled-to-complete span (includes queueing); actual service duration must be computed from `operation_end_time` − `time:timestamp` on the `start` transition row.
- `SubProcessID` and `current_task` are sparse and not used in the simulation schema; retained for reference.
