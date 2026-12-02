# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Shape | 576 rows × 20 columns (19 after cleaning) |
| Activity instances | 192 (3 lifecycle transitions each) |
| Cases | 18 |
| Activities | 20 |
| Resources | 15 |
| Time span | 2021-07-06 15:08:27 → 16:01:31 (~3183 s) |
| Outcomes | 184 success, 8 failure |
| Missing values | 2629 total (22.8%) |
| Duplicate rows | 0 |

## Column Mapping

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Keep (start_col) |
| `operation_end_time` | Pre-computed operation end time | Reference timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition indicator | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome state | Yes | Keep (state_col) |
| `event_id` | Activity instance ID (192 unique, 3 rows each) | Links lifecycle rows of one instance | Yes | Keep (instance_col) |
| `identifier:id` | Alternative activity instance ID | Redundant with event_id | No | Keep (reference) |
| `process_model_id` | Process model / product variant (WF_101–WF_1107) | Variant classifier | Yes | Keep (variant_col) |
| `case` | Case ID (e.g., WF_101_30) | Case/workpiece identifier | Yes | Keep (case_col) |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity identifier | Yes | Keep (activity_col) |
| `requested_service_url` | REST API URL with resource and parameters | Raw service request | No | Keep (reference) |
| `org:resource` | Resource name (e.g., vgr_1, hbw_2) | Resource identifier | Yes | Keep (resource_col) |
| `planned_operation_time` | Planned duration (e.g., "0 days 00:00:46") | Reference duration | Low | Keep (reference) |
| `parameters` | String-dict with operation parameters | Operational parameters | Yes | Parse into columns |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | Keep (reference) |
| `SubProcessID` | UUID subprocess identifier (385 missing) | Subprocess tracking | No | Keep (reference) |
| `current_task` | Human-readable task description (390 missing) | Task description | No | Keep (reference) |
| `response_status_code` | HTTP status: 200/401/418 (384 missing) | Failure type detail | Yes | Keep |
| `complete_service_time` | Full scheduled-to-complete duration (384 missing) | Includes queueing delay | No | Keep (reference) |
| `human_workstation_green_button_pressed` | Binary button press (534 missing) | Out of scope | No | **Dropped** |
| `unsatisfied_condition_description` | Precondition failure details (552 missing) | Failure diagnostics | No | Keep (reference) |

## Log Schema

**Layout**: Lifecycle (one activity instance spans 3 rows: scheduled → start → complete)

| Schema Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| start_col | `time:timestamp` |
| end_col | None (derived from complete row's start_col) |
| variant_col | `process_model_id` |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `event_id` |
| enabled_value | `scheduled` |
| start_value | `start` |
| complete_value | `complete` |
| state_col | `lifecycle:state` |
| success_values | [`success`] |
| failure_values | [`failure`] |

**Schema validation**: 192 instances, 18 cases, 20 activities, 15 resources. All enabled times observed (100%).

## Parameters Parsing

The `parameters` column contains a Python string-dict with children tuples. Extract into separate columns:

| Source Key | Output Column | Example Values |
|---|---|---|
| `parameter_start_position` | `start_position` | `mm_1_initial_pos`, `dm_2_sink_pos` |
| `parameter_end_position` | `end_position` | `sm_1_lb_1_pos`, `hw_1_pos` |
| `parameter_quantity` | `quantity` | `4`, `6`, `8`, `10` |
| `parameter_burn_workpiece_size` | `workpiece_size` | `30`, `40`, `50`, `60`, `regular`, `middle`, `large`, `maxi` |

Additional parameter keys (not extracted as primary columns):
- `parameter_burn_workpiece_thickness`: `thin`, `thick`
- `parameter_hbw_slot`: `hbw_1_automatic_pos`, `hbw_2_automatic_pos`
- `parameter_use_nfc`: `true`, `false`
- `parameter_temper_intensity`: `ov_1_temper_high`
- `parameter_sorting_machine_ejection_position`: `1.0`, `2.0`, `3.0`

## Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | `human_workstation_green_button_pressed` (sparse, out of scope) |
| Rows removed | 0 (no row removal) |
| Duplicates removed | 0 (no duplicates detected) |
| Output | `eventlog_cleaned.parquet` (576 rows × 19 columns) |

## Notes on Duration Computation

- **Actual service duration**: Compute from `operation_end_time` − `time:timestamp` where `lifecycle:transition` = `'start'`. This captures pure service time.
- **Do NOT use `complete_service_time`**: It measures the full scheduled-to-complete span which includes queueing delay, not service time.
- **`planned_operation_time`**: Retained for reference; actual complete service time supersedes it.

## Remaining Ambiguities

1. `response_status_code` only present on complete transitions (384 missing on scheduled/start rows). Values: 200 (success), 401 (auth failure), 418 (precondition failure).
2. `unsatisfied_condition_description` provides detailed precondition failure info but is sparse (552 missing).
3. `SubProcessID` has 385 missing values; likely only applies to certain activity types.
4. `current_task` is human-readable but sparse (390 missing); not needed for simulation.
