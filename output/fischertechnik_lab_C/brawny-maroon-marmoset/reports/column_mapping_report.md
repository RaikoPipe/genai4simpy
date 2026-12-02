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
| Activity instances | 379 (each spans 3 lifecycle rows) |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:25 (~5,462 s ≈ 91 min) |
| Failed instances | 5 out of 379 (1.3%) |

The log uses a **lifecycle layout**: each activity execution produces up to 3 rows
(`scheduled`, `start`, `complete`) linked by `identifier:id`.

---

## Column Mapping Table

| Column | Data Type | Meaning | Simulation Role | Sim-Relevant | Level | Action |
|---|---|---|---|---|---|---|
| `case` | str | Workpiece/order identifier (e.g. `WF_103_24`) | Case ID | **Required** | Case | Keep |
| `concept:name` | str | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | **Required** | Activity | Keep |
| `org:resource` | str | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | **Required** | Activity | Keep |
| `time:timestamp` | str (ISO 8601) | Timestamp of the lifecycle event | Event time (enabled/start/complete) | **Required** | Row | Keep |
| `operation_end_time` | str (ISO 8601) | Absolute end of service on the resource | Service end timestamp | **Required** | Row | Keep |
| `lifecycle:transition` | str | Lifecycle phase: `scheduled`, `start`, `complete` | Lifecycle marker | **Required** | Row | Keep |
| `lifecycle:state` | str | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome indicator | **Required** | Row | Keep |
| `identifier:id` | str | Unique activity execution ID (e.g. `a_26595`) | Instance link (groups 3 lifecycle rows) | **Required** | Activity | Keep |
| `event_id` | int | Numeric event identifier (groups 3 rows per instance) | Instance link (alternative) | Informative | Activity | Keep |
| `process_model_id` | str | Product variant / workflow model (e.g. `WF_103`) | Variant | **Required** | Case | Keep |
| `planned_operation_time` | str (timedelta) | Nominal planned duration (e.g. `0 days 00:00:46`) | Planned service time | Informative | Activity | Keep |
| `response_status_code` | float | HTTP status on complete rows: 200 (OK), 418 (precondition), 401 (unauthorized) | Failure detail | Informative | Row | Keep |
| `requested_service_url` | str | Full REST API URL with query params | Redundant (resource + params already captured) | Irrelevant | Row | **Dropped** |
| `parameters` | str (JSON) | Activity parameters (positions, NFC flags, sizes) | Redundant detail | Irrelevant | Row | **Dropped** |
| `case:concept:name` | str | Duplicate of `case` column | Redundant | Irrelevant | Case | **Dropped** |
| `SubProcessID` | str (UUID) | Internal subprocess UUID (66.8% missing) | No simulation use | Irrelevant | Activity | **Dropped** |
| `current_task` | str | Human-readable task description (67.3% missing) | No simulation use | Irrelevant | Activity | **Dropped** |
| `complete_service_time` | str (timedelta) | Duration from scheduled → complete (includes queueing) | Derived metric (not raw timestamp) | Irrelevant | Activity | **Dropped** |
| `human_workstation_green_button_pressed` | float | Binary flag for HW green button (95.5% missing) | No simulation use | Irrelevant | Row | **Dropped** |
| `unsatisfied_condition_description` | str | Error details for precondition failures (98.7% missing) | Diagnostic only | Irrelevant | Row | **Dropped** |

---

## Log Schema

The log follows a **lifecycle layout** with three transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| `case_col` | `case` | Workpiece identifier |
| `activity_col` | `concept:name` | Activity name |
| `resource_col` | `org:resource` | Executing machine |
| `variant_col` | `process_model_id` | Product variant |
| `lifecycle_col` | `lifecycle:transition` | `scheduled` / `start` / `complete` |
| `instance_col` | `identifier:id` | Links the 3 rows of one activity instance |
| `start_col` | `time:timestamp` | Timestamp of `start` row (service begins) |
| `end_col` | `operation_end_time` | Absolute service end time |
| `enabled_value` | `scheduled` | Queue entry / request time (from `time:timestamp` on scheduled row) |
| `start_value` | `start` | Service start |
| `complete_value` | `complete` | Service completion |
| `state_col` | `lifecycle:state` | Outcome: `success` or `failure` |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Derived Timing

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row)
- **Waiting time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)
- **Queue time** = `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row)
  (equivalent to `complete_service_time`, which was dropped as redundant)
- **Planned service time** = `planned_operation_time` (nominal, not observed)

### Failure Handling

- 5 out of 379 activity instances ended with `lifecycle:state = "failure"`.
- Failure codes: `response_status_code = 418` (precondition not met, 3 cases) or `401` (not authorised, 2 cases).
- A retry of a failed operation appears as a **new activity execution** (new `identifier:id`) of the same case.

---

## Excluded Columns (8 dropped)

| Column | Reason |
|---|---|
| `requested_service_url` | Redundant: resource name and parameters already captured in dedicated columns |
| `parameters` | Redundant JSON detail; not needed for simulation |
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | Internal UUID with 66.8% missing; no simulation relevance |
| `current_task` | Human-readable description with 67.3% missing; no simulation relevance |
| `complete_service_time` | Derived metric (scheduled→complete duration); computable from timestamps |
| `human_workstation_green_button_pressed` | Sparse (95.5% missing); not needed for simulation |
| `unsatisfied_condition_description` | Diagnostic error text (98.7% missing); not needed for simulation |

---

## Cleaning Summary

- **Rows removed**: 0 (no missing values in key columns; no duplicate rows)
- **Columns removed**: 8 (irrelevant/redundant columns dropped)
- **Columns retained**: 12

---

## Remaining Ambiguities

None. The lifecycle structure is clean: every activity instance has exactly 3 rows
(`scheduled`, `start`, `complete`), all key columns are fully populated, and the
schema validation returned no warnings.
