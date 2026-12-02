# Column Mapping Report — fischertechnik_lab_C Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Raw shape | 1,137 rows × 20 columns |
| Cleaned shape | 1,137 rows × 13 columns |
| Activity instances | 379 (each = exactly 3 lifecycle rows: scheduled / start / complete) |
| Cases (work pieces) | 37 (1–23 instances each, mean 10.2) |
| Product variants | 9 (`process_model_id`: WF_101–WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Activities | 21 (`concept:name`, e.g. `/vgr/pick_up_and_transport`, `/hbw/unload`, `/ov/burn`) |
| Resources | 15 (`org:resource`: hbw_1/2, vgr_1/2, ov_1/2, mm_1/2, sm_1/2, hw_1, wt_1, dm_1/2, pm_1) |
| Time window | 2021-07-01 18:48:23.227456+00:00 → 2021-07-01 20:19:24.734000+00:00 (UTC), T ≈ 5461.5 s |
| Outcomes | 374 success, 5 failure (3× `/vgr/pick_up_and_transport` on vgr_1, 2× `/hbw/unload` on hbw_2) |
| Duplicates | 0 fully duplicate rows |

## 2. Column Inventory & Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO8601, UTC, mixed precision) | Timestamp of each lifecycle row; service start = ts of `start` row | Yes | Keep |
| `operation_end_time` | End time of the operation as of that row (on `complete` row = actual end, identical to its ts; on earlier rows = predicted end) | Service end timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` (379 each) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | State: `assigned` / `inProgress` / `success` / `failure` (5 failures) | Outcome column | Yes | Keep |
| `event_id` | Integer activity-instance id (2046–2443, 379 unique) | Instance link — redundant with `identifier:id` (verified 1:1) | No | **Drop** |
| `identifier:id` | String activity-instance id (`a_XXXXX`, 379 unique, 1:1 with `event_id`, constant per instance) | Instance link column | Yes | Keep |
| `process_model_id` | Product variant / workflow model (9 values) | Variant column | Yes | Keep |
| `case` | Case / work-piece id (`WF_xxx_n`, 37 unique) | Case column | Yes | Keep |
| `concept:name` | Activity name (21 unique) | Activity column | Yes | Keep |
| `requested_service_url` | REST service-request URL (148 unique; encodes resource, slot, quantity, size, business_key) | Redundant with `org:resource` + `parameters` | No | **Drop** |
| `org:resource` | Executing resource (15 unique) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned service duration (22 distinct values, e.g. 52 s for `/hbw/unload`) | Planned processing time | Yes | Keep |
| `parameters` | Activity parameters as nested-dict string (start/end positions, slot, quantity, use_nfc; 46 unique, 1 missing) | Routing / position parameters | Yes | Keep |
| `case:concept:name` | Human-readable case name — verified 100% identical to `case` | Redundant | No | **Drop** |
| `SubProcessID` | UUID of subprocess execution (377 unique, 760 missing; only on `start` rows) | Orchestration metadata | No | **Drop** |
| `current_task` | Free-text task description (64 unique, 765 missing; only on `start` rows) | Redundant with `concept:name` | No | **Drop** |
| `response_status_code` | HTTP status of service response (200×374, 418×3, 401×2; only on `complete` rows) | Outcome cross-check (kept, secondary) | Yes (secondary) | Keep |
| `complete_service_time` | Recorded duration from request (`scheduled`) to completion (only on `complete` rows; **includes waiting time**) | Derived duration (kept, secondary) | Yes (secondary) | Keep |
| `human_workstation_green_button_pressed` | 0/1 green-button flag at human workstation (51 rows = 17 `/hw/human_review` instances) | UI event, not a simulation input | No | **Drop** |
| `unsatisfied_condition_description` | Diagnostic text of unsatisfied preconditions (15 rows = the 5 failed instances) | Diagnostic text | No | **Drop** |

## 3. Log Schema (confirmed)

Lifecycle layout — one activity instance spans 3 rows linked by `identifier:id`:

| Schema field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` |
| end_col | `operation_end_time` |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value (request / queue entry) | `scheduled` (state `assigned`) |
| start_value (service start) | `start` (state `inProgress`) |
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `['success']` |
| failure_values | `['failure']` |

Verified properties:
- Every instance has exactly 3 rows, chronologically ordered (scheduled → start → complete).
- `operation_end_time` on the `complete` row equals its `time:timestamp` (max diff 0 s) → actual service end.
- Waiting time (scheduled → start): min 1.45 s, mean 53.3 s, max 1042.0 s.
- Actual service time (start → complete) is short (tens of seconds); `complete_service_time` is request→completion and therefore includes waiting.

## 4. Window Specification (confirmed)

- Start: 2021-07-01 18:48:23.227456+00:00 (first `scheduled` row)
- End: 2021-07-01 20:19:24.734000+00:00 (last `complete` row)
- Horizon T ≈ 5461.5 s

## 5. Excluded Columns

Dropped (7): `event_id`, `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`.

## 6. Cleaning Summary (applied)

| Operation | Detail |
|---|---|
| Columns dropped | 7 (see §5) |
| Rows dropped | 0 (no missing values in key columns: case, activity, resource, timestamps, lifecycle, instance id) |
| Duplicates removed | 0 (none present) |
| Output | `work_files/eventlog_cleaned.parquet` — 1,137 rows × 13 columns |

## 7. Data-Quality Notes

- Timestamps are ISO8601 UTC with mixed precision (some rows lack microseconds); parse with `format='ISO8601'`.
- `parameters` has 1 missing value (start row of instance 2141, `/sm/sort` on sm_2); the other two rows of that instance carry the parameters — non-key, kept.
- All remaining missingness (SubProcessID, current_task, response_status_code, complete_service_time, green-button flag, unsatisfied-condition text) is in dropped columns or is row-type-specific (complete-row-only fields).
- 5 failed instances (HTTP 418/401) are retained; how to model them (retry vs. scrap) is a downstream simulation decision.

## 8. Remaining Ambiguities

1. `event_id` (the natural integer instance id) was dropped per the confirmed cleaning; `identifier:id` is its verified 1:1 counterpart and serves as `instance_col`.
2. `operation_end_time` is row-dependent (predicted end on scheduled/start rows, actual end on complete rows); the schema relies on its value in the `complete` row.
3. `complete_service_time` is request→completion (waiting + service), not pure service time; actual service time must be derived as ts(complete) − ts(start).
4. Whether the 5 failed instances should be re-executed in the simulation is a modelling decision outside this mapping.
