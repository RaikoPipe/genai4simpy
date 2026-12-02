# Column Mapping Report

## Dataset Summary
- **Source**: Manufacturing event log (Fischertechnik Lab A)
- **Rows**: 576
- **Columns**: 20 (original) → 28 (cleaned, with parsed parameters)
- **Activity Instances**: 192 (each with 3 lifecycle transitions: scheduled, start, complete)
- **Cases**: 18 workpieces (WF_101 through WF_1107)
- **Activities**: 20 distinct activity types
- **Resources**: 15 distinct resources
- **Time Span**: 2021-07-06 15:08:27 to 2021-07-06 16:01:51 UTC (~53 minutes)
- **Outcomes**: 184 success, 8 failure

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|------------------|-----------------|--------------|--------|
| `time:timestamp` | Event timestamp | Lifecycle event time | Yes | Retained (start_col) |
| `operation_end_time` | Planned operation completion time | Service end time | Yes | Retained (end_col) |
| `lifecycle:transition` | Lifecycle state (scheduled/start/complete) | Lifecycle transition | Yes | Retained (lifecycle_col) |
| `lifecycle:state` | Outcome state (assigned/inProgress/success/failure) | Activity outcome | Yes | Retained (state_col) |
| `event_id` | Event identifier within activity instance | Event identifier | No | Retained for reference |
| `identifier:id` | Activity instance ID (links lifecycle rows) | Instance identifier | Yes | Retained (instance_col) |
| `process_model_id` | Process model/workflow variant (WF_101, etc.) | Product variant | Yes | Retained (variant_col) |
| `case` | Case/workpiece ID (e.g., WF_101_30) | Case identifier | Yes | Retained (case_col) |
| `concept:name` | Activity name (e.g., /vgr/pick_up_and_transport) | Activity type | Yes | Retained (activity_col) |
| `requested_service_url` | Full service request URL with parameters | Service request | No | Retained for reference |
| `org:resource` | Resource name (e.g., vgr_1, hbw_2) | Resource identifier | Yes | Retained (resource_col) |
| `planned_operation_time` | Planned duration for activity | Planned duration | Yes (low priority) | Retained for reference |
| `parameters` | String-encoded parameter dict | Activity parameters | Yes | Parsed into separate columns |
| `case:concept:name` | Case name (duplicate of `case`) | Case identifier | No | Retained for reference |
| `SubProcessID` | Sub-process UUID | Sub-process identifier | No | Retained for reference |
| `current_task` | Human-readable task description | Task description | No | Retained for reference |
| `response_status_code` | HTTP response code (200/401/418) | Failure type detail | Yes | Retained |
| `complete_service_time` | Full scheduled-to-complete duration | Total service time | No | Retained for reference |
| `human_workstation_green_button_pressed` | Green button press indicator | Human interaction | No | **Dropped** (sparse, out of scope) |
| `unsatisfied_condition_description` | Precondition failure details | Failure diagnosis | No | Retained for reference |

### Parsed Parameter Columns (from `parameters`)

| Column | Business Meaning | Simulation Role | Sim-Relevant | Non-null |
|--------|------------------|-----------------|--------------|----------|
| `start_position` | Starting position for transport | Transport origin | Yes | 342 |
| `end_position` | Ending position for transport | Transport destination | Yes | 342 |
| `quantity` | Number of items to process | Batch quantity | Yes | 33 |
| `workpiece_size` | Workpiece size for burning/milling | Process parameter | Yes | 57 |
| `workpiece_thickness` | Workpiece thickness for burning | Process parameter | Yes | 39 |
| `hbw_slot` | High Bay Warehouse slot | Storage location | Yes | 138 |
| `use_nfc` | NFC usage flag | Process parameter | Yes | 156 |
| `temper_intensity` | Tempering intensity level | Process parameter | Yes | 15 |
| `sorting_machine_ejection_position` | Sorting machine ejection position | Process parameter | Yes | 18 |

## Log Schema

**Layout**: Lifecycle (one row per lifecycle transition)

| Schema Field | Column | Value |
|--------------|--------|-------|
| `case_col` | `case` | Case/workpiece ID |
| `activity_col` | `concept:name` | Activity type name |
| `resource_col` | `org:resource` | Resource name |
| `start_col` | `time:timestamp` | Event timestamp |
| `end_col` | `operation_end_time` | Planned operation completion time |
| `variant_col` | `process_model_id` | Process model/workflow variant |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle transition value |
| `instance_col` | `identifier:id` | Activity instance ID |
| `enabled_value` | `scheduled` | Queue entry / request |
| `start_value` | `start` | Service start |
| `complete_value` | `complete` | Activity completion |
| `state_col` | `lifecycle:state` | Outcome state |
| `success_values` | `["success"]` | Success outcomes |
| `failure_values` | `["failure"]` | Failure outcomes |

### Schema Validation
- **Instances**: 192 activity instances
- **Cases**: 18 workpieces
- **Activities**: 20 distinct types
- **Resources**: 15 distinct resources
- **Enabled observed**: 100% (all instances have scheduled transition)
- **End missing**: 0%
- **Outcomes**: 184 success, 8 failure

### Duration Calculation
- **Actual duration**: Computed from `operation_end_time` − `time:timestamp` where `lifecycle:transition` = 'start'
- **Note**: `complete_service_time` measures the full scheduled-to-complete span (includes queueing delay), not service time. Do not use for actual duration.

## Excluded Columns
- `human_workstation_green_button_pressed`: Dropped — sparse (only 42 non-null values), out of scope for simulation.

## Cleaning Summary
- **Rows removed**: 0 (no row/duplicate removal)
- **Columns dropped**: 1 (`human_workstation_green_button_pressed`)
- **Columns added**: 9 (parsed from `parameters` string-dict)
- **Final columns**: 28

## Remaining Ambiguities
- `operation_end_time` is used as `end_col` in the log schema. Per the data semantics context, actual duration should be computed from `operation_end_time` − `time:timestamp` where lifecycle transition is 'start'. This column represents the planned operation completion time, not the actual completion time.
- `planned_operation_time` is retained for reference but has low simulation priority.
- `complete_service_time` measures the full scheduled-to-complete span including queueing delay; it is not used for actual service time calculations.
- `response_status_code` provides failure-type detail (401 auth, 418 precondition) beyond `lifecycle:state`.
