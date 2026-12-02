# Column Mapping Report — Fischertechnik Lab Event Log

## 1. Dataset Summary

| Property | Value |
|----------|-------|
| Source file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows (raw) | 1,383 |
| Rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min) |
| Lifecycle layout | 3 transitions per instance (scheduled → start → complete) |
| Outcomes | 452 success, 9 failure |

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|-----------------|-----------------|--------------|--------|
| `time:timestamp` | ISO-8601 timestamp of each lifecycle transition event | Timestamp (parse to seconds from t₀) | ✅ Yes | Keep — maps to `start_col` in lifecycle schema |
| `operation_end_time` | Predicted/actual end time of the operation per transition | Auxiliary timestamp | ✅ Yes | Keep — use `start`-transition row's `operation_end_time` for actual service end |
| `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` | Lifecycle column | ✅ Yes | Keep — defines lifecycle layout |
| `lifecycle:state` | State per transition: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome/state column | ✅ Yes | Keep — success/failure indicator |
| `identifier:id` | Unique activity instance ID (e.g., `a_13068`) | Instance identifier | ✅ Yes | Keep — links lifecycle rows of one activity instance |
| `process_model_id` | Product variant / workflow type (e.g., `WF_101`) | Variant column | ✅ Yes | Keep — distinguishes 9 product variants |
| `case` | Workpiece ID (e.g., `WF_104_8`) | Case column | ✅ Yes | Keep — groups activity instances by workpiece |
| `concept:name` | Activity name with resource prefix (e.g., `/vgr/pick_up_and_transport`) | Activity column | ✅ Yes | Keep — 20 distinct activities |
| `org:resource` | Executing resource (e.g., `vgr_1`, `mm_2`, `hbw_1`) | Resource column | ✅ Yes | Keep — 15 distinct resources |
| `planned_operation_time` | Planned duration as string (e.g., `0 days 00:00:47`) | Planned duration (parse to seconds) | ✅ Yes | Keep — 22 distinct planned durations |
| `complete_service_time` | Full response time from scheduled to complete (e.g., `0:00:57.015523`) | Total cycle time (queue + service) | ✅ Yes | Keep — only on `complete` rows (66.7% missing on others) |

## 3. Excluded Columns

| Column | Reason for Exclusion |
|--------|---------------------|
| `event_id` | Redundant integer ID; 1:1 mapping with `identifier:id` |
| `case:concept:name` | Identical to `case` column |
| `requested_service_url` | Full REST URL; resource already captured in `org:resource` |
| `parameters` | Complex JSON strings with position/slot details; not directly simulation-relevant |
| `SubProcessID` | 66.8% missing; UUIDs with no simulation meaning |
| `current_task` | 67.8% missing; natural language descriptions |
| `response_status_code` | 66.7% missing; redundant with `lifecycle:state` (200→success, 418/401→failure) |
| `human_workstation_green_button_pressed` | 93.7% missing; only relevant for human review activities |
| `unsatisfied_condition_description` | 98.0% missing; error diagnostics not needed for simulation |

## 4. Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Parameter | Value |
|-----------------|-------|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` |
| `end_col` | *(derived)* — use `operation_end_time` from the `start` transition row |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Lifecycle Transition Details

| Transition | `lifecycle:state` | `time:timestamp` meaning | `operation_end_time` meaning |
|------------|-------------------|-------------------------|------------------------------|
| `scheduled` | `assigned` | Queue entry / request time | Predicted end time at scheduling |
| `start` | `inProgress` | Service start time | **Actual service end time** (use for duration) |
| `complete` | `success` / `failure` | Completion notification time | Same as `time:timestamp` |

### Duration Computation

- **Actual service duration**: `operation_end_time` (from `start` row) − `time:timestamp` (from `start` row)
- **Queue waiting time**: `time:timestamp` (from `start` row) − `time:timestamp` (from `scheduled` row)
- **Complete service time**: `complete_service_time` column (from `complete` row) — includes queue + service

## 5. Cleaning Summary

- **Rows removed**: 0 (no missing values in key schema columns)
- **Columns removed**: 9 (non-simulation-relevant or redundant)
- **Duplicates**: 0 (no duplicate rows in raw data)
- **Failure entries preserved**: 9 (reflect real factory behavior)

## 6. Remaining Ambiguities and Assumptions

1. **`operation_end_time` on `scheduled` rows**: Contains a predicted end time at scheduling time. This is NOT the actual end time; the actual end time is on the `start` row. Assumption: use `start` row's `operation_end_time` for actual duration computation.

2. **`operation_end_time` on `complete` rows**: Equals `time:timestamp` on the complete row. Not useful for duration.

3. **`complete_service_time`**: Only populated on `complete` rows (66.7% missing). Represents total time from `scheduled` to `complete` (queue + service). Format: `H:MM:SS.ffffff`.

4. **`planned_operation_time`**: Format `0 days HH:MM:SS`. Parse to seconds for planned duration. 22 distinct values across 20 activities.

5. **`case` column**: Format `WF_XXX_N` where `WF_XXX` is the process model and `N` is the instance number. 38 unique workpieces across 9 variants.

6. **`concept:name`**: Format `/resource_prefix/activity_name`. The prefix (e.g., `/vgr/`, `/mm/`) indicates the resource type but the actual resource is in `org:resource`.

7. **Failure handling**: 9 failures (1.95%) are preserved as-is. They appear on `complete` transitions with `lifecycle:state = "failure"`. Activities affected: `/hbw/store_empty_bucket` (2), `/wt/pick_up_and_transport` (4), `/hbw/unload` (2), `/vgr/pick_up_and_transport` (1).
