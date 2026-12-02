# Simulation Specification

## log_schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id
  start_col: time:timestamp
  end_col: null
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: lifecycle:state
  success_values:
    - success
  failure_values:
    - failure
```

### Explanation

- **Layout**: `lifecycle` — each activity instance spans up to 3 rows (`scheduled`, `start`, `complete`).
- **Instance linking**: `identifier:id` groups the lifecycle rows of one activity execution.
- **Timestamps**:
  - `time:timestamp` on the `scheduled` row → queue entry / enabled time.
  - `time:timestamp` on the `start` row → service start.
  - `time:timestamp` on the `complete` row → service end (used as `end_col` since `end_col` is `null`).
- **Outcome**: `lifecycle:state` on the `complete` row is `success` (374) or `failure` (5).
- **Derived metrics**:
  - Waiting time = start timestamp − scheduled timestamp.
  - Service time = complete timestamp − start timestamp.
  - Complete service time = complete timestamp − scheduled timestamp (includes queueing).
