# Log Schema

## Layout
**Lifecycle layout** — one activity instance spans up to 3 rows.

## Column Mapping

| Parameter | Column | Description |
|---|---|---|
| `case_col` | `case` | Workpiece / order identifier (e.g. `WF_101_13`) |
| `activity_col` | `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) |
| `start_col` | `time:timestamp` | Timestamp of the lifecycle event (used for service start on `start` row) |
| `end_col` | `operation_end_time` | Timestamp when service operation ended |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g. `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Unique activity instance ID linking lifecycle rows |
| `enabled_value` | `scheduled` | Request queued at resource |
| `start_value` | `start` | Service begins |
| `complete_value` | `complete` | Service ends |
| `state_col` | `lifecycle:state` | Outcome: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) |
| `success_values` | `["success"]` | Successful completion |
| `failure_values` | `["failure"]` | Failed completion |

## Derived Times

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row)
- **Waiting time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)
- **Complete service time** = `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row); includes queueing delay

## Failure Codes

| `response_status_code` | Meaning |
|---|---|
| 200 | Success |
| 418 | Precondition not met |
| 401 | Not authorised |

## Notes

- `response_status_code` is only populated on `complete` rows.
- Retries of failed operations appear as new activity instances (new `identifier:id`) of the same case.
- `lifecycle:state` on `scheduled` rows is `assigned`; on `start` rows is `inProgress`; on `complete` rows is `success` or `failure`.
