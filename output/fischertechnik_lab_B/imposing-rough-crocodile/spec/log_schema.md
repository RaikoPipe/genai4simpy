# Log Schema

## Layout

**Lifecycle layout** — one activity instance spans 3 rows (scheduled → start → complete).

## Schema Parameters

| Parameter | Column | Notes |
|-----------|--------|-------|
| `case_col` | `case` | Workpiece ID, format `WF_XXX_N` (38 unique cases) |
| `activity_col` | `concept:name` | Activity name with resource prefix, e.g. `/vgr/pick_up_and_transport` (20 unique) |
| `resource_col` | `org:resource` | Executing resource, e.g. `vgr_1`, `mm_2` (15 unique) |
| `start_col` | `time:timestamp` | ISO-8601 timestamp of each lifecycle transition |
| `end_col` | *(derived)* | Use `operation_end_time` from the `start` transition row |
| `variant_col` | `process_model_id` | Product variant / workflow type (9 unique: WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| `lifecycle_col` | `lifecycle:transition` | Values: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Unique activity instance ID, e.g. `a_13068` (461 unique) |
| `enabled_value` | `scheduled` | Queue entry / request time |
| `start_value` | `start` | Service start time |
| `complete_value` | `complete` | Completion time |
| `state_col` | `lifecycle:state` | Outcome column |
| `success_values` | `["success"]` | 452 instances |
| `failure_values` | `["failure"]` | 9 instances |

## Duration Computation

| Metric | Formula | Source Rows |
|--------|---------|-------------|
| **Actual service duration** | `operation_end_time` (start row) − `time:timestamp` (start row) | `start` transition only |
| **Queue waiting time** | `time:timestamp` (start row) − `time:timestamp` (scheduled row) | `scheduled` + `start` transitions |
| **Complete service time** | `complete_service_time` column (pre-computed) | `complete` transition only |

## Lifecycle Transition Details

| Transition | `lifecycle:state` | `time:timestamp` | `operation_end_time` |
|------------|-------------------|------------------|----------------------|
| `scheduled` | `assigned` | Queue entry time | Predicted end time at scheduling |
| `start` | `inProgress` | Service start time | **Actual service end time** |
| `complete` | `success` / `failure` | Completion notification time | Equals `time:timestamp` |

## Data Quality

- **Total instances**: 461 activity instances × 3 transitions = 1,383 rows
- **Missing values in schema columns**: 0
- **Duplicate rows**: 0
- **Failure rate**: 1.95% (9/461)
- **Time span**: ~99 minutes (2021-06-30 15:24:34 → 17:03:37 UTC)
