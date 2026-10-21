# Simulation Specification

## Window

The observation window is derived from the earliest and latest timestamps in the event log.

| Property | Value |
|---|---|
| Start | 2021-07-06T15:08:27.914751+00:00 |
| End | 2021-07-06T16:01:51.116999+00:00 |
| Duration | 3183.20 seconds (~53.05 minutes) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Activities | 20 |
| Resources | 15 |
| Product variants | 9 |

All timestamps are in UTC. The simulation clock should use seconds relative to the window start (t=0).

## Log Schema

The event log uses a **lifecycle layout** where each activity instance is represented by up to three rows linked by `identifier:id`.

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: "time:timestamp"
  end_col: operation_end_time
  variant_col: process_model_id
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  enabled_value: "scheduled"
  start_value: "start"
  complete_value: "complete"
  state_col: "lifecycle:state"
  success_values:
    - "success"
  failure_values:
    - "failure"
```

### Column Descriptions

| Schema Field | Column | Description |
|---|---|---|
| `case_col` | `case` | Workpiece/order identifier (e.g., `WF_101_30`) |
| `activity_col` | `concept:name` | Activity name with resource prefix (e.g., `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing machine/resource (e.g., `vgr_1`, `hbw_2`) |
| `start_col` | `time:timestamp` | ISO-8601 timestamp; on `start` row this marks service start |
| `end_col` | `operation_end_time` | ISO-8601 timestamp of service completion |
| `variant_col` | `process_model_id` | Product variant / workflow model (e.g., `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | One of: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Unique activity instance ID linking lifecycle rows |
| `state_col` | `lifecycle:state` | `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) |

### Time Derivations

- **Waiting time** (queue time): `time:timestamp` on `start` row minus `time:timestamp` on `scheduled` row.
- **Service time** (processing time): `operation_end_time` minus `time:timestamp` on `start` row.
- **Complete service time**: `time:timestamp` on `complete` row minus `time:timestamp` on `scheduled` row (includes queueing delay).
- **Planned operation time**: Nominal target duration stored in `planned_operation_time` column (not the observed service time).

### Failure Handling

- 8 out of 192 activity instances failed (`lifecycle:state` = `failure`).
- `response_status_code` on failure rows: `418` (precondition not met) or `401` (not authorised).
- Retries appear as new activity instances of the same case with a new `identifier:id`.

### Resources

15 distinct resources across the shop floor. The suffix `_1` / `_2` denotes the shop-floor instance:

| Resource Code | Full Name |
|---|---|
| `vgr_1`, `vgr_2` | Vertical Gantry Robot |
| `hbw_1`, `hbw_2` | High Bay Warehouse |
| `mm_1`, `mm_2` | Milling Machine |
| `hw_1` | Human Workstation |
| `ov_1`, `ov_2` | Oven |
| `sm_1`, `sm_2` | Sorting Machine |
| `wt_1`, `wt_2` | Workpiece Transport |
| `pm_1` | Punching Machine |
| `dm_2` | Drilling Machine |

### Product Variants

9 workflow models (process models) define the sequence of activities per product variant:

| Variant | Activity Instances |
|---|---|
| `WF_103` | 90 |
| `WF_101` | 81 |
| `WF_1106` | 72 |
| `WF_102` | 69 |
| `WF_105` | 66 |
| `WF_104` | 60 |
| `WF_1107` | 48 |
| `WF_109` | 48 |
| `WF_108` | 42 |
