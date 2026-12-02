# Simulation Spec — Log Schema

## Log Schema

The event log uses a **lifecycle layout** where each activity instance is represented by up to three rows linked by a common instance identifier.

### Schema Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `case_col` | `case` | Workpiece/order identifier (e.g., `WF_101_13`) |
| `activity_col` | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g., `vgr_1`, `mm_2`) |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g., `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| `start_col` | `time:timestamp` | Timestamp of each lifecycle transition |
| `end_col` | `operation_end_time` | Service end timestamp (on all rows) |
| `enabled_value` | `scheduled` | Queue entry / request time |
| `start_value` | `start` | Service start time |
| `complete_value` | `complete` | Service completion time |
| `state_col` | `lifecycle:state` | Outcome: `success` or `failure` (on complete rows) |
| `success_values` | `["success"]` | Successful completion |
| `failure_values` | `["failure"]` | Failed completion |

### Time Derivations

- **Waiting time** (queue time) = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** (processing time) = `operation_end_time` − `time:timestamp` on `start` row
- **Complete service time** = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row (includes queueing)
- **Planned duration** = `planned_operation_time` (nominal, not observed)

### Lifecycle States

| Transition | State | Meaning |
|------------|-------|---------|
| `scheduled` | `assigned` | Activity request queued at resource |
| `start` | `inProgress` | Service begins on resource |
| `complete` | `success` | Service completed successfully |
| `complete` | `failure` | Service failed (response codes: 418 = precondition not met, 401 = not authorised) |

### Failure and Retry Semantics

- Failed operations (`lifecycle:state` = `failure`) may be retried.
- A retry appears as a **new activity instance** (new `identifier:id`) of the same `case`.
- Failure details are available in `response_status_code` (418, 401) and `unsatisfied_condition_description`.

### Dataset Statistics

| Metric | Value |
|--------|-------|
| Total rows | 1,383 |
| Activity instances | 461 |
| Cases | 38 |
| Activities | 20 |
| Resources | 15 |
| Product variants | 9 |
| Success rate | 98.0% (452/461) |
| Failures | 9 |
| Time span | ~99 minutes |
