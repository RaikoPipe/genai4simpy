# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows | 576 (192 activity instances × 3 lifecycle transitions each) |
| Columns (raw) | 20 |
| Columns (cleaned) | 28 (19 original minus 1 dropped, plus 9 parsed from `parameters`) |
| Time span | 2021-07-06 15:08:27 to 2021-07-06 15:62:51 (~3183 s) |
| Cases | 18 |
| Activity instances | 192 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 (`process_model_id`) |
| Outcomes | 184 success, 8 failure |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | **Keep** (start_col) |
| `operation_end_time` | Operation completion timestamp | Service end time | Yes | **Keep** (end_col) |
| `lifecycle:transition` | Transition: scheduled/start/complete | Lifecycle state | Yes | **Keep** (lifecycle_col) |
| `lifecycle:state` | State: assigned/inProgress/success/failure | Outcome indicator | Yes | **Keep** (state_col) |
| `event_id` | Event identifier (3 per instance) | Event grouping | No | Retain (reference) |
| `identifier:id` | Activity instance ID (e.g., a_32104) | Instance linking | Yes | **Keep** (instance_col) |
| `process_model_id` | Product variant (WF_101..WF_1107) | Variant | Yes | **Keep** (variant_col) |
| `case` | Case ID (e.g., WF_101_30) | Case/workpiece ID | Yes | **Keep** (case_col) |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity | Yes | **Keep** (activity_col) |
| `requested_service_url` | Full REST service URL with query params | Service request detail | No | Retain (reference) |
| `org:resource` | Resource executing activity (e.g., vgr_1) | Resource | Yes | **Keep** (resource_col) |
| `planned_operation_time` | Planned duration (e.g., 0 days 00:00:46) | Planned duration | Low priority | **Keep** (reference) |
| `parameters` | String-dict of activity parameters | Parameter container | No | **Dropped** (parsed into columns) |
| `case:concept:name` | Case name (duplicate of `case`) | Redundant | No | Retain (reference) |
| `SubProcessID` | UUID sub-process identifier | Sub-process grouping | No | Retain (reference) |
| `current_task` | Human-readable task description | Activity description | No | Retain (reference) |
| `response_status_code` | HTTP status: 200/401/418 | Failure-type detail | Yes | **Keep** |
| `complete_service_time` | Scheduled-to-complete duration string | Full span (includes queueing) | No | Retain (reference, not service time) |
| `human_workstation_green_button_pressed` | Binary green button flag | Manual trigger | No | **Dropped** (sparse, out of scope) |
| `unsatisfied_condition_description` | JSON of failed preconditions | Failure diagnostics | No | Retain (reference) |

### Parsed Parameter Columns (from `parameters`)

| Parsed Column | Source Key | Non-null Count | Simulation Role |
|---|---|---|---|
| `start_position` | `parameter_start_position` | 342 | Transport origin |
| `end_position` | `parameter_end_position` | 342 | Transport destination |
| `quantity` | `parameter_quantity` | 33 | Batch quantity |
| `burn_workpiece_size` | `parameter_burn_workpiece_size` | 57 | Workpiece size for burning |
| `burn_workpiece_thickness` | `parameter_burn_workpiece_thickness` | 39 | Workpiece thickness |
| `hbw_slot` | `parameter_hbw_slot` | 138 | High-bay warehouse slot |
| `use_nfc` | `parameter_use_nfc` | 156 | NFC usage flag |
| `temper_intensity` | `parameter_temper_intensity` | 15 | Tempering intensity |
| `sorting_machine_ejection_position` | `parameter_sorting_machine_ejection_position` | 18 | Ejection position |

## Log Schema

**Layout:** Lifecycle (one row per transition; 3 transitions per activity instance)

| Schema Field | Column | Value |
|---|---|---|
| case_col | `case` | — |
| activity_col | `concept:name` | — |
| resource_col | `org:resource` | — |
| variant_col | `process_model_id` | — |
| start_col | `time:timestamp` | — |
| end_col | `operation_end_time` | — |
| lifecycle_col | `lifecycle:transition` | — |
| instance_col | `identifier:id` | — |
| enabled_value | — | `scheduled` |
| start_value | — | `start` |
| complete_value | — | `complete` |
| state_col | `lifecycle:state` | — |
| success_values | — | `["success"]` |
| failure_values | — | `["failure"]` |

### Duration Computation

- **Actual service duration** = `operation_end_time` − `time:timestamp` where `lifecycle:transition` = `'start'`.
- **Do NOT use** `complete_service_time` — it measures the full scheduled-to-complete span including queueing delay, not pure service time.

## Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (42/576 non-null), out of scope for simulation |
| `parameters` | Dropped after parsing into individual columns |

## Cleaning Summary

- **Rows removed:** 0 (no row/duplicate removal per instructions)
- **Columns dropped:** 1 (`human_workstation_green_button_pressed`)
- **Columns parsed:** `parameters` → 9 individual columns
- **Output:** `work_files/eventlog_cleaned.parquet` (576 rows, 28 columns)

## Remaining Ambiguities

1. `complete_service_time` is retained for reference but should not be used as service duration.
2. `response_status_code` has 384 missing values (only present on `complete` transitions); 401 and 418 codes correlate with the 8 failures.
3. `SubProcessID` has 385 missing values and 191 unique UUIDs — its exact simulation role is unclear but it may link related subprocesses.
4. `case:concept:name` is a duplicate of `case`; retained for reference only.
