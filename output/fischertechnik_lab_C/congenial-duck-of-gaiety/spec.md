# Simulation Specification — Fischertechnik Lab C

## log_schema

```yaml
layout: lifecycle
case_col: case:concept:name
activity_col: concept:name
resource_col: org:resource
start_col: time:timestamp
end_col: null
variant_col: process_model_id
lifecycle_col: lifecycle:transition
instance_col: identifier:id
enabled_value: scheduled
start_value: start
complete_value: complete
state_col: lifecycle:state
success_values:
  - success
failure_values:
  - failure
```

### Duration Computation

- **Actual processing duration**: computed from `time:timestamp` at the `start` transition to `time:timestamp` at the `complete` transition (i.e., `operation_end_time` on the `complete` row).
- **Complete service time** (`complete_service_time`): full response time from `scheduled` to `complete`, including queueing delay. Available only on `complete` rows.
- **Planned operation time** (`planned_operation_time`): target processing duration per activity type.

### Key Columns Retained

| Column | Role |
|---|---|
| `case:concept:name` | Case/workpiece identifier (37 unique cases) |
| `concept:name` | Activity name (21 unique activities) |
| `org:resource` | Executing resource (15 unique resources) |
| `process_model_id` | Product variant (9 unique variants) |
| `identifier:id` | Activity instance ID (links 3 lifecycle rows per instance) |
| `time:timestamp` | Event timestamp (ISO 8601) |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure |
| `operation_end_time` | End-of-service timestamp reference |
| `planned_operation_time` | Target processing duration |
| `complete_service_time` | Actual full response time (scheduled→complete) |

### Columns Dropped

`event_id`, `case`, `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`

## arrivals

```yaml
model: two_regime_bursts
burst_size:
  family: categorical
  values: [1, 2, 3, 5, 9]
  probs: [0.3333, 0.25, 0.0833, 0.25, 0.0833]
  mean: 3.083
  n: 12
  source: extract_inter_arrival_times
intra_burst_iat:
  family: empirical_quantiles
  quantiles:
    [0.51015, 0.532127, 0.59641, 0.655471, 0.73077, 0.890128,
     0.923098, 0.931512, 0.937978, 1.024814, 1.078298, 1.130432,
     1.312155, 1.40851, 1.520662, 1.73453, 1.829138, 2.550752,
     3.471896, 3.548565, 16.249838]
  quantile_probs:
    [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
     0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0]
  mean: 1.9737
  n: 25
  source: extract_inter_arrival_times
inter_burst_gap:
  family: empirical_quantiles
  quantiles:
    [33.296625, 49.234199, 65.171773, 75.656213, 86.140653,
     110.453448, 134.766243, 210.649177, 286.532111, 351.674994,
     416.817876, 454.74979, 492.681704, 507.082923, 521.484143,
     608.328046, 695.17195, 790.464149, 885.756347, 937.516099,
     989.275852]
  quantile_probs:
    [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
     0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0]
  mean: 418.8268
  n: 11
  source: extract_inter_arrival_times
```
