# Log Schema

## Layout

**Lifecycle layout** — one activity instance spans up to 3 rows linked by `identifier:id`.

## Column Mapping

| Schema Field | Column | Notes |
|---|---|---|
| Case ID | `case` | Workpiece/order identifier (e.g. `WF_103_29`) |
| Activity | `concept:name` | Activity/operation name (e.g. `/vgr/pick_up_and_transport`) |
| Resource | `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) |
| Variant | `process_model_id` | Product variant/process model (e.g. `WF_103`) |
| Lifecycle column | `lifecycle:transition` | Values: `scheduled`, `start`, `complete` |
| Instance column | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| Start timestamp | `time:timestamp` | On the `start` row |
| End timestamp | `operation_end_time` | On the `start` row (service completion time) |
| State column | `lifecycle:state` | Outcome on `complete` row |

## Lifecycle Values

| Transition | State | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity request / queue entry |
| `start` | `inProgress` | Service has begun |
| `complete` | `success` or `failure` | Activity finished |

## Outcome Values

- **Success**: `lifecycle:state` = `success` (184 instances)
- **Failure**: `lifecycle:state` = `failure` (8 instances)

## Time Calculations

| Metric | Formula |
|---|---|
| Service time | `operation_end_time` − `time:timestamp` (on `start` row) |
| Queue time | `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row) |
| Complete service time | `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row) |

## Failure Indicators

- `lifecycle:state` = `failure` on the `complete` row
- `response_status_code` = 418 → precondition not met (7 occurrences)
- `response_status_code` = 401 → not authorised (1 occurrence)
- Retries appear as new activity instances (new `identifier:id`) for the same `case` + `concept:name`
