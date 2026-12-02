# Simulation Specification

## Log Schema

```yaml
layout: lifecycle
case_col: case
activity_col: concept:name
resource_col: org:resource
start_col: time:timestamp          # service start from 'start' rows
end_col: operation_end_time        # operation end time
variant_col: process_model_id
lifecycle_col: lifecycle:transition
instance_col: event_id
enabled_value: scheduled           # queue entry / request
start_value: start                 # service start
complete_value: complete           # service completion
state_col: lifecycle:state         # outcome column
success_values: ["success"]
failure_values: ["failure"]
```

### Schema Notes

- **Layout**: Lifecycle — each activity instance spans 3 rows (scheduled → start → complete), linked by `event_id`.
- **Waiting time**: Observable as `time:timestamp` of `start` row minus `time:timestamp` of `scheduled` row.
- **Service time**: Computed from `start` rows only: `operation_end_time` − `time:timestamp` where `lifecycle:transition` = 'start'.
- **Complete service time**: The `complete_service_time` column records full response time (scheduled → complete, including queueing).
- **Failures**: 5 out of 379 instances (1.3%) ended with `lifecycle:state` = "failure".
