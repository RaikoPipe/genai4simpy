# Simulation Specification — Fischertechnik Lab C

## log_schema

| Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` |
| `end_col` | `operation_end_time` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Layout
Lifecycle layout — one activity instance spans three rows linked by `event_id`:
`scheduled` (queue entry) → `start` (service begins) → `complete` (service ends).

### Duration semantics
- **Actual service duration**: computed from `start` rows only as
  `operation_end_time − time:timestamp`.
- **Planned duration**: `planned_operation_time` column (target/reference).
- **Response time**: `complete_service_time` on `complete` rows
  (scheduled → complete, includes queueing delay).
