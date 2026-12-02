# Column Mapping Report — Fischertechnik Lab A Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| File | `eventlog.parquet` (cleaned: `eventlog_cleaned.parquet`) |
| Rows | 576 (192 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 11 after cleaning |
| Time range | 2021-07-06 15:08:27.914 → 16:01:31.117 UTC (≈ 53 min) |
| Cases (workpieces) | 18 |
| Product variants (process models) | 9 (WF_101…WF_110, WF_1106, WF_1107) |
| Activities | 20 distinct `concept:name` values |
| Resources | 15 machines (suffix `_1`/`_2` = shop floor) |
| Outcomes | 184 success, 8 failure (7× HTTP 418 precondition not met, 1× HTTP 401 not authorised) |
| Duplicates | 0 fully duplicate rows |
| Missing values | 2,629 (22.8%) — all structural (fields only populated on specific lifecycle rows), no missing key values |

## 2. Column Inventory & Mapping

| Column | Meaning | Simulation Role | Type | Sim-Relevant | Action |
|---|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (row time) | Event timestamp; on `start` rows = service start | datetime (ISO-8601 str) | Yes | Keep (start_col) |
| `operation_end_time` | Timestamp when the operation ends | Service end; service time = `operation_end_time` − `time:timestamp` on `start` row | datetime (ISO-8601 str) | Yes | Keep (end_col) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | Lifecycle column; `scheduled` = queue entry (request), `start` = service start, `complete` = service end | categorical (3) | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column on `complete` rows | categorical (4) | Yes | Keep (state_col) |
| `identifier:id` | Activity-instance id (e.g. `a_31561`); links the 3 rows of one instance | Instance key | str (192 unique) | Yes | Keep (instance_col) |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant instance key | int64 | No | Drop |
| `case` | Workpiece/order id (e.g. `WF_104_20`) | Case id | str (18 unique) | Yes | Keep (case_col) |
| `case:concept:name` | Identical to `case` in every row | Redundant | str | No | Drop |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`); always equals the prefix of `case` | Variant | str (9 unique) | Yes | Keep (variant_col) |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`, `/mm/mill`) | Activity | str (20 unique) | Yes | Keep (activity_col) |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`); `_1`/`_2` = shop floor | Resource | str (15 unique) | Yes | Keep (resource_col) |
| `planned_operation_time` | Nominal (planned) duration, e.g. `0 days 00:00:46` | Planned processing time (not observed) | timedelta str (24 unique) | Yes | Keep |
| `response_status_code` | HTTP status on `complete` rows: 200 = success, 418 = precondition not met, 401 = not authorised | Failure detail | float64 (3 values, complete rows only) | Yes | Keep |
| `complete_service_time` | Elapsed scheduled → complete (includes queueing delay); complete rows only | Derived duration (recomputable from timestamps) | timedelta str | No | Drop (redundant) |
| `requested_service_url` | Full REST URL incl. resource, start/end positions, quantity, business_key | Redundant with resource + parameters | str (132 unique) | No | Drop |
| `parameters` | Activity parameters as nested dict (positions, slot, nfc flag, quantity) | Redundant with URL query params | str (45 unique) | No | Drop |
| `SubProcessID` | UUID of the enclosing subprocess; `start` rows only (191/192) | Provenance, not needed for DES | str (191 unique) | No | Drop |
| `current_task` | Free-text task description; `start` rows only (186/192) | Provenance, not needed for DES | str (59 unique) | No | Drop |
| `unsatisfied_condition_description` | Which preconditions failed (light barrier, NFC business_key, HBW state); failure rows only | Failure detail (redundant with status code for modelling) | str (6 unique) | No | Drop |
| `human_workstation_green_button_pressed` | 0/1 flag on `/hw/human_review` rows only (14 instances) | Sparse, explicitly not needed per context | float64 | No | Drop |

## 3. Log Schema (confirmed via `set_log_schema`)

Layout: **lifecycle** — one activity instance = 3 rows linked by `identifier:id`, in order `scheduled` → `start` → `complete` (verified: all 192 instances have exactly this triple).

| Field | Column | Value |
|---|---|---|
| Case | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Instance key | `identifier:id` | — |
| Lifecycle column | `lifecycle:transition` | `scheduled` (request/queue entry) / `start` (service start) / `complete` (service end) |
| Start timestamp | `time:timestamp` (on `start` row) | — |
| End timestamp | `operation_end_time` | — |
| Outcome | `lifecycle:state` (on `complete` row) | success: `success`; failure: `failure` |

Verified metrics from the schema check: 192 instances, 18 cases, 20 activities, 15 resources, horizon T ≈ 3183 s, 100% of instances have an observed request (enabled) time, 0 missing end times, no warnings. Service durations (end − start) are all non-negative (min 0.016 s, max 245.7 s, mean 31.9 s).

Notes:
- `complete_service_time` (dropped) spans scheduled → complete and includes queueing delay; queueing delay is instead derived as `start` − `scheduled` timestamps.
- Retries of failed operations appear as new activity instances of the same case (new `identifier:id`), so no special handling is needed in the schema.
- `response_status_code` distinguishes failure causes (418 precondition not met, 401 not authorised) and is retained for failure analysis.

## 4. Excluded Columns

`requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`, `event_id`, `case:concept:name`, `complete_service_time` — all redundant with retained columns or explicitly not needed (see table above).

## 5. Cleaning Summary

- Rows dropped: 0 (no missing values in key columns; no fully duplicate rows).
- Columns dropped: 9 (see §4).
- Result: `eventlog_cleaned.parquet`, 576 rows × 11 columns.

## 6. Remaining Ambiguities / Assumptions

1. **`operation_end_time` present on all rows** (not only `start`/`complete`): assumed to be the same value across the 3 rows of an instance; the schema uses it as the canonical service end. (Verified non-negative durations on `start` rows.)
2. **`event_id` vs `identifier:id`**: 1:1 correspondence; `identifier:id` kept as the instance key (matches the authoritative context), `event_id` dropped as redundant.
3. **`case:concept:name`** is byte-identical to `case` in all rows; dropped as redundant.
4. **`complete_service_time`** dropped as a derived quantity (scheduled → complete); if a later phase needs it, it is recomputable from the lifecycle timestamps.
5. **`unsatisfied_condition_description`** dropped: failure *cause* is captured by `response_status_code` (418/401); the free-text precondition detail is not needed for DES modelling.
6. **`human_workstation_green_button_pressed`** dropped per context (sparse, not needed); the 14 `/hw/human_review` instances where it is set are otherwise fully described by the lifecycle rows.
7. **`planned_operation_time`** is the nominal duration (per context), not observed; retained as the planned-processing-time attribute.
