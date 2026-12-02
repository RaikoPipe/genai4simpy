# Column Mapping Report — fischertechnik_lab_C event log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Rows | 1,137 |
| Columns | 20 (12 kept after cleaning) |
| Time span | 2021-07-01 18:48:23 → 20:19:24 UTC (~91 min) |
| Activity instances | 379 (each exactly 3 rows: `scheduled` → `start` → `complete`) |
| Cases (workpieces/orders) | 37 |
| Activities | 21 |
| Resources | 15 |
| Outcomes | 374 success, 5 failure (3× HTTP 418 precondition not met, 2× HTTP 401 not authorised) |
| Missing values | 5,250 (23.1%) — all structural (fields only populated on specific lifecycle rows), no missing key values |
| Duplicate rows | 0 |

## 2. Column Inventory & Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (row time) | Event time; on `start` rows = service start | Yes | Keep (start_col) |
| `operation_end_time` | Timestamp when the operation's service ends | Service end; service time = this − `time:timestamp` on the `start` row | Yes | Keep (end_col) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | Lifecycle column (3-row layout) | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column on `complete` rows | Yes | Keep (state_col) |
| `identifier:id` | Unique id of one activity instance (links its 3 rows) | Instance id | Yes | Keep (instance_col) |
| `case` | Workpiece/order id (e.g. `WF_103_24`) | Case id | Yes | Keep (case_col) |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | Yes | Keep (activity_col) |
| `org:resource` | Executing machine (e.g. `vgr_1`; suffix `_1`/`_2` = shop floor) | Resource | Yes | Keep (resource_col) |
| `process_model_id` | Product variant / workflow model (WF_101…WF_1107, 9 values) | Variant | Yes | Keep (variant_col) |
| `planned_operation_time` | Nominal (planned) duration of the activity, not observed | Planned duration | Yes | Keep |
| `parameters` | Activity parameters (start/end positions, slot, NFC flag); 1 missing on a `start` row | Activity parameters | Yes | Keep |
| `response_status_code` | HTTP status on `complete` rows: 200 ok, 418 precondition not met, 401 not authorised | Failure detail | Yes | Keep |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant instance id | No | Drop |
| `case:concept:name` | Identical to `case` (verified: 100% equal) | Redundant | No | Drop |
| `SubProcessID` | UUID of the workflow subprocess; 760 missing (only on `start` rows) | Redundant process linkage | No | Drop |
| `current_task` | Free-text task description; 765 missing | Redundant description | No | Drop |
| `requested_service_url` | REST URL of the service request (resource/params already in other columns) | Redundant | No | Drop |
| `unsatisfied_condition_description` | Detail of failed precondition checks (NFC/light-barrier); 1,122 missing | Failure detail, redundant with `response_status_code` | No | Drop |
| `human_workstation_green_button_pressed` | Sparse flag (51 non-null, all on `/hw/human_review` rows); explicitly not needed | Not needed | No | Drop |
| `complete_service_time` | Duration scheduled → complete (includes queueing); 758 missing (only on `complete` rows) | Derivable from timestamps | No | Drop |

## 3. Log Schema (confirmed via `set_log_schema`)

Layout: **lifecycle** — one activity instance = 3 rows linked by `identifier:id`.

| Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` |
| end_col | `operation_end_time` |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value (queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (service end) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `success` |
| failure_values | `failure` |

Verification results: 379 instances, 37 cases, 21 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times fully observable); no missing end times; no warnings. Sample instance: `WF_101_25 / /hbw/unload @ hbw_2` — enabled t=0.0 s, start t=3.5 s, end t=54.7 s, success.

Semantics notes:
- **Service time** = `operation_end_time` − `time:timestamp` on the `start` row (observed 0–185 s, mean ≈ 31 s).
- **Queueing delay** = `time:timestamp`(`start` row) − `time:timestamp`(`scheduled` row).
- `planned_operation_time` is the nominal duration, not the observed one.
- A failed operation (state `failure`) is retried as a **new activity instance** of the same case (e.g. up to 4 instances of `/vgr/pick_up_and_transport` per case observed).
- 7 instances have ~0 s service time on the `start` row (incl. all 5 failures and 2 `/hw/human_review`); their `operation_end_time` equals the start-row timestamp — consistent with immediate rejection / no service performed.

## 4. Excluded Columns

`event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `requested_service_url`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`, `complete_service_time` — all redundant, derivable, or explicitly not needed (see table above).

## 5. Cleaning Summary

- Dropped 8 columns (list above).
- Dropped 0 rows for missing key values (none missing in `case`, `identifier:id`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`).
- No duplicate rows removed (0 present).
- Result: 1,137 rows × 12 columns → `work_files/eventlog_cleaned.parquet`.

## 6. Decisions & Remaining Ambiguities

1. **`case` vs `case:concept:name`**: verified identical in all 1,137 rows; kept `case`, dropped the duplicate.
2. **`event_id` vs `identifier:id`**: both 1:1 with instances; kept `identifier:id` (matches the documented lifecycle linkage), dropped `event_id`.
3. **`complete_service_time`**: dropped as derivable (scheduled → complete span); queueing + service can be recomputed from the three row timestamps.
4. **`unsatisfied_condition_description`**: dropped as failure detail is already captured by `response_status_code` (418/401); the free-text condition dumps are not simulation-relevant.
5. **`parameters` has 1 missing value** (on a `start` row of one instance); the same instance's `scheduled`/`complete` rows carry it, so no information is lost — no rows dropped.
6. **`human_workstation_green_button_pressed`**: sparse (51 non-null, all `/hw/human_review`); per context, not needed — dropped.
7. **Timestamps** are ISO-8601 strings with mixed precision (some without microseconds); parsed with `format='ISO8601'`. No ambiguity remains.
