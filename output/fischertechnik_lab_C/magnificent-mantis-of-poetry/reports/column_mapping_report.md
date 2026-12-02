# Column Mapping Report — fischertechnik_lab_C (magnificent-mantis-of-poetry)

## 1. Dataset Summary

- **Source:** `work_files/eventlog.parquet` (raw), cleaned → `work_files/eventlog_cleaned.parquet`
- **Shape:** 1,137 rows × 20 columns (raw); 1,137 rows × 15 columns (cleaned)
- **Layout:** lifecycle layout — each activity instance = 3 rows (`scheduled` → `start` → `complete`), linked by `identifier:id`
- **Instances:** 379 activity instances, all with exactly 3 transitions (verified)
- **Cases:** 37 work orders (`case`), each belonging to exactly one process model
- **Process models (variants):** 9 — WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107 (interleaved in one stream)
- **Activities:** 21, named as paths `/resource_prefix/activity` (e.g. `/ov/burn`, `/hbw/unload`, `/vgr/pick_up_and_transport`)
- **Resources:** 15 (hbw_1, hbw_2, vgr_1, vgr_2, wt_1, wt_2, mm_1, mm_2, sm_1, sm_2, ov_1, ov_2, dm_2, pm_1, hw_1)
- **Outcomes:** 374 success, 5 failure (all on `complete` rows)
- **Observation window:** 2021-07-01 18:48:23.227456+00:00 → 2021-07-01 20:19:24.734000+00:00 (horizon ≈ 5,461.5 s ≈ 91 min)

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO 8601, UTC) | Event time; service start on `start` rows, request/queue entry on `scheduled` rows | Yes | Keep (start_col) |
| `operation_end_time` | Timestamp when the operation physically ends (ISO 8601, UTC) | Service end; **actual_duration = operation_end_time − time:timestamp on the `start` row** | Yes | Keep (end_col) |
| `lifecycle:transition` | Transition type: `scheduled` (379), `start` (379), `complete` (379) | Lifecycle column | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | State: `assigned` (scheduled rows), `inProgress` (start rows), `success`/`failure` (complete rows) | Outcome column | Yes | Keep (state_col) |
| `identifier:id` | Activity-instance id (`a_XXXXX`), 379 unique, constant across the 3 rows of an instance | Instance link | Yes | Keep (instance_col) |
| `case` | Work-order id (`WF_XXX_NN`), 37 unique; prefix = process model | Case id | Yes | Keep (case_col) |
| `concept:name` | Activity path (21 unique, e.g. `/ov/burn`) | Activity name | Yes | Keep (activity_col) |
| `org:resource` | Executing resource (15 unique); 1–2 resources per activity (e.g. mm_1/mm_2, ov_1/ov_2) | Resource | Yes | Keep (resource_col) |
| `process_model_id` | Process model / product variant (9 unique); consistent per case | Variant | Yes | Keep (variant_col) |
| `planned_operation_time` | Target operation duration (timedelta string, 22 distinct values, constant per activity except mm/deburr, mm/drill, mm/mill, sm/sort, sm/transport, vgr & wt transport which vary by route) | Target duration (context for duration fitting) | Yes | Keep (context) |
| `complete_service_time` | Full response time scheduled→complete incl. queueing (timedelta string, on complete rows only); verified: `complete.operation_end_time − scheduled.time:timestamp == complete_service_time` exactly for all 379 instances | Actual response time (context) | Yes | Keep (context) |
| `parameters` | Service parameters as nested dict string (start/end positions, slot, nfc flag, temper intensity, quantity…); 1 missing (1 start row) | Routing/route context only — **not** used directly for routing | Yes | Keep (context) |
| `requested_service_url` | Full HTTP service URL incl. query params (resource, start, end, business_key, quantity…); 148 unique | Redundant with `parameters` + `org:resource`; useful for cross-checking | Yes | Keep (context) |
| `human_workstation_green_button_pressed` | 0/1 flag, only on `/hw/human_review` instances (17 instances × 3 rows); 15×1, 2×0 | Human-review trigger context | Yes | Keep (context) |
| `unsatisfied_condition_description` | Precondition check details / error text, only on the 5 failed instances | Failure-cause context | Yes | Keep (context) |
| `event_id` | Integer id, 379 unique, 1:1 with `identifier:id` (same grouping) | Redundant instance id | No | **Drop** |
| `case:concept:name` | Identical to `case` (verified equal on all rows) | Redundant | No | **Drop** |
| `SubProcessID` | UUID, 377 unique, only on `start` rows (2 missing); near-1:1 with instances | Redundant instance id | No | **Drop** |
| `current_task` | Free-text task description, only on `start` rows (5 missing) | Redundant with `concept:name` + `parameters` | No | **Drop** |
| `response_status_code` | HTTP status on complete rows: 200 (374), 418 (3), 401 (2); 1:1 with success/failure | Redundant with `lifecycle:state` | No | **Drop** |

## 3. Log Schema (confirmed via `set_log_schema`)

- **Layout:** lifecycle — one row per transition
- **case_col:** `case` · **activity_col:** `concept:name` · **resource_col:** `org:resource` · **variant_col:** `process_model_id`
- **start_col:** `time:timestamp` · **end_col:** `operation_end_time`
- **lifecycle_col:** `lifecycle:transition` · **instance_col:** `identifier:id`
- **enabled_value:** `scheduled` (queue entry / request) · **start_value:** `start` · **complete_value:** `complete`
- **state_col:** `lifecycle:state` · success: `["success"]` · failure: `["failure"]`
- **Activity path format:** `/<resource_prefix>/<activity>` (e.g. `/ov/burn`, `/hbw/unload`, `/vgr/pick_up_and_transport`)
- **Verified:** 379 instances × 3 transitions; `enabled_observed_frac = 1.0`; no missing end times; no warnings. Waiting times are observable (scheduled → start).

### Duration semantics (authoritative)
- **Actual duration** = `operation_end_time − time:timestamp` on the **`start` row** (service time only). Range 0 s – 3:05 s, median ≈ 32.2 s.
- **`complete_service_time`** = full response time scheduled→complete (includes queueing delay); equals `complete.operation_end_time − scheduled.time:timestamp` exactly for all 379 instances.
- **`planned_operation_time`** = target duration.
- Note: `operation_end_time` is *not* constant within an instance (it advances with each transition); only the `start` row's pair defines the service duration.

## 4. Observation Window

- **t0:** 2021-07-01T18:48:23.227456+00:00 (first `scheduled` event)
- **End:** 2021-07-01T20:19:24.734000+00:00 (last `complete` event)
- **Horizon:** 5,461.506544 s (≈ 91.0 min)
- Persisted in `reports/simulation_spec.json` under `window`.

## 5. Cleaning Summary

- Dropped 5 columns: `event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `response_status_code` (all redundant with kept columns).
- No rows dropped: no missing values in key columns (case, activity, resource, timestamps, instance id); no duplicate rows.
- Result: 1,137 rows × 15 columns → `work_files/eventlog_cleaned.parquet`.

## 6. Data-Quality Issues

1. **5 failed instances** (1.3%): 3× `/vgr/pick_up_and_transport` (HTTP 418, unsatisfied NFC precondition), 2× `/hbw/unload` (HTTP 401, "High Bay Warehouse does not contain any workpiece with the given business_key"). The 3 vgr failures were retried successfully later in the same case; the 2 hbw/unload failures aborted their cases.
2. **Truncated cases:** 3 cases contain only a single activity instance (WF_101_26, WF_101_28 — both the failed `/hbw/unload`; WF_1107_15 — one long `/hbw/unload` ending at the log end). Cases are therefore not complete end-to-end work orders; treat the log as a partial observation of a running system.
3. **Missing values in context columns** (expected, not errors): `SubProcessID`/`current_task` only on `start` rows; `response_status_code`/`complete_service_time` only on `complete` rows; `parameters` missing on 1 start row; `human_workstation_green_button_pressed` only on `/hw/human_review` rows.
4. **Timestamp format:** mixed ISO 8601 precision (some without microseconds) — parse with `format='ISO8601'`.
5. **`operation_end_time` on `scheduled` rows** is a future timestamp (the planned end at request time), not the actual end — do not use it for durations except on `start` rows.

## 7. DECISIONS (assumptions made autonomously)

1. **Instance key = `identifier:id`** (not `event_id`/`SubProcessID`): it is the only id present on all 3 rows of every instance and groups 1:1 with `event_id`.
2. **Case = `case`** (work order `WF_XXX_NN`); `process_model_id` = variant (product/process model). `case:concept:name` dropped as exact duplicate of `case`.
3. **Service start/end = `time:timestamp` / `operation_end_time` on the `start` row**, per the authoritative context; `complete_service_time` kept as context (response time incl. queueing), not as the service duration.
4. **`scheduled` row = request/queue entry** (enabled time), so waiting times are observable; `lifecycle:state` values `assigned`/`inProgress` are intermediate states, not outcomes.
5. **`parameters` and `requested_service_url` kept as context only** (route/position info), not used for routing, per context.
6. **No rows dropped** — failed instances and truncated cases are retained; they are part of the observed behaviour (failure modes, preconditions).
7. **Window** taken as min/max of `time:timestamp` over all rows (t0 = first scheduled event; horizon to last complete event).

## 8. Remaining Ambiguities

- The 2 `/hbw/unload` failures (401) and 3 `/vgr` failures (418) are pre-condition violations, not service failures; downstream tools should treat them as failed activity instances (as mapped) but may model them as precondition checks.
- Whether the 3 truncated cases represent aborted work orders or simply log truncation cannot be distinguished from the data alone.
- `planned_operation_time` varies within some activities (e.g. `/vgr/pick_up_and_transport`: 10 distinct values) — it is route-dependent, not activity-constant; duration fitting should group by activity + route (from `parameters`) if needed.
