# Simulation specification (generated from simulation_spec.json — do not edit)

## Window
t0 2021-07-06T15:08:27.914751+00:00 · horizon 3183 s · first None · terminal None

## log_schema
```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: time:timestamp
  end_col: null  # end derived from complete row's time:timestamp
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: event_id
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: lifecycle:state
  success_values: [success]
  failure_values: [failure]
```

### Schema Notes
- **Layout**: Lifecycle — each activity instance spans 3 rows (`scheduled` → `start` → `complete`), linked by `event_id`.
- **Waiting times**: Observable as `time:timestamp` (start row) − `time:timestamp` (scheduled row).
- **Service duration**: Computed from start-transition rows only as `time:timestamp` (complete row) − `time:timestamp` (start row). Do NOT use `complete_service_time` — it includes queueing delay.
- **Failure detail**: `response_status_code` provides failure-type codes: 200 (success), 401 (auth failure), 418 (precondition failure).

## Provenance
| Section | Author | Written |
|---|---|---|
| log_schema | data-analysis-agent | 2026-11-06T23:06:27.784136+00:00 |
| window | data-analysis-agent | 2026-11-06T23:06:27.792400+00:00 |
