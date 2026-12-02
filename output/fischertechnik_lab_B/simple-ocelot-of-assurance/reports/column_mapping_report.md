# Column Mapping Report — Fischertechnik Lab B Event Log

## 1. Dataset Summary

- **File**: `work_files/eventlog.parquet` (cleaned: `work_files/eventlog_cleaned.parquet`)
- **Shape**: 1,383 rows × 20 columns (13 columns after cleaning)
- **Time span**: 2021-06-30 15:24:34 → 17:03:37 UTC (~99 min, single shift)
- **Structure**: lifecycle layout — each activity instance appears as exactly 3 rows linked by `identifier:id`: `scheduled` (request queued at resource) → `start` (service begins) → `complete` (service ends). 461 instances × 3 = 1,383 rows; every instance has all three transitions in order (verified).
- **Cases**: 38 workpieces/orders (`case`, e.g. `WF_101_13`)
- **Variants**: 9 product variants / workflow models (`process_model_id`: WF_101…WF_105, WF_108, WF_109, WF_1106, WF_1107)
- **Activities**: 20 (`concept:name`, e.g. `/hbw/unload`, `/ov/burn`, `/hw/human_review`)
- **Resources**: 15 machines (`org:resource`), suffix `_1`/`_2` = shop floor: dm_2, hbw_1/2, hw_1, mm_1/2, ov_1/2, pm_1, sm_1/2, vgr_1/2, wt_1/2
- **Outcomes**: 452 success / 9 failure (failures carry `response_status_code` 418 = precondition not met, 401 = not authorised; a retry appears as a new instance of the same case)
- **Data quality**: no fully duplicate rows; missingness is structural (columns populated only on specific lifecycle rows), not random.

## 2. Column Mapping

| Column | Type | Meaning | Example values | Sim-Relevance | Classification | Action |
|---|---|---|---|---|---|---|
| `time:timestamp` | datetime (ISO8601 str) | Event time of the lifecycle row: queue entry (scheduled), service start (start), service end (complete) | `2021-06-30 15:24:34.013477+00:00` | Request/start/end timestamps | **key** | keep |
| `operation_end_time` | datetime (ISO8601 str) | Machine-side end of the operation. On `start` rows: service end → **service time = `operation_end_time` − `time:timestamp` (start row)**. On `complete` rows: equals `time:timestamp` for 418/461 instances; on 43 instances it lags `time:timestamp` by up to ~31 s (post-service machine finalisation). On `scheduled` rows: not a reliable timestamp (varies, no consistent relation to other times) — do not use | `2021-06-30 15:25:29.926000+00:00` | Service end (start rows only) | **key** | keep |
| `lifecycle:transition` | categorical | Lifecycle stage of the row: `scheduled` / `start` / `complete` (461 each) | `start` | Lifecycle column | **key** | keep |
| `lifecycle:state` | categorical | Row state: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | `success` | Outcome column | **key** | keep |
| `identifier:id` | str | Activity-instance id linking the 3 rows of one execution (461 unique) | `a_13068` | Instance key | **key** | keep |
| `case` | str | Workpiece/order id (38 unique); prefix = variant, suffix = order number | `WF_101_13` | Case id | **key** | keep |
| `concept:name` | str | Activity name (20 unique) | `/hbw/unload` | Activity | **key** | keep |
| `org:resource` | str | Executing machine; `_1`/`_2` = shop floor (15 unique) | `hbw_2` | Resource | **key** | keep |
| `process_model_id` | str | Product variant / workflow model (9 unique) | `WF_101` | Variant | **key** | keep |
| `planned_operation_time` | timedelta str | **Nominal (planned)** duration of the activity, not observed; constant per activity (a few activities have 2 values, e.g. `/mm/drill` 12 s vs 22 s — likely parameter-dependent) | `0 days 00:03:42` | Planned duration | **parameter** | keep |
| `parameters` | str (nested dict) | Activity parameters (positions, slot, nfc flag, burn size/thickness, drill quantity/size); 1 missing (a `complete` row) | `{'value': None, 'children': [('parameter_hbw_slot', 'hbw_2_automatic_pos'), …]}` | Activity parameters | **parameter** | keep |
| `response_status_code` | float | HTTP status on `complete` rows only: 200 = ok, 418 = precondition not met, 401 = not authorised; missing on scheduled/start rows | `418.0` | Failure detail | **parameter** | keep |
| `complete_service_time` | timedelta str | Total elapsed scheduled → complete (queueing + service + finalisation); on `complete` rows only; equals `operation_end_time(complete) − time:timestamp(scheduled)` for all 461 instances | `0:00:57.015523` | Derived total time | **metadata** | keep |
| `case:concept:name` | str | Identical to `case` in every row (verified) | `WF_101_13` | Redundant | **ignore** | dropped |
| `SubProcessID` | str (UUID) | Orchestrator sub-process id; present only on `start` rows (459/461); internal, not needed for simulation | `7570de06-…` | Internal id | **ignore** | dropped |
| `current_task` | str | Free-text description of the task; present only on `start` rows (62 variants) | `picking up and transporting the workpiece from the oven to the milling_machine` | Redundant text | **ignore** | dropped |
| `human_workstation_green_button_pressed` | float 0/1 | Green-button flag on `/hw/human_review` rows only (87 non-null); sparse, not needed per project context | `1.0` | Not needed | **ignore** | dropped |
| `unsatisfied_condition_description` | str | Failure detail (which precondition failed); present only on the 9 failed `complete` rows | `{'0': {'satisfied': False, 'url': …hbw/state_of_resource…}}` | Failure detail (redundant with status code) | **ignore** | dropped |
| `requested_service_url` | str | Full HTTP request URL incl. resource/slot/position query params; 144 unique; params already in `parameters` | `http://136.199.130.208:5000/hbw/store_empty_bucket?resource=hbw_2&…` | Redundant | **ignore** | dropped |
| `event_id` | int | Row-group id, 1:1 with `identifier:id` (461 unique) | `1358` | Redundant id | **ignore** | dropped |

## 3. Log Schema (confirmed via `set_log_schema`)

- **Layout**: lifecycle (one row per lifecycle transition)
- **case_col**: `case` · **activity_col**: `concept:name` · **resource_col**: `org:resource` · **variant_col**: `process_model_id`
- **lifecycle_col**: `lifecycle:transition` · **instance_col**: `identifier:id`
- **enabled_value** (queue entry): `scheduled` · **start_value**: `start` · **complete_value**: `complete`
- **start_col**: `time:timestamp` · **end_col**: `operation_end_time`
- **state_col**: `lifecycle:state` · success: `["success"]` · failure: `["failure"]`

Verifier result: 461 instances, 38 cases, 20 activities, 15 resources, horizon T ≈ 5943.7 s, `enabled_observed_frac = 1.0` (waiting times fully observable), no missing ends, no warnings. Sample instance: case `WF_101_13`, `/hbw/unload` on `hbw_2`, enabled 0.0 s → start 3.56 s → end 55.91 s, success.

**Time semantics (verified against the data)**
- Service time = `operation_end_time` − `time:timestamp` on the **start** row (min 0 s, max 218.7 s, no negatives).
- `complete_service_time` = scheduled → complete, i.e. queueing + service + finalisation (equals `operation_end_time(complete) − time:timestamp(scheduled)` for all 461 instances).
- `planned_operation_time` is the nominal duration, not the observed one (observed mean ≈ planned − 21 s; 6 `/hw/human_review` instances have 0 s observed service time — likely immediate/no-wait reviews).
- Retries of failed operations appear as new instances of the same case (40 case/activity pairs have >1 instance).

## 4. Excluded Columns

Dropped (7): `case:concept:name` (duplicate of `case`), `SubProcessID` (internal UUID), `current_task` (free text), `human_workstation_green_button_pressed` (sparse, not needed), `unsatisfied_condition_description` (failure detail, redundant with `response_status_code`), `requested_service_url` (redundant with `parameters`), `event_id` (1:1 with `identifier:id`).

## 5. Cleaning Summary

- Rows before/after: 1,383 / 1,383 (no rows dropped — no missing key values, no duplicate rows; all missingness is structural per lifecycle row).
- Columns before/after: 20 / 13.
- Output: `work_files/eventlog_cleaned.parquet`.

## 6. Assumptions & Remaining Ambiguities

1. **`operation_end_time` on `scheduled` rows** has no consistent relation to any other timestamp (not equal to planned horizon, start, or complete times). It is treated as unreliable outside `start`/`complete` rows; the schema uses it only as the end column of the start row (service end) and of the complete row (final end).
2. **`operation_end_time` on `complete` rows** lags `time:timestamp` by up to ~31 s on 43 instances (all `success`/`failure` complete rows where the machine reported a later finalisation). The schema's `end` for an instance is taken from the start row's `operation_end_time` (service end); the complete row's `operation_end_time` is the final machine end. Downstream tools should use the start-row service time for service-time analysis.
3. **`planned_operation_time`** has two values for a few activities (e.g. `/mm/drill` 12 s/22 s, `/sm/sort` 11 s/12 s, `/vgr/pick_up_and_transport` 40/46/47 s) — assumed parameter-dependent (e.g. distance, drill quantity/size); the exact parameter mapping is left to the parameter-extraction phase.
4. **`case:concept:name`** was assumed redundant with `case` (verified identical in all 1,383 rows) and dropped.
5. **`human_workstation_green_button_pressed`** dropped per project context ("sparse and not needed"); it is only populated on `/hw/human_review` rows.
6. Timestamps are stored as ISO8601 strings with mixed microsecond precision; parse with `format='ISO8601'`, UTC.
