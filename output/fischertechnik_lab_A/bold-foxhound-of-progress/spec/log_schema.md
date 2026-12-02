# Log Schema

## Layout

**Lifecycle layout** — one activity instance spans 3 rows linked by `identifier:id`.

## Column Mapping

| Schema Role | Column Name | Notes |
|---|---|---|
| `case_col` | `case` | Workpiece/order identifier (e.g. `WF_101_30`) |
| `activity_col` | `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g. `WF_101`) |
| `instance_col` | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| `lifecycle_col` | `lifecycle:transition` | Values: `scheduled`, `start`, `complete` |
| `start_col` | `time:timestamp` | Timestamp on the `start` row (service begins) |
| `end_col` | `operation_end_time` | Service end timestamp (on all 3 rows of an instance) |
| `state_col` | `lifecycle:state` | Outcome on `complete` rows: `success` or `failure` |
| `enabled_value` | `scheduled` | Queue entry / request time |
| `start_value` | `start` | Service start |
| `complete_value` | `complete` | Service completion |
| `success_values` | `["success"]` | — |
| `failure_values` | `["failure"]` | — |

## Derived Time Metrics

| Metric | Formula |
|---|---|
| Waiting time (queue time) | `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row |
| Service time (processing time) | `operation_end_time` − `time:timestamp` on `start` row |
| Complete service time (lead time) | `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row |

## Instance Structure

Each activity instance has exactly 3 rows:

1. **scheduled** — `lifecycle:state` = `assigned`; `time:timestamp` = queue entry time
2. **start** — `lifecycle:state` = `inProgress`; `time:timestamp` = service start time
3. **complete** — `lifecycle:state` = `success` or `failure`; `time:timestamp` = completion time

All 3 rows share the same `identifier:id`, `event_id`, `case`, `concept:name`, `org:resource`, `process_model_id`, and `operation_end_time`.

## Failure Handling

- 8 of 192 activity instances failed (4.2 %).
- Failed operations may be retried as a new activity instance of the same case (same `case`, different `identifier:id`).
- Failure codes: 418 (precondition not met, 7 cases), 401 (unauthorized, 1 case).
