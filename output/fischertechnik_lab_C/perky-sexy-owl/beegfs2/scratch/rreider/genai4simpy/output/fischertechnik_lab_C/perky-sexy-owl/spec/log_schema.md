# Log Schema — Fischertechnik Lab Event Log

## Layout

**Lifecycle layout** — one activity instance spans up to three rows.

| Role | Column | Notes |
|---|---|---|
| Case (workpiece/order) | `case` | e.g. `WF_101_25` |
| Activity type | `concept:name` | e.g. `/vgr/pick_up_and_transport` |
| Resource (machine) | `org:resource` | e.g. `vgr_1`, `hbw_2` |
| Variant (product) | `process_model_id` | e.g. `WF_101` |
| Lifecycle transition | `lifecycle:transition` | `scheduled` → `start` → `complete` |
| Instance identifier | `identifier:id` | Links the 3 rows of one activity instance |
| Event timestamp | `time:timestamp` | ISO-8601; meaning depends on lifecycle value |
| Outcome state | `lifecycle:state` | `success` or `failure` (on complete row) |

## Lifecycle Values

| Value | Meaning | Timestamp interpretation |
|---|---|---|
| `scheduled` | Activity request enters the queue | **Enabled time** (queue entry) |
| `start` | Service execution begins | **Service start time** |
| `complete` | Service execution ends | **Service end time** |

## Outcome

| Column | Success values | Failure values |
|---|---|---|
| `lifecycle:state` | `["success"]` | `["failure"]` |

## Derived Times

| Metric | Formula |
|---|---|
| Waiting time | `timestamp(start)` − `timestamp(scheduled)` |
| Service time | `timestamp(complete)` − `timestamp(start)` |
| Response time | `timestamp(complete)` − `timestamp(scheduled)` (= `complete_service_time`) |
| Planned duration | `planned_operation_time` (nominal, per activity type) |

## Failure & Retry

- 5 / 379 instances (1.3 %) failed.
- Failure detail in `response_status_code`: `418` (precondition not met), `401` (unauthorised).
- Root cause in `unsatisfied_condition_description`.
- A retry appears as a **new activity instance** (new `identifier:id`).
