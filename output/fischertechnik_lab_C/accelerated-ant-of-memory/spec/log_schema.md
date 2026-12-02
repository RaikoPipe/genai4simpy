# Log Schema Specification

## Overview

The event log uses a **lifecycle layout** where each activity instance is represented by three rows linked by `identifier:id`. The schema maps directly to discrete-event simulation concepts: cases (workpieces), activities (operations), resources (machines), and timestamps (enabled, start, complete).

## Schema Definition

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id
  start_col: time:timestamp          # timestamp on 'start' row
  end_col: operation_end_time         # service completion time
  enabled_value: scheduled            # queue entry / request
  start_value: start                  # service begins
  complete_value: complete            # service ends
  state_col: lifecycle:state          # outcome column
  success_values: ["success"]
  failure_values: ["failure"]
```

## Column Interpretation

### Case Identifier
- **Column**: `case`
- **Type**: string (e.g., `WF_104_18`)
- **Meaning**: Unique workpiece/order identifier. Encodes the product variant prefix (e.g., `WF_104`) and a sequential suffix.
- **Simulation role**: Entity / case ID in the simulation.

### Activity Identifier
- **Column**: `concept:name`
- **Type**: string (e.g., `/vgr/pick_up_and_transport`)
- **Meaning**: Named operation performed by a resource. Format: `/resource_type/operation_name`.
- **Simulation role**: Activity / task type.
- **Distinct values**: 21 activities.

### Resource Identifier
- **Column**: `org:resource`
- **Type**: string (e.g., `vgr_1`, `hbw_2`)
- **Meaning**: Machine executing the activity. Suffix `_1` or `_2` denotes the shop floor.
- **Simulation role**: Resource / server.
- **Distinct values**: 15 resources.

### Product Variant
- **Column**: `process_model_id`
- **Type**: string (e.g., `WF_103`)
- **Meaning**: Workflow model defining the sequence of activities for this product type.
- **Simulation role**: Variant / process model selector.
- **Distinct values**: 9 variants.

### Lifecycle Transitions
- **Column**: `lifecycle:transition`
- **Values**: `scheduled`, `start`, `complete`
- **Meaning**:
  - `scheduled`: Activity request is queued at the resource. The `time:timestamp` on this row is the **enabled time** (when the activity becomes ready to execute).
  - `start`: Service begins on the resource. The `time:timestamp` on this row is the **service start time**.
  - `complete`: Service ends. The `operation_end_time` on this row is the **service end time**.

### Instance Linkage
- **Column**: `identifier:id`
- **Type**: string (e.g., `a_26595`)
- **Meaning**: Unique identifier linking the three lifecycle rows of a single activity instance.
- **Simulation role**: Activity instance ID.

### Outcome
- **Column**: `lifecycle:state`
- **Values**: `assigned` (on scheduled), `inProgress` (on start), `success` / `failure` (on complete)
- **Meaning**: State of the activity at each lifecycle transition. On the `complete` row, indicates whether the activity succeeded or failed.
- **Simulation role**: Success/failure flag for rework/retry logic.

### Timestamps
- **Column**: `time:timestamp`
  - On `scheduled` row: **Enabled time** (queue entry)
  - On `start` row: **Service start time**
  - On `complete` row: Same as `start` row (service start time)
- **Column**: `operation_end_time`
  - Present on all rows but meaningful on `complete` row: **Service end time**
  - Service time = `operation_end_time` − `time:timestamp` (on `start` row)
  - Waiting time = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)

## Derived Metrics

| Metric | Formula | Available on |
|---|---|---|
| Waiting time (queue time) | `time:timestamp` (start row) − `time:timestamp` (scheduled row) | All instances |
| Service time | `operation_end_time` − `time:timestamp` (start row) | All instances |
| Complete service time | `operation_end_time` − `time:timestamp` (scheduled row) | All instances (also stored in `complete_service_time` column) |
| Planned vs actual | `planned_operation_time` vs service time | All instances |

## Failure Handling

- **Failure rate**: 5 / 379 instances (1.3%)
- **Failure codes** (from `response_status_code`):
  - `418` (3 occurrences): Precondition not met
  - `401` (2 occurrences): Not authorized
- **Retry behavior**: A retry of a failed operation appears as a new activity instance (new `identifier:id`) of the same case.

## Data Quality

- No missing values in core schema columns
- No duplicate rows
- All 379 instances have exactly 3 lifecycle rows
- All enabled times are observable (100% coverage)
