# Column Mapping Report — Fischertechnik Lab Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows | 576 (192 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 11 after cleaning |
| Cases (workpieces/orders) | 18 |
| Activities | 20 distinct `concept:name` values |
| Resources | 15 distinct `org:resource` values |
| Product variants | 9 `process_model_id` values (WF_101…WF_1107) |
| Outcomes | 184 success, 8 failure (7× status 418, 1× status 401) |
| Missing values | 2,629 cells (22.8%) — all in lifecycle-specific or auxiliary columns, none in key columns |
| Duplicate rows | 0 |

**Time window:** 2021-07-06 15:08:27.914751+00:00 → 2021-07-06 16:01:31.117000+00:00 (≈ 53 min, T = 3183.2 s).

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (request / start / complete) | Timestamps: request time on `scheduled` row, service start on `start` row, service end on `complete` row | Yes | Keep (schema: start_col) |
| `operation_end_time` | Service end time (repeated on all 3 rows of an instance; equals `time:timestamp` of the `complete` row) | Service end timestamp | Yes | Keep (schema: end_col) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` (192 each) | Lifecycle transition column | Yes | Keep (schema: lifecycle_col) |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column | Yes | Keep (schema: state_col) |
| `identifier:id` | Unique id of one activity instance (e.g. `a_33003`); links its 3 rows | Instance id | Yes | Keep (schema: instance_col) |
| `case` | Workpiece/order id (e.g. `WF_104_20`); 18 cases | Case id | Yes | Keep (schema: case_col) |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`, `/ov/burn`); 20 values | Activity | Yes | Keep (schema: activity_col) |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`); suffix `_1`/`_2` = shop floor | Resource | Yes | Keep (schema: resource_col) |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`); 9 values | Variant | Yes | Keep (schema: variant_col) |
| `planned_operation_time` | Nominal (planned) duration of the activity, e.g. `0 days 00:00:47` | Planned duration (not observed) | Yes | Keep |
| `response_status_code` | HTTP status on `complete` row: 200 = OK, 418 = precondition not met, 401 = not authorised | Failure detail | Yes | Keep |
| `event_id` | Integer id, 1:1 with `identifier:id` (redundant) | Redundant identifier | No | Drop |
| `case:concept:name` | Duplicate of `case` (identical values) | Redundant | No | Drop |
| `SubProcessID` | UUID present only on `start` rows (191/192; 1 missing) | Internal engine id | No | Drop |
| `current_task` | Free-text task description, only on `start` rows (186/192) | Documentation | No | Drop |
| `requested_service_url` | REST URL of the service request (resource, start/end positions, business_key) | Redundant with resource/activity/parameters | No | Drop |
| `parameters` | Service parameters as nested string (positions, slot, nfc flag) | Detail not needed at this level | No | Drop |
| `complete_service_time` | Duration scheduled → complete (includes queueing); only on `complete` rows | Derived (recomputable from timestamps) | No | Drop |
| `human_workstation_green_button_pressed` | Sparse flag (42 rows, human-workstation activities only) | Not needed per context | No | Drop |
| `unsatisfied_condition_description` | Detail of failed preconditions, only on the 8 failed instances | Failure detail (redundant with status code for mapping) | No | Drop |

## 3. Log Schema (confirmed via `set_log_schema`)

Layout: **lifecycle** — one activity instance = 3 rows linked by `identifier:id`.

| Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` (service start = timestamp of the `start` row) |
| end_col | `operation_end_time` (service end; equals `time:timestamp` of the `complete` row) |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value | `scheduled` (request queued at resource) |
| start_value | `start` |
| complete_value | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verified: 192 instances, 18 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable); 0 missing end times; state counts 184 success / 8 failure; no warnings.

**Window:** `t0 = 2021-07-06T15:08:27.914751+00:00`, `T = 3183.2 s` (end 2021-07-06T16:01:31.117000+00:00).

## 4. Excluded Columns

Dropped (9): `event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `requested_service_url`, `parameters`, `complete_service_time`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`.

## 5. Cleaning Summary

- Dropped 9 non-simulation columns (see above).
- Dropped 0 rows for missing key values (no missing values in `identifier:id`, `case`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`).
- Dropped 0 duplicate rows (none present).
- Result: 576 rows × 11 columns → `eventlog_cleaned.parquet`.

## 6. Assumptions & Remaining Ambiguities

1. **`operation_end_time` semantics:** On `scheduled` rows it equals `time:timestamp + planned_operation_time` (a projected end), not the actual end; on `start` and `complete` rows it equals the actual service end (verified: `start.operation_end_time == complete.time:timestamp` for all 192 instances). The schema therefore reads the end from the `complete` row, which is unambiguous.
2. **`complete_service_time`** is the scheduled→complete span (includes queueing); it deviates from the raw timestamp span by up to ~31 s on a few instances (likely internal clocking of the end event). It was dropped as derived; observed service time = `operation_end_time − time:timestamp` on the `start` row, per the authoritative context.
3. **Retries:** 8 failed instances (7× 418, 1× 401). Some cases contain multiple instances of the same activity (e.g. `/vgr/pick_up_and_transport` up to 5× per case), which are legitimate repeated workflow steps and/or retries; they are kept as distinct instances, consistent with the context ("a retry appears as a new activity instance of the same case").
4. **`SubProcessID`** has 1 missing value on a `start` row; irrelevant since the column is dropped.
5. **`human_workstation_green_button_pressed`** is sparse (42 rows) and declared not needed per context; dropped.
6. Resource suffix `_1`/`_2` denotes the shop floor; both floors are present in the log (e.g. `vgr_1`/`vgr_2`, `hbw_1`/`hbw_2`, `mm_1`/`mm_2`).
