# Log Schema

## Overview
The event log uses a **lifecycle layout** where each activity instance spans exactly 3 rows corresponding to lifecycle transitions: `scheduled` → `start` → `complete`.

## Schema Definition

### Core Columns
| Field | Column Name | Description |
|-------|-------------|-------------|
| Case | `case` | Workpiece/case identifier (e.g., "WF_101_13") |
| Activity | `concept:name` | Activity type (e.g., "/hbw/unload", "/vgr/pick_up_and_transport") |
| Resource | `org:resource` | Executing resource (e.g., "hbw_2", "vgr_1") |
| Variant | `process_model_id` | Product variant/workflow type (e.g., "WF_101") |
| Instance | `identifier:id` | Unique activity instance ID (e.g., "a_13068") |

### Lifecycle Columns
| Field | Column Name | Values |
|-------|-------------|--------|
| Lifecycle Transition | `lifecycle:transition` | `scheduled`, `start`, `complete` |
| State | `lifecycle:state` | `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) |

### Timestamp Columns
| Field | Column Name | Description |
|-------|-------------|-------------|
| Start | `time:timestamp` | Event timestamp for each lifecycle transition (ISO 8601) |
| End | `operation_end_time` | Operation completion timestamp (ISO 8601) |

### Timing Semantics
- **Enabled time** (queue entry): `time:timestamp` where `lifecycle:transition` = "scheduled"
- **Service start time**: `time:timestamp` where `lifecycle:transition` = "start"
- **Service end time**: `operation_end_time` where `lifecycle:transition` = "complete"
- **Actual duration**: `operation_end_time` − `time:timestamp` (computed from start transition only)
- **Complete service time**: Time from scheduled to complete (includes queueing delay)

### Outcome Columns
| Field | Column Name | Success Values | Failure Values |
|-------|-------------|----------------|----------------|
| State | `lifecycle:state` | `["success"]` | `["failure"]` |

## Lifecycle Transition Details

Each activity instance has exactly 3 rows:

1. **scheduled** (`lifecycle:state` = "assigned")
   - Marks queue entry / request
   - `time:timestamp` = enabled time
   - `operation_end_time` = predicted end time

2. **start** (`lifecycle:state` = "inProgress")
   - Marks service beginning
   - `time:timestamp` = actual service start
   - `operation_end_time` = updated predicted end time

3. **complete** (`lifecycle:state` = "success" or "failure")
   - Marks service completion
   - `time:timestamp` = actual completion time
   - `operation_end_time` = same as `time:timestamp`

## Dataset Statistics
- **Total rows**: 1,383
- **Activity instances**: 461
- **Cases**: 38
- **Activities**: 20
- **Resources**: 15
- **Variants**: 9
- **Success outcomes**: 452
- **Failure outcomes**: 9
- **Time span**: ~5,944 seconds
