# Log Schema Specification

## Layout

**Lifecycle layout** — one activity instance spans up to three rows linked by
`identifier:id`.

## Column Mapping

| Parameter | Column | Description |
|---|---|---|
| `case_col` | `case` | Workpiece / order identifier (e.g. `WF_104_18`) |
| `activity_col` | `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) |
| `start_col` | `time:timestamp` | Timestamp of the `start` lifecycle row (service begins) |
| `end_col` | `operation_end_time` | Service end timestamp |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g. `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle transition value |
| `instance_col` | `identifier:id` | Links the three lifecycle rows of one activity instance |
| `enabled_value` | `scheduled` | Queue-entry / request row |
| `start_value` | `start` | Service-start row |
| `complete_value` | `complete` | Service-completion row |
| `state_col` | `lifecycle:state` | Outcome on `complete` rows |
| `success_values` | `["success"]` | — |
| `failure_values` | `["failure"]` | — |

## Derived Times

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row)
- **Waiting time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)
- **Complete service time** = `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row) — includes queueing delay

## Dataset Statistics

| Metric | Value |
|---|---|
| Activity instances | 379 |
| Cases | 37 |
| Activities | 21 |
| Resources | 15 |
| Variants | 9 |
| Successful completions | 374 |
| Failed completions | 5 |
| Time horizon (s) | ~5,462 |
