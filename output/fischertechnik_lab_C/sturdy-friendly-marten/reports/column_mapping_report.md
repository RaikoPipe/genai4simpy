# Column Mapping Report — fischertechnik_lab_C (run: sturdy-friendly-marten)

## 1. Dataset Summary

- **Source**: `work_files/eventlog.parquet` (raw), cleaned output `work_files/eventlog_cleaned.parquet`
- **Shape**: 1,137 rows × 20 columns → 1,137 rows × 12 columns after cleaning (no rows dropped)
- **Structure**: lifecycle layout — each activity instance spans exactly 3 rows with transitions `scheduled` → `start` → `complete` (379 instances × 3 = 1,137)
- **Time span**: 2021-07-01 18:48:23.23 → 20:19:24.73 UTC (horizon ≈ 5,461.5 s)
- **Entities**: 37 cases (workpieces), 21 activities, 15 resources, 9 process-model variants (WF_101…WF_1107)
- **Outcomes**: 374 success, 5 failure (3× `/vgr/pick_up_and_transport` on vgr_1, 2× `/hbw/unload` on hbw_2)
- **Data quality**: no duplicate rows; missingness is structural (columns populated only on specific lifecycle rows), not random — no rows dropped for missing values

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO8601, UTC) | Row time; service start on `start` rows, queue entry on `scheduled` rows, completion on `complete` rows | Yes | Keep (start_col) |
| `operation_end_time` | Predicted/actual service end time of the operation | Service end timestamp (end_col); actual duration = `operation_end_time` − `time:timestamp` of the `start` row | Yes | Keep (end_col) |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` | Lifecycle column (lifecycle layout) | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | State after transition: `assigned` / `inProgress` / `success` / `failure` | Outcome column (success/failure) | Yes | Keep (state_col) |
| `event_id` | Integer event id, 1:1 with `identifier:id` (379 unique) | Redundant instance key | No | Drop |
| `identifier:id` | Activity-instance id (e.g. `a_28533`), constant across the 3 rows of an instance | Instance linkage (instance_col) | Yes | Keep (instance_col) |
| `process_model_id` | Process model / product variant (WF_101…WF_1107); constant per case | Variant column (variant_col) | Yes | Keep (variant_col) |
| `case` | Case / workpiece id (e.g. `WF_108_14`); constant per instance | Case column (case_col) | Yes | Keep (case_col) |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`); constant per instance | Activity column (activity_col) | Yes | Keep (activity_col) |
| `requested_service_url` | Full HTTP service URL incl. resource, positions, quantity, business_key | Redundant: resource/variant already in dedicated columns; URL is a transport artifact | No | Drop |
| `org:resource` | Executing resource (e.g. `vgr_1`, `hbw_2`); constant per instance | Resource column (resource_col) | Yes | Keep (resource_col) |
| `planned_operation_time` | Planned/target operation duration (timedelta string, 5–222 s) | Target duration for benchmarking actuals | Yes | Keep |
| `parameters` | Service parameters as nested dict string (positions, slot, nfc flag) | Context only — not used for routing (per binding context); 1 missing on a `start` row | No | Drop |
| `case:concept:name` | Duplicate of `case` (verified identical in all 1,137 rows) | Redundant | No | Drop |
| `SubProcessID` | UUID of the subprocess, present only on `start` rows (377/379) | Redundant instance key (1:1 with `identifier:id` where present) | No | Drop |
| `current_task` | Free-text task description, present only on `start` rows (372/379) | Human-readable context only | No | Drop |
| `response_status_code` | HTTP status on `complete` rows: 200 (374), 418 (3), 401 (2) | Redundant with `lifecycle:state` (200↔success, 418/401↔failure) | No | Drop |
| `complete_service_time` | Full response time scheduled→complete incl. queueing (timedelta string, on `complete` rows) | Actual (end-to-end) duration; per binding context, `planned_operation_time` = target, this = actual | Yes | Keep |
| `human_workstation_green_button_pressed` | 1.0/0.0 flag, present only on `/hw/human_review` instances (17) | Context for human-review activity | Yes | Keep |
| `unsatisfied_condition_description` | Precondition failure detail (NFC/light-barrier checks), present only on the 5 failed instances | Diagnostic text only; failures already captured by `lifecycle:state` | No | Drop |

## 3. Log Schema (confirmed via `set_log_schema`)

Lifecycle layout — one activity instance = 3 rows linked by `identifier:id`:

| Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` (row time of the `start` transition = service start) |
| end_col | `operation_end_time` (service end) |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value | `scheduled` (queue entry / request) |
| start_value | `start` (service start) |
| complete_value | `complete` (completion) |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verification (returned sample, no warnings): 379 instances, 37 cases, 21 activities, 15 resources, `enabled_observed_frac = 1.0`, `end_missing = 0`. Waiting times are observable (scheduled → start).

**Duration semantics (binding context, verified):**
- **Actual service duration** = `operation_end_time` − `time:timestamp` of the `start` row (start-transition events only). Verified: 379 values, 0 negative, mean ≈ 31.2 s, max ≈ 185.1 s.
- **`complete_service_time`** = full response time scheduled→complete (includes queueing delay). Verified: equals `complete_ts − scheduled_ts` for 331/379 instances; the 48 deviations (up to ~30 s) occur where the `scheduled` row's timestamp lags the actual request (e.g. instance `a_26765`: scheduled 18:48:25, start 18:54:59, cst 7:21.28 ≈ complete − scheduled). Treated as the *actual* end-to-end duration; `planned_operation_time` is the *target*.
- **`parameters`** used for context only, not for routing.

## 4. Excluded Columns (8)

`case:concept:name` (exact duplicate of `case`), `event_id` (1:1 with `identifier:id`), `SubProcessID` (1:1 with `identifier:id` where present), `current_task` (free text), `requested_service_url` (transport artifact; resource/variant already in dedicated columns), `parameters` (context only, not for routing), `response_status_code` (redundant with `lifecycle:state`), `unsatisfied_condition_description` (non-simulation diagnostic text; the 5 failures remain identifiable via `lifecycle:state = failure`).

## 5. Cleaning Summary

- Dropped 8 columns (see §4); **no rows dropped** (no missing key values; missingness is structural per lifecycle row); no duplicates removed (0 duplicate rows).
- 1,137 rows in → 1,137 rows out; 20 → 12 columns.
- Saved to `work_files/eventlog_cleaned.parquet`.

## 6. Remaining Ambiguities / Assumptions

1. **`complete_service_time` vs. timestamp arithmetic**: for 48/379 instances it deviates from `complete_ts − scheduled_ts` by up to ~30 s (the `scheduled` row timestamp appears to be logged when the request was dispatched, not when it was queued). Per binding context, `complete_service_time` is taken as authoritative for the actual end-to-end duration; waiting time for simulation purposes is computed from the mapped `scheduled` → `start` timestamps.
2. **`operation_end_time` on `scheduled` rows** already equals the eventual service end (constant per instance); it is used only on `start`/`complete` rows per the schema.
3. **`human_workstation_green_button_pressed`** is constant within each `/hw/human_review` instance (1.0 or 0.0) — interpreted as the review outcome flag (green = accept), kept as context.
4. **Failures** (5 instances, HTTP 418/401) are retained in the log with `lifecycle:state = failure`; downstream parameter extraction should decide whether to model them as rework/retry.
5. **Activity→resource is not 1:1** (e.g. `/mm/deburr` on mm_1/mm_2, `/vgr/pick_up_and_transport` on vgr_1/vgr_2) — resource assignment is per-instance, as captured by `org:resource`.
