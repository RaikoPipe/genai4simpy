# Column Mapping Report — Fischertechnik Lab A Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Raw rows | 576 |
| Raw columns | 20 |
| Cleaned rows | 576 (no rows removed) |
| Cleaned columns | 23 (1 dropped, 4 derived from `parameters`) |
| Activity instances | 192 (each = 3 lifecycle rows: scheduled → start → complete) |
| Cases (workpieces) | 18 |
| Activities | 20 |
| Resources | 15 |
| Observation window | 2021-07-06 15:08:27.914751+00:00 → 2021-07-06 16:01:31.117000+00:00 (T ≈ 3183.2 s ≈ 53.1 min) |
| Outcomes | 184 success, 8 failure (7× HTTP 418 precondition, 1× HTTP 401 auth) |
| Duplicate rows | 0 |

The log is a **lifecycle layout**: one row per lifecycle transition of an activity instance. All 192 instances follow the exact transition order `scheduled → start → complete`.

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event time of the row (transition time) | Timestamp: request time (scheduled row), service start (start row), service end (complete row) | Yes | Keep — primary timestamp |
| `operation_end_time` | Operation end time of the row's transition | Timestamp: on the **start** row, service end → `actual_duration = operation_end_time − time:timestamp` | Yes | Keep — used for actual duration |
| `lifecycle:transition` | Lifecycle transition of the row | Lifecycle column: `scheduled` / `start` / `complete` | Yes | Keep |
| `lifecycle:state` | State after the transition | Outcome column: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Yes | Keep — outcome |
| `event_id` | Integer id of the activity instance (1:1 with `identifier:id`) | Instance identifier (redundant) | Yes | Keep |
| `identifier:id` | Activity instance id (e.g. `a_32065`) | Instance column linking the 3 lifecycle rows | Yes | Keep — instance key |
| `process_model_id` | Process model / product variant (9 values, e.g. `WF_101`) | Variant column | Yes | Keep |
| `case` | Workpiece id (e.g. `WF_101_30`) | Case column | Yes | Keep — case key |
| `concept:name` | Activity name (20 values, e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `requested_service_url` | Full HTTP request URL incl. resource, positions, business_key | Redundant (info duplicated in `org:resource`, `parameters`, `case`) | No | Keep (reference) |
| `org:resource` | Executing resource (15 values, e.g. `vgr_1`, `hbw_2`) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned service duration per activity (timedelta string) | Reference: planned duration (superseded by actual, kept per spec) | Low | Keep |
| `parameters` | String-encoded dict of activity parameters | Source for derived columns | Yes | Keep raw + parse into 4 columns |
| `case:concept:name` | Identical to `case` (verified 100% equal) | Redundant | No | Keep (reference) |
| `SubProcessID` | UUID of the calling sub-process (only on start rows, 191/192) | Provenance of the request | Low | Keep |
| `current_task` | Human-readable task description (start rows only) | Provenance | Low | Keep |
| `response_status_code` | HTTP status of the completion (200/401/418, complete rows only) | Failure-type detail beyond `lifecycle:state` | Yes | Keep (per spec) |
| `complete_service_time` | Full scheduled→complete span incl. queueing (complete rows only) | Reference only — **not** service time (per spec, do not use for duration) | Low | Keep |
| `human_workstation_green_button_pressed` | Green-button flag at human workstation (sparse, 42 rows) | Out of scope (per spec) | No | **Dropped** |
| `unsatisfied_condition_description` | Precondition details for the 8 failed instances (light-barrier/NFC/resource-state checks) | Failure diagnosis | Yes | Keep |

### Derived columns (parsed from `parameters`)

| Column | Source key | Coverage | Notes |
|---|---|---|---|
| `start_position` | `parameter_start_position` | 342/576 | Position codes (e.g. `dm_2_sink_pos`) |
| `end_position` | `parameter_end_position` | 342/576 | Position codes |
| `quantity` | `parameter_quantity` | 33/576 | Batch sizes: 4, 6, 8, 10 (string) |
| `workpiece_size` | `parameter_burn_workpiece_size` | 57/576 | Mixed: numeric strings (`30/40/50/60`) and categorical (`regular/middle/large/maxi`) — kept as-is |

Other parameter keys present but not extracted (activity-specific, low frequency): `parameter_use_nfc`, `parameter_hbw_slot`, `parameter_temper_intensity`, `parameter_burn_workpiece_thickness`, `parameter_sorting_machine_ejection_position`.

## 3. Log Schema (confirmed via `set_log_schema`)

| Field | Value |
|---|---|
| Layout | Lifecycle (3 rows per instance) |
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` |
| end_col | `operation_end_time` |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value (request/queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verification: 192 instances, 18 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable); `end_missing = 0`; no warnings. Sample instance: `WF_101_30 / /hbw/unload @ hbw_2` — enabled t=0.0 s, start t=3.52 s, end t=55.77 s, success.

### Duration semantics (binding)
- **Actual service duration** = `operation_end_time − time:timestamp` on the **start** row only (mean ≈ 31.9 s).
- `complete_service_time` = scheduled→complete span **including queueing** (mean ≈ 114.7 s) — reference only, never used as service time.
- Waiting time = `time:timestamp(start row) − time:timestamp(scheduled row)`.

## 4. Observation Window

- **t0** = 2021-07-06 15:08:27.914751+00:00 (first `scheduled` event)
- **T** = 3183.20 s (last `complete` event at 16:01:31.117+00:00)
- Single continuous session; no gaps detected in the schema check.

## 5. Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (42/576), out of scope per data-semantics spec |

## 6. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 1 (`human_workstation_green_button_pressed`) |
| Rows dropped | 0 (per spec: no row/duplicate removal) |
| Duplicates removed | 0 (none present) |
| Derived columns added | 4 (`start_position`, `end_position`, `quantity`, `workpiece_size`) |
| Output | `work_files/eventlog_cleaned.parquet` — 576 rows × 23 columns |

## 7. Assumptions & Remaining Ambiguities

1. **`operation_end_time` per row**: it differs across the 3 rows of an instance (191/192 instances). On the start row it equals service start + actual service time (verified: start-row `operation_end_time − time:timestamp` is always positive, mean 31.9 s); on the complete row it equals the complete-row timestamp. Per spec, only the start-row value is used for duration.
2. **`case` vs `case:concept:name`**: verified identical in all 576 rows; `case` chosen as the case column.
3. **`event_id` vs `identifier:id`**: 1:1 mapping; `identifier:id` chosen as the instance column (semantic name).
4. **`workpiece_size` mixed domain**: numeric strings (30–60, likely mm) and categorical labels (regular/middle/large/maxi) co-occur across activities; kept as raw strings, no coercion.
5. **Failures**: all 8 failures are precondition failures at completion (7× 418, 1× 401) with `unsatisfied_condition_description` populated; they still have a start row and a measured service span.
6. **`planned_operation_time`** varies slightly within some activities (e.g. `/mm/drill`: 12 s vs 22 s) — likely variant-dependent; kept as reference only.
