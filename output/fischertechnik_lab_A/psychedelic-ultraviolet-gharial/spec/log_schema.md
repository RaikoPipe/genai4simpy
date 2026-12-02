# Log Schema Specification

## Overview

The event log uses a **lifecycle layout** where each activity instance is represented by 3 rows corresponding to lifecycle transitions: `scheduled` → `start` → `complete`.

## Schema Definition

| Schema Field | Column | Description |
|---|---|---|
| `case_col` | `case` | Workpiece/case identifier (e.g., `WF_104_20`). 18 unique cases. |
| `activity_col` | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`). 20 unique activities. |
| `resource_col` | `org:resource` | Executing resource (e.g., `vgr_1`, `hbw_2`). 15 unique resources. |
| `start_col` | `time:timestamp` | Timestamp of each lifecycle transition event. |
| `end_col` | *(not used)* | Derived from `operation_end_time` on `start` transition rows. |
| `variant_col` | `process_model_id` | Process model/workflow variant (e.g., `WF_101`). 9 unique variants. |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete`. |
| `instance_col` | `event_id` | Integer linking the 3 lifecycle rows of one activity instance. 192 unique instances. |
| `enabled_value` | `scheduled` | Queue entry / request row. Marks when the activity was scheduled. |
| `start_value` | `start` | Service start row. Marks when processing actually began. |
| `complete_value` | `complete` | Completion row. Marks when processing finished. |
| `state_col` | `lifecycle:state` | Outcome: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete). |
| `success_values` | `["success"]` | 184 successful completions. |
| `failure_values` | `["failure"]` | 8 failed completions. |

## Lifecycle Structure

Each activity instance (identified by `event_id`) has exactly 3 rows:

| Row | `lifecycle:transition` | `lifecycle:state` | `time:timestamp` meaning |
|---|---|---|---|
| 1 | `scheduled` | `assigned` | When the activity was queued/scheduled |
| 2 | `start` | `inProgress` | When service actually began |
| 3 | `complete` | `success` or `failure` | When service finished |

## Timing Derivations

### Queue Time (Waiting Time)
```
queue_time = time:timestamp(start_row) − time:timestamp(scheduled_row)
```
Observable because `enabled_value` (`scheduled`) is mapped.

### Actual Service Duration
```
actual_duration = operation_end_time(start_row) − time:timestamp(start_row)
```
Computed from **start transition rows only**. Uses `operation_end_time` from the start row, not `complete_service_time`.

### Why NOT `complete_service_time`
`complete_service_time` measures the full span from `scheduled` to `complete`, which includes queueing delay. It is NOT pure service time.

Example: event_id 2449
- actual_duration (start row): 38.55s
- complete_service_time: 190.70s
- Queueing delay: ~152s (included in complete_service_time but not in actual_duration)

## Failure Analysis

| `response_status_code` | Count | Failure Type |
|---|---|---|
| 200 | 184 | Success |
| 418 | 7 | Precondition failed |
| 401 | 1 | Authentication error |

Failures occur only on `complete` transition rows. The `response_status_code` provides failure-type detail beyond the binary `lifecycle:state`.

## Dataset Statistics

| Metric | Value |
|---|---|
| Total rows | 576 |
| Activity instances | 192 |
| Cases | 18 |
| Activities | 20 |
| Resources | 15 |
| Variants | 9 |
| Success rate | 95.8% (184/192) |
| Failure rate | 4.2% (8/192) |
| Time span | ~53.7 minutes |
| Enabled observed fraction | 100% |
