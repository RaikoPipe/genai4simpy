# Log Schema Specification — Fischertechnik Lab C

## Overview

The event log uses a **lifecycle layout** where each activity instance is represented by three rows corresponding to lifecycle transitions: `scheduled` → `start` → `complete`.

## Schema Definition

```yaml
log_schema:
  layout: lifecycle

  # Core identifiers
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id

  # Timestamps
  start_col: time:timestamp        # Event timestamp for each lifecycle transition
  end_col: operation_end_time       # Computed end time of the activity instance

  # Lifecycle mapping
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id       # Links the 3 rows of one activity instance
  enabled_value: scheduled          # Queue entry / request
  start_value: start                # Service start
  complete_value: complete          # Service completion

  # Outcome
  state_col: lifecycle:state
  success_values:
    - success
  failure_values:
    - failure
```

## Column Details

### `case` (Case / Workpiece ID)
- **Type**: string
- **Unique values**: 37
- **Format**: `{process_model_id}_{instance_number}` (e.g., `WF_101_25`)
- **Role**: Identifies the workpiece/process instance being processed

### `concept:name` (Activity Name)
- **Type**: string
- **Unique values**: 21
- **Format**: `/{resource_prefix}/{activity_name}` (e.g., `/vgr/pick_up_and_transport`)
- **Role**: Identifies the type of activity being performed

### `org:resource` (Resource Name)
- **Type**: string
- **Unique values**: 15
- **Format**: `{resource_type}_{number}` (e.g., `hbw_2`, `vgr_1`)
- **Role**: Identifies the physical resource executing the activity

### `process_model_id` (Product Variant)
- **Type**: string
- **Unique values**: 9
- **Format**: `WF_{number}` (e.g., `WF_101`, `WF_1106`)
- **Role**: Identifies the product variant / workflow type

### `time:timestamp` (Event Timestamp)
- **Type**: string (ISO 8601)
- **Role**: Timestamp of each lifecycle transition event
- **Note**: For `start` transitions, this marks the service start time

### `operation_end_time` (Activity End Time)
- **Type**: string (ISO 8601)
- **Role**: Computed end time of the activity instance
- **Note**: Actual duration = `operation_end_time − time:timestamp` for `start` transitions only

### `lifecycle:transition` (Lifecycle Phase)
- **Type**: string
- **Values**: `scheduled`, `start`, `complete`
- **Role**: Indicates which lifecycle transition this row represents

### `lifecycle:state` (State / Outcome)
- **Type**: string
- **Values**: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete)
- **Role**: Indicates the state of the activity at this transition

### `identifier:id` (Activity Instance ID)
- **Type**: string
- **Unique values**: 379
- **Format**: `a_{number}` (e.g., `a_26595`)
- **Role**: Links the 3 lifecycle rows of one activity instance

### `planned_operation_time` (Target Duration)
- **Type**: string
- **Format**: `0 days HH:MM:SS` (e.g., `0 days 00:00:46`)
- **Role**: Target/planned duration for the activity
- **Note**: Needs parsing to timedelta for simulation use

## Duration Computation

- **Actual duration**: Computed from `start` transitions only
  - Formula: `operation_end_time − time:timestamp` where `lifecycle:transition == 'start'`
- **Planned duration**: `planned_operation_time` (target)
- **Complete service time**: Originally in `complete_service_time` column (dropped); represented full response time from scheduled to complete including queueing delay

## Data Quality

- **Total rows**: 1,137 (379 instances × 3 transitions)
- **Missing values in key columns**: 0
- **Duplicate rows**: 0
- **Success rate**: 98.7% (374 success, 5 failure)
- **All enabled times observed**: Yes (100%)

## Notes

- The `event_id` column is retained but redundant with `identifier:id`
- `operation_end_time` is present on all rows; for `start` transitions it represents the actual end of processing
- Parameters column was dropped as it contains context-only routing information not needed for simulation logic
