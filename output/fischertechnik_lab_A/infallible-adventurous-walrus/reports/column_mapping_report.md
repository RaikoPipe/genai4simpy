# Column Mapping Report

## Dataset Summary
- **Source**: Manufacturing event log (Fischertechnik Lab A)
- **Rows**: 576 (192 activity instances × 3 lifecycle transitions each)
- **Columns**: 28 (19 original + 9 parsed from parameters)
- **Time span**: 2021-07-06 15:08:27 to 15:53:11 UTC (~55 minutes)
- **Cases**: 18 workpieces (WF_101_30 through WF_1107_16)
- **Activities**: 20 distinct activity types
- **Resources**: 15 physical resources (vgr_1/2, hbw_1/2, mm_1/2, hw_1, ov_1/2, sm_1/2, wt_1, pm_1, dm_2)
- **Outcomes**: 184 success, 8 failure

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|--------|---------|----------------|--------------|--------|
| `time:timestamp` | Event timestamp | Timestamp for each lifecycle transition | Yes | Keep (start_col) |
| `operation_end_time` | Operation completion time | Service end timestamp | Yes | Keep (end_col) |
| `lifecycle:transition` | Lifecycle state (scheduled/start/complete) | Lifecycle transition indicator | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | Outcome state (success/failure/assigned/inProgress) | Activity outcome | Yes | Keep (state_col) |
| `event_id` | Event identifier (192 unique, 3 per instance) | Links lifecycle rows | No | Keep (reference) |
| `identifier:id` | Activity instance ID (192 unique, 3 per instance) | Links lifecycle rows of one instance | Yes | Keep (instance_col) |
| `process_model_id` | Process model/workflow variant (WF_101-WF_1107) | Product variant | Yes | Keep (variant_col) |
| `case` | Case/workpiece ID (18 unique) | Case identifier | Yes | Keep (case_col) |
| `concept:name` | Activity name (20 unique) | Activity type | Yes | Keep (activity_col) |
| `requested_service_url` | Full service request URL with parameters | Contains routing info | No | Keep (reference) |
| `org:resource` | Executing resource (15 unique) | Resource identifier | Yes | Keep (resource_col) |
| `planned_operation_time` | Planned duration (string format) | Reference duration | Low | Keep (reference) |
| `parameters` | String-dict of activity parameters | Source for parsed columns | No | Keep (source) |
| `case:concept:name` | Duplicate of case column | Redundant | No | Keep (reference) |
| `SubProcessID` | Subprocess UUID (191 unique, 385 missing) | Subprocess tracking | No | Keep (reference) |
| `current_task` | Human-readable task description (59 unique, 390 missing) | Task description | No | Keep (reference) |
| `response_status_code` | HTTP status (200/401/418) | Failure type detail | Yes | Keep |
| `complete_service_time` | Full scheduled-to-complete duration | Queueing + service time | No | Keep (reference) |
| `unsatisfied_condition_description` | Failure condition details (6 unique, 552 missing) | Failure diagnostics | No | Keep (reference) |
| `start_position` | Parsed: start position from parameters | Routing parameter | Yes | Added |
| `end_position` | Parsed: end position from parameters | Routing parameter | Yes | Added |
| `quantity` | Parsed: quantity from parameters | Batch size | Yes | Added |
| `workpiece_size` | Parsed: workpiece size from parameters | Workpiece attribute | Yes | Added |
| `workpiece_thickness` | Parsed: workpiece thickness from parameters | Workpiece attribute | Yes | Added |
| `hbw_slot` | Parsed: high-bay warehouse slot | Storage location | Yes | Added |
| `use_nfc` | Parsed: NFC usage flag | Process parameter | Yes | Added |
| `temper_intensity` | Parsed: tempering intensity | Process parameter | Yes | Added |
| `sorting_machine_ejection_position` | Parsed: sorting machine ejection position | Routing parameter | Yes | Added |

## Log Schema

**Layout**: Lifecycle (one row per lifecycle transition)

| Schema Element | Column | Value |
|----------------|--------|-------|
| Case ID | `case` | - |
| Activity | `concept:name` | - |
| Resource | `org:resource` | - |
| Variant | `process_model_id` | - |
| Lifecycle Column | `lifecycle:transition` | - |
| Instance Column | `identifier:id` | - |
| Start Timestamp | `time:timestamp` | - |
| End Timestamp | `operation_end_time` | - |
| Enabled Value | `scheduled` | Queue entry / request |
| Start Value | `start` | Service start |
| Complete Value | `complete` | Service completion |
| State Column | `lifecycle:state` | - |
| Success Values | `success` | - |
| Failure Values | `failure` | - |

**Schema Validation**:
- 192 activity instances identified
- 100% of instances have enabled (scheduled) timestamp
- 0 missing end timestamps
- 184 success, 8 failure outcomes
- Waiting times observable (enabled → start)

## Excluded Columns
- `human_workstation_green_button_pressed`: Sparse (only 42 non-null values), out of scope for simulation

## Cleaning Summary
- **Rows removed**: 0 (no duplicate or missing key value removal)
- **Columns dropped**: 1 (`human_workstation_green_button_pressed`)
- **Columns added**: 9 (parsed from `parameters` string-dict)
- **Output**: `eventlog_cleaned.parquet` (576 rows × 28 columns)

## Remaining Ambiguities
- `complete_service_time` measures full scheduled-to-complete span (includes queueing delay), not pure service time. Actual service duration should be computed from `operation_end_time` − `time:timestamp` (start transition only).
- `planned_operation_time` retained for reference but superseded by actual complete service time.
- `response_status_code` provides additional failure-type detail (401 auth, 418 precondition) beyond `lifecycle:state`.
- Parameters parsed into separate columns; original `parameters` column retained as source.
