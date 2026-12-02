# Column Mapping Report

## Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 12 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:52 (~91 min) |
| Failed instances | 5 (1.3%) |
| Successful instances | 374 (98.7%) |

## Log Layout

**Lifecycle layout** — each activity instance produces up to 3 rows:
`scheduled` → `start` → `complete`, linked by `identifier:id`.

## Column Mapping Table

| Column | Semantic Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time (scheduled, start, complete) | ✅ |
| `operation_end_time` | Service completion timestamp | End of service time (paired with `time:timestamp` on 'start' row) | ✅ |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Determines which timestamp role each row plays | ✅ |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | Outcome column (success vs. failure on 'complete' row) | ✅ |
| `identifier:id` | Activity instance ID (e.g. `a_26648`) | Links the 3 lifecycle rows of one activity instance | ✅ |
| `case` | Workpiece / order ID (e.g. `WF_104_17`) | Case identifier | ✅ |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity / task type | ✅ |
| `org:resource` | Executing machine (e.g. `hbw_2`, `vgr_1`) | Resource / server | ✅ |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`) | Variant / routing key | ✅ |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Reference duration (not observed service time) | ✅ |
| `complete_service_time` | Wall-clock time scheduled→complete (includes queueing) | Diagnostic only (not used for service time) | ⚠️ |
| `response_status_code` | HTTP status on complete row: 200, 401, 418 | Failure detail (200=OK, 418=precondition, 401=unauthorized) | ⚠️ |

## Log Schema

| Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` |
| `end_col` | `operation_end_time` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

**Service time** = `operation_end_time` − `time:timestamp` (on the 'start' row).
**Waiting time** = `time:timestamp` (on 'start' row) − `time:timestamp` (on 'scheduled' row).

## Excluded Columns

| Column | Reason |
|---|---|
| `event_id` | Internal event identifier; not needed for simulation |
| `case:concept:name` | Duplicate of `case` column |
| `SubProcessID` | UUID sub-process identifier; not simulation-relevant |
| `current_task` | Human-readable task description; sparse (765 missing) |
| `parameters` | Activity parameters (positions, slots); sparse (1 missing), not needed for core simulation |
| `requested_service_url` | Full HTTP URL with query params; redundant with activity + resource |
| `human_workstation_green_button_pressed` | Sparse binary (1086 missing); not needed |
| `unsatisfied_condition_description` | Error details for failures; sparse (1122 missing), diagnostic only |

## Cleaning Summary

- **Columns dropped**: 8 (see Excluded Columns above)
- **Rows removed**: 0 (no missing values in key columns, no duplicates)
- **No data loss**: All 379 activity instances and 1,137 lifecycle rows preserved

## Simulation Time Window

| Parameter | Value |
|---|---|
| `t0` (earliest event) | 2021-07-01T18:48:23.227456+00:00 |
| `T` (latest event) | 2021-07-01T20:19:52.734000+00:00 |
| Duration | ~5,461.5 seconds (~91.0 minutes) |

## Remaining Ambiguities / Assumptions

1. **`complete_service_time`** spans scheduled→complete and includes queueing delay. It is retained for diagnostics but not used as the service time in simulation (service time = `operation_end_time` − `time:timestamp` on 'start' row).
2. **`response_status_code`** is only populated on 'complete' rows (758 missing on scheduled/start rows). Codes 418 and 401 correspond to the 5 failed instances.
3. **Retries**: A failed operation may be retried as a new activity instance of the same case. This is naturally captured by the lifecycle layout.
4. **Resource suffixes** (`_1`, `_2`) denote shop floor instances (e.g., `hbw_1` and `hbw_2` are two High Bay Warehouses).
