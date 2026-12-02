# Column Mapping Report — Fischertechnik Lab C

## Dataset Summary

| Property | Value |
|---|---|
| Source | `/beegfs2/.../work_files/eventlog.parquet` |
| Rows | 1,137 (379 activity instances × 3 lifecycle transitions each) |
| Columns | 20 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:39:24 (~5,462 s ≈ 91 min) |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Product variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Activities | 21 distinct |
| Resources | 15 distinct |
| Outcomes | 374 success, 5 failure |
| Duplicate rows | 0 |

## Log Schema (Lifecycle Layout)

The event log uses a **lifecycle layout** where each activity instance is represented by 3 rows:

| Role | Column | Value |
|---|---|---|
| Case (workpiece) | `case:concept:name` | e.g. `WF_101_25` |
| Activity | `concept:name` | e.g. `/hbw/unload`, `/vgr/pick_up_and_transport` |
| Resource | `org:resource` | e.g. `hbw_2`, `vgr_1` |
| Variant | `process_model_id` | e.g. `WF_101` |
| Lifecycle column | `lifecycle:transition` | `scheduled`, `start`, `complete` |
| Instance ID | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| Timestamp | `time:timestamp` | Event timestamp (ISO 8601) |
| Outcome | `lifecycle:state` | `success` (374) / `failure` (5) |

**Lifecycle transitions:**
- `scheduled` → queue entry / request (state: `assigned`) — enables waiting-time observation
- `start` → service begins (state: `inProgress`) — used to compute actual processing duration
- `complete` → service ends (state: `success`/`failure`) — carries `complete_service_time`

**Duration semantics:**
- **Actual processing duration** = `time:timestamp` at `start` transition subtracted from `operation_end_time` (which equals `time:timestamp` at `complete` for the same instance)
- **Complete service time** (`complete_service_time`) = full response time from `scheduled` to `complete` (includes queueing delay), available only on `complete` rows
- **Planned operation time** (`planned_operation_time`) = target processing duration per activity

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for all lifecycle transitions | ✅ Yes | Keep |
| `operation_end_time` | Planned/actual end time per transition | End-of-service reference (equals complete timestamp) | ✅ Yes | Keep (for duration computation) |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle column | ✅ Yes | Keep |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Outcome column | ✅ Yes | Keep |
| `event_id` | Numeric activity instance ID (1:1 with identifier:id) | Alternative instance identifier | ❌ No | Drop (redundant with identifier:id) |
| `identifier:id` | String activity instance ID (links lifecycle rows) | Instance column | ✅ Yes | Keep |
| `process_model_id` | Product variant / workflow type | Variant column | ✅ Yes | Keep |
| `case` | Case ID (identical to case:concept:name) | Redundant case column | ❌ No | Drop (duplicate of case:concept:name) |
| `concept:name` | Activity name (e.g. /hbw/unload) | Activity column | ✅ Yes | Keep |
| `requested_service_url` | REST API URL with resource, positions, parameters | Contextual routing info | ❌ No | Drop (not needed for simulation) |
| `org:resource` | Resource executing the activity | Resource column | ✅ Yes | Keep |
| `planned_operation_time` | Target processing duration per activity | Target duration reference | ✅ Yes | Keep |
| `parameters` | Activity-specific parameters (positions, quantities) | Context only | ❌ No | Drop (not used for routing) |
| `case:concept:name` | Case/workpiece ID (e.g. WF_101_25) | Case column | ✅ Yes | Keep |
| `SubProcessID` | UUID sub-process identifier (377/1137 non-null) | Internal orchestration ID | ❌ No | Drop (highly sparse, not simulation-relevant) |
| `current_task` | Human-readable task description (372/1137 non-null) | Descriptive context | ❌ No | Drop (sparse, not simulation-relevant) |
| `response_status_code` | HTTP status: 200/401/418 (379/1137 non-null) | API response code | ❌ No | Drop (redundant with lifecycle:state) |
| `complete_service_time` | Full response time (scheduled→complete) | Actual duration (with queueing) | ✅ Yes | Keep |
| `human_workstation_green_button_pressed` | HW green button: 1.0/0.0 (51/1137 non-null) | Human interaction flag | ❌ No | Drop (sparse, specific to /hw/human_review) |
| `unsatisfied_condition_description` | Error descriptions for failed conditions (15/1137 non-null) | Failure diagnostics | ❌ No | Drop (sparse, diagnostic only) |

## Excluded Columns (11 columns to drop)

| Column | Reason |
|---|---|
| `event_id` | Redundant with `identifier:id` (1:1 mapping) |
| `case` | Duplicate of `case:concept:name` |
| `requested_service_url` | REST API URL; not needed for simulation logic |
| `parameters` | Activity parameters; context only, not for routing |
| `SubProcessID` | Sparse (33% non-null); internal orchestration UUID |
| `current_task` | Sparse (33% non-null); human-readable description |
| `response_status_code` | Redundant with `lifecycle:state` (200→success, 4xx→failure) |
| `human_workstation_green_button_pressed` | Sparse (4.5%); specific to human review activity |
| `unsatisfied_condition_description` | Sparse (1.3%); diagnostic error messages |

## Cleaning Summary

- **No duplicate rows** detected
- **No missing values** in key columns (case, activity, resource, timestamps, lifecycle)
- **1 missing value** in `parameters` column (irrelevant, column dropped)
- **5 failures** out of 379 instances (1.3% failure rate)
- Proposed cleaning: drop 9 non-simulation-relevant columns listed above

## Remaining Ambiguities

1. **`operation_end_time`** varies across the 3 lifecycle rows of the same instance (e.g., scheduled row has a different `operation_end_time` than start/complete rows). The `complete` row's `operation_end_time` equals its `time:timestamp`. For duration computation, use `time:timestamp` at `start` transition and `time:timestamp` at `complete` transition.
2. **`complete_service_time`** is only populated on `complete` rows and represents the full response time (scheduled→complete), not just processing time.
3. **`planned_operation_time`** is constant per activity type (22 unique values across 21 activities), serving as the target processing duration.
