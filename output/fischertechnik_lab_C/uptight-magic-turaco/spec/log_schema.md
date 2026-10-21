# Log Schema Specification

## Layout

**Lifecycle layout** — one activity instance spans up to three rows linked by `identifier:id`.

## Column Mapping

| Role | Column |
|---|---|
| Case ID | `case` |
| Activity | `concept:name` |
| Resource | `org:resource` |
| Variant | `process_model_id` |
| Lifecycle transition | `lifecycle:transition` |
| Instance link | `identifier:id` |
| Timestamp | `time:timestamp` |
| Service end | `operation_end_time` |
| State (outcome) | `lifecycle:state` |

## Lifecycle Values

| Transition | Meaning | lifecycle:state |
|---|---|---|
| `scheduled` | Request queued at resource | `assigned` |
| `start` | Service begins | `inProgress` |
| `complete` | Service ends | `success` or `failure` |

## Outcome

- **Success values:** `["success"]`
- **Failure values:** `["failure"]`

## Derived Times

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row
- **Complete service time** (scheduled → complete) includes queueing delay; not stored as a column after cleaning

## Dataset Statistics

| Metric | Value |
|---|---|
| Activity instances | 379 |
| Cases | 37 |
| Activities | 21 |
| Resources | 15 |
| Variants | 9 |
| Successful | 374 |
| Failed | 5 |
| Time span | ~5,462 s |
