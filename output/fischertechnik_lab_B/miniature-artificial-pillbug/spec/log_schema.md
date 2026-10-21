# Log Schema

## Layout

**Lifecycle layout** — one activity instance spans up to 3 rows, linked by `identifier:id`.

## Column Mapping

| Schema Role | Column | Notes |
|---|---|---|
| `case_col` | `case` | Workpiece/order ID (e.g. `WF_101_13`) |
| `activity_col` | `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) |
| `start_col` | `time:timestamp` | Timestamp of each lifecycle event |
| `end_col` | `operation_end_time` | Service completion timestamp (on `start` and `complete` rows) |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g. `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Values: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| `enabled_value` | `scheduled` | Queue-entry / request time |
| `start_value` | `start` | Service start |
| `complete_value` | `complete` | Service end |
| `state_col` | `lifecycle:state` | Outcome on `complete` row |
| `success_values` | `["success"]` | |
| `failure_values` | `["failure"]` | |

## Derived Times

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row
- **Complete service time** = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row (includes queueing)

## Instance Statistics

| Metric | Value |
|---|---|
| Total instances | 461 |
| Total rows | 1 383 (461 × 3) |
| Cases | 38 |
| Activities | 20 |
| Resources | 15 |
| Variants | 9 |
| Success | 452 (98.0 %) |
| Failure | 9 (2.0 %) |
