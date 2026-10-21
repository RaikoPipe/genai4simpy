# Column Mapping Report

## Dataset Summary
- **Source**: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_B/great-raspberry-falcon/work_files/eventlog.parquet`
- **Shape**: 1,383 rows × 20 columns (raw) → 1,383 rows × 10 columns (cleaned)
- **Activity Instances**: 461 (each spans 3 lifecycle transitions: scheduled → start → complete)
- **Cases**: 38 unique workpiece cases
- **Activities**: 20 unique activity types
- **Resources**: 15 unique resources
- **Time Span**: 2021-06-30 15:24:34 to 2021-06-30 17:03:18 (~5,944 seconds)
- **Outcomes**: 452 success, 9 failure

## Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|--------|---------|----------------|--------------|--------|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | Keep |
| `operation_end_time` | Operation completion timestamp | End time for activity instance | Yes | Keep |
| `lifecycle:transition` | Lifecycle state (scheduled/start/complete) | Lifecycle transition indicator | Yes | Keep |
| `lifecycle:state` | Outcome state (assigned/inProgress/success/failure) | Activity outcome | Yes | Keep |
| `event_id` | Event identifier (1002-1483) | Duplicate of instance grouping | No | Drop |
| `identifier:id` | Activity instance ID (a_XXXXX) | Links lifecycle rows of one instance | Yes | Keep |
| `process_model_id` | Process model/workflow type (WF_101, etc.) | Product variant | Yes | Keep |
| `case` | Case ID (WF_XXX_N) | Workpiece/case identifier | Yes | Keep |
| `concept:name` | Activity name (/resource/activity) | Activity type | Yes | Keep |
| `requested_service_url` | HTTP service URL with parameters | Implementation detail | No | Drop |
| `org:resource` | Resource name (vgr_1, hbw_2, etc.) | Resource identifier | Yes | Keep |
| `planned_operation_time` | Planned duration (timedelta string) | Planned processing time | Yes | Keep |
| `parameters` | Activity parameters (dict string) | Implementation detail | No | Drop |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | Drop |
| `SubProcessID` | UUID subprocess identifier | Implementation detail | No | Drop |
| `current_task` | Human-readable task description | Redundant with concept:name | No | Drop |
| `response_status_code` | HTTP status code (200/401/418) | Implementation detail | No | Drop |
| `complete_service_time` | Full response time (scheduled→complete) | Derived metric | No | Drop |
| `human_workstation_green_button_pressed` | Binary button press indicator | Implementation detail | No | Drop |
| `unsatisfied_condition_description` | Error condition descriptions | Implementation detail | No | Drop |

## Log Schema

**Layout**: Lifecycle (one activity instance spans 3 rows)

- **Case Column**: `case`
- **Activity Column**: `concept:name`
- **Resource Column**: `org:resource`
- **Variant Column**: `process_model_id`
- **Lifecycle Column**: `lifecycle:transition`
- **Instance Column**: `identifier:id`
- **Start Column**: `time:timestamp` (for scheduled/start transitions)
- **End Column**: `operation_end_time`
- **Enabled Value**: `scheduled` (queue entry)
- **Start Value**: `start` (service begins)
- **Complete Value**: `complete` (service ends)
- **State Column**: `lifecycle:state`
- **Success Values**: `["success"]`
- **Failure Values**: `["failure"]`

### Lifecycle Transition Details
Each activity instance has exactly 3 rows:
1. **scheduled** → `lifecycle:state` = "assigned" (queue entry)
2. **start** → `lifecycle:state` = "inProgress" (service begins)
3. **complete** → `lifecycle:state` = "success" or "failure" (service ends)

### Timing Notes
- `time:timestamp` records the timestamp of each lifecycle transition
- `operation_end_time` records when the operation actually ended
- Actual duration = `operation_end_time` - `time:timestamp` (from start transition)
- Complete service time = time from scheduled to complete (includes queueing delay)

## Excluded Columns

| Column | Reason |
|--------|--------|
| `event_id` | Redundant with `identifier:id` for instance grouping |
| `requested_service_url` | Implementation detail, not simulation-relevant |
| `parameters` | Implementation detail, not simulation-relevant |
| `SubProcessID` | Implementation detail, not simulation-relevant |
| `current_task` | Redundant with `concept:name` |
| `response_status_code` | Implementation detail, not simulation-relevant |
| `human_workstation_green_button_pressed` | Implementation detail, not simulation-relevant |
| `unsatisfied_condition_description` | Implementation detail, not simulation-relevant |
| `case:concept:name` | Exact duplicate of `case` column |
| `complete_service_time` | Derived metric (can be computed from timestamps) |

## Cleaning Summary
- **Rows before**: 1,383
- **Rows after**: 1,383 (no rows removed)
- **Columns before**: 20
- **Columns after**: 10
- **Columns dropped**: 10
- **Duplicates**: None detected
- **Missing values in key columns**: None

## Remaining Ambiguities
- None identified. All columns have been classified and the log schema is confirmed.
