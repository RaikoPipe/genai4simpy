# Log Schema Specification

## Layout
**Lifecycle layout** — one activity instance spans three rows linked by `identifier:id`.

## Column Mapping

| Schema Field | Column | Description |
|---|---|---|
| `case_col` | `case` | Workpiece/order identifier (e.g., `WF_101_13`) |
| `activity_col` | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine (e.g., `vgr_1`, `hbw_2`) |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g., `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Links the 3 lifecycle rows of one activity instance |
| `start_col` | `time:timestamp` | Timestamp on the `start` row (service begins) |
| `end_col` | `operation_end_time` | Service end timestamp |
| `state_col` | `lifecycle:state` | Outcome on `complete` row: `success` or `failure` |

## Lifecycle Values

| Role | Value |
|---|---|
| `enabled_value` (queue entry / request) | `scheduled` |
| `start_value` (service begins) | `start` |
| `complete_value` (service ends) | `complete` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

## Derived Metrics

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row
- **Complete service time** (wall-clock) = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row

## Dataset Statistics

- **Activity instances:** 461
- **Cases:** 38
- **Activities:** 20
- **Resources:** 15
- **Variants:** 9
- **Outcomes:** 452 success, 9 failure
- **Time span:** ~5944 seconds
