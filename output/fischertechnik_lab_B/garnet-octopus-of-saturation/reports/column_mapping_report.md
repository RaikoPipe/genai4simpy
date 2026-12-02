# Column Mapping Report

## Dataset Summary
- **Source**: /beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_B/garnet-octopus-of-saturation/work_files/eventlog.parquet
- **Shape**: 1383 rows × 20 columns (raw) → 1383 rows × 11 columns (cleaned)
- **Activity Instances**: 461 (each spans 3 lifecycle transitions: scheduled → start → complete)
- **Cases**: 38 unique workpieces
- **Activities**: 20 unique activity types
- **Resources**: 15 unique resources
- **Time Span**: 2021-06-30T15:24:34 to 2021-06-30T17:03:17 (≈5944 seconds)
- **Outcomes**: 452 success, 9 failure

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|--------|---------|----------------|--------------|--------|
| time:timestamp | Event timestamp (ISO 8601) | Lifecycle transition time | Yes | Keep |
| operation_end_time | Operation completion timestamp | Service end time | Yes | Keep |
| lifecycle:transition | Transition type (scheduled/start/complete) | Lifecycle state | Yes | Keep |
| lifecycle:state | State (assigned/inProgress/success/failure) | Outcome indicator | Yes | Keep |
| event_id | Activity instance identifier | Instance key | No | Drop (replaced by identifier:id) |
| identifier:id | Activity instance ID (e.g., a_16876) | Instance key | Yes | Keep |
| process_model_id | Workflow variant (WF_101, WF_104, etc.) | Product variant | Yes | Keep |
| case | Case ID (e.g., WF_101_13) | Case/workpiece ID | Yes | Keep |
| concept:name | Activity name (e.g., /vgr/pick_up_and_transport) | Activity type | Yes | Keep |
| requested_service_url | Full HTTP service URL | N/A | No | Drop |
| org:resource | Resource name (e.g., vgr_1, hbw_2) | Resource | Yes | Keep |
| planned_operation_time | Planned duration (e.g., "0 days 00:00:47") | Planned duration | Yes | Keep (parse to seconds) |
| parameters | Activity parameters (JSON-like) | N/A | No | Drop |
| case:concept:name | Duplicate of case | N/A | No | Drop |
| SubProcessID | Sub-process UUID | N/A | No | Drop |
| current_task | Human-readable task description | N/A | No | Drop |
| response_status_code | HTTP status (200/401/418) | N/A | No | Drop |
| complete_service_time | Full response time (scheduled→complete) | Queue + service time | Yes | Keep |
| human_workstation_green_button_pressed | Binary flag for HW green button | N/A | No | Drop |
| unsatisfied_condition_description | Error descriptions for failures | N/A | No | Drop |

## Log Schema

- **Layout**: Lifecycle (one row per transition)
- **Instance Key**: event_id (links scheduled/start/complete rows)
- **Case Column**: case
- **Activity Column**: concept:name
- **Resource Column**: org:resource
- **Variant Column**: process_model_id
- **Lifecycle Column**: lifecycle:transition
  - enabled_value: "scheduled"
  - start_value: "start"
  - complete_value: "complete"
- **Timestamps**:
  - start_col: time:timestamp (parsed to seconds from t0)
  - end_col: operation_end_time (parsed to seconds from t0)
- **Outcome**:
  - state_col: lifecycle:state
  - success_values: ["success"]
  - failure_values: ["failure"]

## Excluded Columns (9)
1. event_id - replaced by identifier:id as instance key
2. SubProcessID - internal UUID, not simulation-relevant
3. current_task - redundant human-readable description
4. requested_service_url - internal HTTP routing info
5. parameters - detailed activity parameters not needed for simulation
6. response_status_code - HTTP status codes (200/401/418)
7. human_workstation_green_button_pressed - specific to HW activity
8. unsatisfied_condition_description - error details for failures
9. case:concept:name - duplicate of case column

## Cleaning Summary
- **Rows before**: 1383
- **Rows after**: 1383 (no rows removed)
- **Columns before**: 20
- **Columns after**: 11
- **Operations**:
  - Dropped 9 non-simulation-relevant columns
  - No duplicate rows found
  - No missing values in key columns (case, activity, resource, timestamps)
  - Kept all 9 failure entries (reflects real factory behavior)

## Duration Computation
- **actual_duration**: Computed from start-transition events only
  - Formula: `operation_end_time - time:timestamp` where `lifecycle:transition == 'start'`
  - Represents actual service time (processing time)
- **complete_service_time**: Records full response time from scheduled to complete
  - Includes queueing delay + service time
  - Available only on complete transitions (66.67% missing on scheduled/start rows)
- **planned_operation_time**: Predefined planned duration per activity type
  - Format: "0 days HH:MM:SS" → parse to seconds
  - 22 unique planned durations across 20 activity types

## Remaining Ambiguities
- None identified. All columns mapped and schema confirmed.
