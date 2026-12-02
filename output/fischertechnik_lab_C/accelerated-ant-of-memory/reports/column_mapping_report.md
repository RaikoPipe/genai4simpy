# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows | 1,137 |
| Columns | 20 |
| Activity instances | 379 (each spans 3 lifecycle rows) |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 (~5,462 s ≈ 91 min) |
| Successful completions | 374 |
| Failed completions | 5 |
| Duplicate rows | 0 |

## Log Format

The event log uses a **lifecycle layout**: each activity instance is represented by up to three rows linked by `identifier:id`:

| `lifecycle:transition` | `lifecycle:state` | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity request queued at resource (enabled time) |
| `start` | `inProgress` | Service begins on the resource |
| `complete` | `success` / `failure` | Service ends; outcome recorded |

Waiting time = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row.
Service time = `operation_end_time` − `time:timestamp` on `start` row.

---

## Column Mapping Table

| Column | Type | Unique | Missing | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|---|---|---|
| `time:timestamp` | str (ISO 8601) | 1,136 | 0 | Timestamp of each lifecycle event | Timestamp (enabled, start, or complete depending on lifecycle:transition) | **Essential** | Keep |
| `operation_end_time` | str (ISO 8601) | 1,135 | 0 | Absolute time when service completed | Service end timestamp (on `complete` rows) | **Essential** | Keep |
| `lifecycle:transition` | str (3 values) | 3 | 0 | Lifecycle phase: scheduled/start/complete | Lifecycle column | **Essential** | Keep |
| `lifecycle:state` | str (4 values) | 4 | 0 | State: assigned/inProgress/success/failure | Outcome column | **Essential** | Keep |
| `identifier:id` | str | 379 | 0 | Unique ID linking the 3 lifecycle rows of one activity instance | Instance identifier | **Essential** | Keep |
| `event_id` | int64 | 379 | 0 | Numeric ID of the activity instance (same as identifier:id) | Redundant instance ID | Irrelevant | Drop |
| `case` | str | 37 | 0 | Workpiece/order ID (e.g. WF_104_18) | Case identifier | **Essential** | Keep |
| `case:concept:name` | str | 37 | 0 | Duplicate of `case` column | Redundant case ID | Irrelevant | Drop |
| `concept:name` | str | 21 | 0 | Activity name (e.g. /vgr/pick_up_and_transport) | Activity identifier | **Essential** | Keep |
| `org:resource` | str | 15 | 0 | Executing machine (e.g. vgr_1, hbw_2) | Resource identifier | **Essential** | Keep |
| `process_model_id` | str | 9 | 0 | Product variant / workflow model (e.g. WF_103) | Variant identifier | **Essential** | Keep |
| `planned_operation_time` | str (timedelta) | 22 | 0 | Nominal planned duration for the activity | Reference duration (not observed) | Useful | Keep |
| `complete_service_time` | str (timedelta) | 379 | 758 | Total time from scheduled to complete (includes queueing) | Derived metric (only on complete rows) | Useful | Keep |
| `response_status_code` | float64 | 3 | 758 | HTTP status: 200=OK, 418=precondition fail, 401=unauthorized | Failure detail (only on complete rows) | Useful | Keep |
| `requested_service_url` | str | 148 | 0 | REST API URL with resource, parameters, business_key | Redundant (info derivable from other columns) | Irrelevant | Drop |
| `parameters` | str (JSON) | 46 | 1 | Activity-specific parameters (positions, NFC, etc.) | Operational detail | Irrelevant | Drop |
| `SubProcessID` | str (UUID) | 377 | 760 | Sub-process UUID (sparse, unclear semantics) | Unclear | Irrelevant | Drop |
| `current_task` | str | 64 | 765 | Human-readable task description | Redundant with concept:name | Irrelevant | Drop |
| `human_workstation_green_button_pressed` | float64 | 2 | 1,086 | Binary flag for manual workstation interaction | Sparse, not needed for simulation | Irrelevant | Drop |
| `unsatisfied_condition_description` | str | 4 | 1,122 | Description of failed precondition checks | Failure detail (sparse) | Irrelevant | Drop |

---

## Relevance Classification

### Essential (core schema columns)
- `time:timestamp` — event timestamps
- `operation_end_time` — service completion time
- `lifecycle:transition` — lifecycle phase
- `lifecycle:state` — outcome state
- `identifier:id` — activity instance linkage
- `case` — workpiece/order ID
- `concept:name` — activity name
- `org:resource` — resource/machine name
- `process_model_id` — product variant

### Useful (supplementary analysis)
- `planned_operation_time` — nominal duration for comparison
- `complete_service_time` — total cycle time (scheduled→complete)
- `response_status_code` — failure classification

### Irrelevant (to be dropped)
- `event_id` — redundant with `identifier:id`
- `case:concept:name` — duplicate of `case`
- `requested_service_url` — redundant URL encoding
- `parameters` — low-level operational parameters
- `SubProcessID` — unclear semantics, sparse
- `current_task` — redundant human-readable description
- `human_workstation_green_button_pressed` — sparse, not needed
- `unsatisfied_condition_description` — sparse failure detail

---

## Key Insights

1. **Lifecycle structure**: 379 activity instances × 3 transitions = 1,137 rows. Every instance has exactly 3 rows (scheduled, start, complete).

2. **Failure rate**: 5 out of 379 instances (1.3%) failed. Failures are associated with `response_status_code` 418 (precondition not met, 3 occurrences) and 401 (unauthorized, 2 occurrences).

3. **Resource distribution**: 15 resources across 2 shop floors (suffix `_1` / `_2`). `hbw_2` is the busiest (213 rows), followed by `vgr_1` (204 rows).

4. **Product variants**: 9 workflow models (WF_101 through WF_1107). WF_103 is most frequent (159 rows), WF_1107 least (81 rows).

5. **Activity frequency**: `/vgr/pick_up_and_transport` dominates (312 rows = 80 instances), reflecting the central role of the vertical gripper robot in material handling.

6. **Waiting times observable**: All 379 instances have a `scheduled` row, so queue/waiting times are fully observable.

7. **Two small cases**: WF_101_26 and WF_101_28 have only 3 rows each (1 activity instance), suggesting incomplete or partial cases.
