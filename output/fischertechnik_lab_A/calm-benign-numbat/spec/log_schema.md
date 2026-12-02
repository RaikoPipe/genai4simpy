# Log Schema Specification

## Layout

**Lifecycle layout** — one activity instance spans 3 rows, each representing a lifecycle transition.

## Column Mapping

| Schema Role | Column Name | Type | Notes |
|---|---|---|---|
| Case (workpiece) | `case` | str | e.g. `WF_104_20` |
| Activity | `concept:name` | str | e.g. `/vgr/pick_up_and_transport` |
| Resource | `org:resource` | str | e.g. `vgr_1`, `hbw_2` |
| Variant | `process_model_id` | str | e.g. `WF_101` |
| Instance ID | `identifier:id` | str | Links 3 lifecycle rows per activity instance |
| Lifecycle transition | `lifecycle:transition` | str | Values: `scheduled`, `start`, `complete` |
| State / Outcome | `lifecycle:state` | str | Values: `assigned`, `inProgress`, `success`, `failure` |
| Event timestamp | `time:timestamp` | datetime64[us, UTC] | Timestamp of each lifecycle event |
| Service end time | `operation_end_time` | datetime64[us, UTC] | Predicted/actual end of operation |
| Actual duration | `actual_duration` | timedelta64[ns] | Computed: `operation_end_time` − `time:timestamp` on `start` rows |
| Planned duration | `planned_operation_time` | timedelta64[us] | Reference planned duration |
| Response status | `response_status_code` | float64 | 200 (OK), 401 (auth), 418 (precondition) |

## Lifecycle Values

| Transition | State | Timestamp Meaning |
|---|---|---|
| `scheduled` | `assigned` | Queue entry / request time (**enabled time**) |
| `start` | `inProgress` | Service start time |
| `complete` | `success` / `failure` | Service completion time |

## Derived Times

- **Waiting time** = `time:timestamp` (start row) − `time:timestamp` (scheduled row)
- **Service duration** = `operation_end_time` (start row) − `time:timestamp` (start row) = `actual_duration` (start row)
- **Completion time** = `time:timestamp` (complete row)

## Outcome Mapping

- **Success values**: `["success"]`
- **Failure values**: `["failure"]`

## Data Summary

| Metric | Value |
|---|---|
| Total rows | 576 |
| Activity instances | 192 |
| Rows per instance | 3 |
| Cases | 18 |
| Activities | 20 |
| Resources | 15 |
| Variants | 9 |
| Success rate | 95.8% (184/192) |
| Failure count | 8 |
| Time span | ~36 minutes (2021-07-06 15:08–15:53 UTC) |
