# Column Mapping Report — Fischertechnik Lab C

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1 137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 9 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Simulation window | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 UTC (~91 min) |
| Successful completions | 374 |
| Failed completions | 5 |

## Log Schema (Lifecycle Layout)

Each activity instance is represented by up to **three rows** linked by `identifier:id`:

| Lifecycle transition | State | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity request / queue entry (enabled time) |
| `start` | `inProgress` | Service start |
| `complete` | `success` / `failure` | Service completion |

**Schema parameters:**

| Parameter | Column |
|---|---|
| Case ID | `case` |
| Activity | `concept:name` |
| Resource | `org:resource` |
| Variant (product) | `process_model_id` |
| Timestamp | `time:timestamp` |
| Service end | `operation_end_time` |
| Lifecycle column | `lifecycle:transition` |
| Instance link | `identifier:id` |
| Enabled value | `scheduled` |
| Start value | `start` |
| Complete value | `complete` |
| State column | `lifecycle:state` |
| Success values | `success` |
| Failure values | `failure` |

**Derived times:**
- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle timestamp | ✅ Yes |
| `operation_end_time` | Operation completion timestamp | Service end time | ✅ Yes |
| `lifecycle:transition` | Activity lifecycle state (`scheduled`/`start`/`complete`) | Lifecycle column | ✅ Yes |
| `lifecycle:state` | Outcome state (`assigned`/`inProgress`/`success`/`failure`) | State/outcome column | ✅ Yes |
| `identifier:id` | Unique activity instance ID (e.g., `a_26595`) | Instance link column | ✅ Yes |
| `process_model_id` | Product variant / workflow ID (e.g., `WF_101`) | Variant column | ✅ Yes |
| `case` | Workpiece/order ID (e.g., `WF_104_18`) | Case column | ✅ Yes |
| `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) | Activity column | ✅ Yes |
| `org:resource` | Executing machine (e.g., `hbw_2`, `vgr_1`) | Resource column | ✅ Yes |

## Excluded Columns

| Column | Reason for exclusion |
|---|---|
| `event_id` | Redundant with `identifier:id`; not needed for simulation |
| `case:concept:name` | Duplicate of `case` |
| `planned_operation_time` | Nominal duration, not observed service time |
| `complete_service_time` | Redundant; derivable from timestamps |
| `requested_service_url` | HTTP endpoint details; not simulation-relevant |
| `parameters` | Activity-specific parameters (positions, sizes); not core schema |
| `SubProcessID` | UUID sub-process identifier; 66.8% missing |
| `current_task` | Human-readable task description; 67.3% missing |
| `response_status_code` | HTTP status (200/401/418); already captured by lifecycle:state |
| `human_workstation_green_button_pressed` | Binary sensor; 95.5% missing |
| `unsatisfied_condition_description` | Error descriptions; 98.7% missing |

## Cleaning Summary

- **Rows removed:** 0 (no duplicates, no missing key columns)
- **Columns dropped:** 11 (non-simulation-relevant)
- **Columns retained:** 9 (core schema columns)
- **Cleaned file:** `eventlog_cleaned.parquet`

## Remaining Ambiguities

1. **5 failed activity instances** (`lifecycle:state = failure`): These represent preconditions not met (HTTP 418) or authorization failures (HTTP 401). They should be excluded from service-time statistics but retained for failure analysis.
2. **Resource suffixes** (`_1` / `_2`): Denote shop-floor instances (e.g., `vgr_1` and `vgr_2` are two Vertical Gantry Robots). Resources with the same prefix belong to the same resource type.
3. **Activity naming** (`/prefix/activity`): The prefix (e.g., `/vgr/`, `/hbw/`) indicates the resource type, while the suffix describes the action. This is consistent with the `org:resource` column.
