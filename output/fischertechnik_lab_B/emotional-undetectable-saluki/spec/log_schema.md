# Log Schema

## Overview

The event log uses a **lifecycle layout** where each activity instance is represented by 3 rows corresponding to the transitions: `scheduled` → `start` → `complete`.

## Schema Parameters

| Parameter | Value | Description |
|---|---|---|
| `case_col` | `case` | Workpiece ID (e.g., `WF_101_13`) |
| `activity_col` | `concept:name` | Activity name (e.g., `/hbw/unload`, `/mm/mill`) |
| `resource_col` | `org:resource` | Executing resource (e.g., `hbw_2`, `mm_1`) |
| `variant_col` | `process_model_id` | Product variant / workflow type (e.g., `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` |
| `instance_col` | `event_id` | Links the 3 lifecycle rows of one activity instance |
| `enabled_value` | `scheduled` | Queue entry / request time |
| `start_value` | `start` | Service start |
| `complete_value` | `complete` | Service completion |
| `start_col` | `time:timestamp` | Timestamp for each lifecycle transition |
| `end_col` | *(derived)* | From complete row's `time:timestamp` |
| `state_col` | `lifecycle:state` | Outcome: `success` (452) or `failure` (9) |
| `success_values` | `["success"]` | Successful completions |
| `failure_values` | `["failure"]` | Failed completions (retained — real factory behavior) |

## Lifecycle Structure

Each `event_id` (461 unique instances) has exactly 3 rows:

| Row | `lifecycle:transition` | `lifecycle:state` | Key timestamps |
|---|---|---|---|
| 1 | `scheduled` | `assigned` | `time:timestamp` = queue entry time |
| 2 | `start` | `inProgress` | `time:timestamp` = service start; `operation_end_time` = service end |
| 3 | `complete` | `success` / `failure` | `time:timestamp` = completion time; `complete_service_time` = full response time |

## Duration Definitions

- **Actual processing duration**: `operation_end_time − time:timestamp` on **start** rows only (service time, excluding queueing)
- **Complete service time**: `complete_service_time` on **complete** rows (scheduled → complete, including queueing delay)
- **Waiting time**: `time:timestamp` (start row) − `time:timestamp` (scheduled row)

## Dataset Statistics

| Metric | Value |
|---|---|
| Total rows | 1383 |
| Activity instances | 461 |
| Cases | 38 |
| Activities | 20 |
| Resources | 15 |
| Variants | 9 |
| Success rate | 98.05% (452/461) |
| Failure count | 9 (retained) |
| Time span | ~99 minutes |
