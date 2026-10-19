# Simulation Specification — Fischertechnik Lab B

## log_schema

```yaml
log_schema:
  layout: "lifecycle"
  case_col: "case"
  activity_col: "concept:name"
  resource_col: "org:resource"
  variant_col: "process_model_id"
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  start_col: "time:timestamp"
  end_col: "operation_end_time"
  enabled_value: "scheduled"
  start_value: "start"
  complete_value: "complete"
  state_col: "lifecycle:state"
  success_values:
    - "success"
  failure_values:
    - "failure"
```

### Schema Notes

- **Layout:** Lifecycle — each activity instance spans up to 3 rows (`scheduled`, `start`, `complete`) linked by `identifier:id`.
- **Waiting time:** Observable as `time:timestamp` on `start` row minus `time:timestamp` on `scheduled` row.
- **Service time:** `operation_end_time` minus `time:timestamp` on `start` row.
- **Planned duration:** Available in `planned_operation_time` (nominal, not observed).
- **Outcomes:** 452 successes, 9 failures (response codes 418 = precondition not met, 401 = not authorised).
- **Retries:** A failed operation's retry appears as a new activity instance of the same case.
- **Resources:** 15 machines; suffix `_1` / `_2` denotes the shop floor.
- **Variants:** 9 product workflow models (`WF_101` through `WF_1107`).
- **Cases:** 38 workpieces/orders.
