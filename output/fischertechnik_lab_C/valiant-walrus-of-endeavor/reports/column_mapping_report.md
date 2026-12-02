# Column Mapping Report — Fischertechnik Lab C Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows | 1,137 (379 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 13 after cleaning |
| Time span | 2021-07-01 18:48:23 → 20:19:24 UTC (~91 min) |
| Cases (workpieces/orders) | 37 |
| Activity instances | 379 (374 success, 5 failure) |
| Activities | 21 |
| Resources (machines) | 15 |
| Product variants (process models) | 9 |
| Duplicate rows | 0 |
| Missing values | 5,250 (23.1%) — all in sparse, lifecycle-scoped columns (see §4) |

The log is a **lifecycle layout**: every activity instance appears as exactly three rows linked by `identifier:id` — `scheduled` (request queued at resource), `start` (service begins), `complete` (service ends; outcome in `lifecycle:state`). Verified: all 379 instances have exactly 3 rows, one `event_id`, one case, one activity, one resource.

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event time of the lifecycle row (ISO8601, UTC). On `start` rows = service start; on `scheduled` rows = queue entry; on `complete` rows = completion log time. | Timestamp (service start / request / completion per lifecycle row) | Yes | Keep — schema `start_col` |
| `operation_end_time` | On `start` rows: actual service end time (verified: `complete` row's `operation_end_time` − `start` row's `time:timestamp` ≥ 0 for all 379 instances; equals `complete_service_time` + queue time). On other rows: response/processing time of that row (≈ row timestamp). | Timestamp (service end) | Yes | Keep — schema `end_col` |
| `lifecycle:transition` | Lifecycle stage of the row: `scheduled` (379), `start` (379), `complete` (379). | Lifecycle column | Yes | Keep — schema `lifecycle_col` |
| `lifecycle:state` | Row state: `assigned` (scheduled rows), `inProgress` (start rows), `success`/`failure` (complete rows). | Outcome column | Yes | Keep — schema `state_col` |
| `identifier:id` | Activity-instance id (e.g. `a_30512`); links the 3 rows of one instance. Retries of a failed operation are new instances with new ids. | Instance id | Yes | Keep — schema `instance_col` |
| `event_id` | Integer id, 1:1 with `identifier:id` (379 unique). Redundant. | — | No | Drop |
| `case` | Workpiece/order id (e.g. `WF_105_19`); 37 unique; prefix = process model. | Case id | Yes | Keep — schema `case_col` |
| `case:concept:name` | Identical to `case` in all 1,137 rows (verified). Redundant. | — | No | Drop |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`); 21 unique. | Activity | Yes | Keep — schema `activity_col` |
| `org:resource` | Executing machine (e.g. `mm_1`, `hbw_2`); 15 unique; suffix `_1`/`_2` = shop floor. | Resource | Yes | Keep — schema `resource_col` |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`); 9 unique; 1:1 with case prefix. | Variant | Yes | Keep — schema `variant_col` |
| `planned_operation_time` | Nominal (planned) duration per activity (timedelta string, e.g. `0 days 00:00:46`); constant per activity (22 distinct values). Not the observed duration. | Planned duration | Yes | Keep |
| `parameters` | Activity parameters as nested dict string (start/end positions, slot, quantity, NFC flag); 1 missing (the `/sm/sort` start row). | Activity parameters (routing/positioning detail) | Yes (context) | Keep |
| `response_status_code` | HTTP status on `complete` rows only: 200 (374), 418 = precondition not met (3), 401 = not authorised (2). | Failure detail | Yes | Keep |
| `complete_service_time` | Total elapsed scheduled → complete (queue + service), on `complete` rows only; verified equal to `operation_end_time(complete) − time:timestamp(scheduled)` for all 379. | Derived duration (redundant but useful for validation) | Yes (validation) | Keep |
| `SubProcessID` | UUID of the workflow subprocess; missing on all `scheduled`/`complete` rows, present on 377 `start` rows. Redundant with `concept:name` + `process_model_id`. | — | No | Drop |
| `current_task` | Free-text task description; missing on all `scheduled`/`complete` rows and 7 `start` rows. Redundant with `concept:name` + `parameters`. | — | No | Drop |
| `requested_service_url` | REST URL of the service call (resource, positions, business key); fully derivable from `concept:name`, `org:resource`, `parameters`, `process_model_id`. | — | No | Drop |
| `human_workstation_green_button_pressed` | 0/1 flag, only on the 17 `/hw/human_review` instances (15×1, 2×0); sparse, not needed per context. | — | No | Drop |
| `unsatisfied_condition_description` | Failure diagnostics (NFC/light-barrier precondition details or exception text); present only on the 5 failed instances (all 3 rows each). | Failure diagnostics (context) | No (failure detail already in `response_status_code`) | Drop |

## 3. Log Schema (confirmed via `set_log_schema`)

- **Layout:** lifecycle (3 rows per activity instance)
- **case_col:** `case`
- **activity_col:** `concept:name`
- **resource_col:** `org:resource`
- **variant_col:** `process_model_id`
- **start_col:** `time:timestamp` (service start on `start` rows)
- **end_col:** `operation_end_time` (service end, taken from the `start` row)
- **lifecycle_col:** `lifecycle:transition`
- **instance_col:** `identifier:id`
- **enabled_value:** `scheduled` (queue entry)
- **start_value:** `start`
- **complete_value:** `complete`
- **state_col:** `lifecycle:state`, success = `success`, failure = `failure`

Verification result: 379 instances, 37 cases, 21 activities, 15 resources, `enabled_observed_frac = 1.0`, `end_missing = 0`, no warnings. Sample instances show consistent queue → start → end ordering (e.g. `WF_101_25 /hbw/unload @ hbw_2`: enabled 0.0 s, start 3.5 s, end 54.7 s).

**Derived time semantics (verified against data):**
- Queue time = `time:timestamp(start row) − time:timestamp(scheduled row)` (min 1.45 s, max 17.2 min, mean 53.3 s; all ≥ 0).
- Actual service time = `operation_end_time(start row) − time:timestamp(start row)` (min 0.03 s, max 3.06 min, mean 33.6 s; all ≥ 0).
- `complete_service_time` = queue + service (scheduled → complete), matches `operation_end_time(complete row) − time:timestamp(scheduled row)` for all 379 instances.
- `planned_operation_time` is the nominal duration (constant per activity), not observed.

## 4. Excluded Columns (7)

`case:concept:name` (duplicate of `case`), `event_id` (1:1 with `identifier:id`), `SubProcessID` (sparse, redundant), `current_task` (sparse free text, redundant), `requested_service_url` (derivable), `human_workstation_green_button_pressed` (sparse, not needed), `unsatisfied_condition_description` (failure diagnostics; status code retained).

## 5. Cleaning Summary

- Dropped 7 non-simulation-relevant columns (above).
- No rows dropped: no missing values in any key column (`case`, `identifier:id`, `concept:name`, `org:resource`, timestamps, lifecycle columns all 100% complete); no duplicate rows.
- Result: 1,137 rows × 13 columns → `eventlog_cleaned.parquet`.

## 6. Decisions & Remaining Ambiguities

1. **`operation_end_time` is row-scoped, not instance-scoped.** On `start` rows it is the actual service end; on `scheduled`/`complete` rows it is the response time of that row (≈ row timestamp, up to ~33 s later). The schema therefore reads the service end from the `start` row. This is consistent with the context statement "Service time = operation_end_time − time:timestamp on the 'start' row".
2. **`complete_service_time` kept** although derivable — it is a ready-made validation target (scheduled → complete) and is complete on all 379 `complete` rows.
3. **Retries are separate instances** (new `identifier:id`), e.g. `/vgr/pick_up_and_transport` repeats up to 8× for case `WF_104_18`; the 5 failed instances (3× 418, 2× 401) are followed by successful retries of the same case+activity. No deduplication applied.
4. **`parameters` has 1 missing value** (the `/sm/sort` start row on `sm_2`); kept as-is since the column is not a key column.
5. **`lifecycle:state` values `assigned`/`inProgress`** are intermediate states on scheduled/start rows; only `success`/`failure` on `complete` rows are treated as outcomes.
6. Minor: `time:timestamp` has 1,136 unique values out of 1,137 (one microsecond collision between two rows of different instances) — no impact.
