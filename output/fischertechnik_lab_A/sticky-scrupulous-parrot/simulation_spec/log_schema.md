# Log Schema

## Layout

**Lifecycle layout** — one activity instance spans three rows linked by `identifier:id`.

## Column Mapping

| Schema field | Column | Notes |
|---|---|---|
| `case_col` | `case` | Workpiece/order identifier (e.g. `WF_104_20`) |
| `activity_col` | `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g. `WF_103`) |
| `lifecycle_col` | `lifecycle:transition` | Values: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| `start_col` | `time:timestamp` | Timestamp of each lifecycle transition row |
| `end_col` | `operation_end_time` | Absolute service-end timestamp (on all rows) |
| `enabled_value` | `scheduled` | Queue-entry / request row |
| `start_value` | `start` | Service-start row |
| `complete_value` | `complete` | Service-completion row |
| `state_col` | `lifecycle:state` | Outcome on the `complete` row |
| `success_values` | `["success"]` | |
| `failure_values` | `["failure"]` | |

## Derived Times

- **Waiting time** = `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` of `start` row
- **Complete service time** = `operation_end_time` − `time:timestamp` of `scheduled` row (includes queueing)

## Failure Detail

On `complete` rows where `lifecycle:state` is `failure`, `response_status_code` provides the failure reason:
- `418` — precondition not met (7 occurrences)
- `401` — not authorised (1 occurrence)

Failed operations may be retried as a new activity instance of the same case.
