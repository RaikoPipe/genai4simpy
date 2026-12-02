# Column Mapping Report — fischertechnik_lab_B (run wild-axiomatic-pelican)

## 1. Dataset Summary

| Property | Value |
|---|---|
| Raw rows | 1,383 |
| Raw columns | 20 |
| Cleaned rows | 1,383 (no rows dropped) |
| Cleaned columns | 12 |
| Activity instances (`identifier:id`) | 461 (exactly 3 rows each: scheduled / start / complete) |
| Cases (workpieces/orders) | 38 |
| Activities (`concept:name`) | 20 |
| Resources (`org:resource`) | 15 |
| Product variants (`process_model_id`) | 9 (WF_101…WF_109, WF_1106, WF_1107) |
| Time span | 2021-06-30 15:24:34 → 17:03:37 UTC (≈ 99 min) |
| Outcomes | 452 success, 9 failure (7 × HTTP 418 precondition not met, 2 × HTTP 401 not authorised) |
| Duplicates | 0 fully duplicate rows |

Lifecycle layout: each activity instance appears as up to three rows linked by `identifier:id`:
`scheduled` (request queued at resource, state `assigned`) → `start` (service begins, state `inProgress`) → `complete` (service ends, state `success`/`failure`). All 461 instances have all three rows.

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (row time) | Request time on `scheduled` rows; service start on `start` rows; service end on `complete` rows | Yes | Keep (schema `start_col`) |
| `operation_end_time` | Timestamp of service end for the instance (carried on every row of the instance) | Service end (schema `end_col`); service time = `operation_end_time` − `time:timestamp` on the `start` row | Yes | Keep (schema `end_col`) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | Lifecycle column; defines request, start, completion | Yes | Keep (schema `lifecycle_col`) |
| `lifecycle:state` | `assigned` / `inProgress` / `success` / `failure` | Outcome column on `complete` rows | Yes | Keep (schema `state_col`) |
| `identifier:id` | Unique id of one activity instance (e.g. `a_13235`); 1:1 with `event_id` | Instance key linking the 3 lifecycle rows | Yes | Keep (schema `instance_col`) |
| `event_id` | Integer id of the activity instance; 1:1 with `identifier:id` | Redundant instance key | No | Drop |
| `case` | Workpiece/order id (e.g. `WF_109_7`); 38 unique | Case id | Yes | Keep (schema `case_col`) |
| `case:concept:name` | Identical to `case` (verified 100% equal) | Redundant | No | Drop |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`, `/ov/burn`, `/hw/human_review`); 20 unique | Activity | Yes | Keep (schema `activity_col`) |
| `process_model_id` | Product variant / workflow model (WF_101…WF_1107); 9 unique | Variant | Yes | Keep (schema `variant_col`) |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`, `hw_1`); 15 unique; suffix `_1`/`_2` = shop floor | Resource | Yes | Keep (schema `resource_col`) |
| `planned_operation_time` | Nominal (planned) duration of the activity, constant per activity (22 distinct values) | Planned processing time (not observed) | Yes | Keep |
| `parameters` | Activity parameters as nested dict (start/end positions, hbw slot, burn size/thickness, NFC flag); 1 missing value (on a `complete` row of `/hbw/unload` a_13242) | Activity parameters (routing/positioning detail) | Yes | Keep |
| `response_status_code` | HTTP status on `complete` rows: 200 = success, 418 = precondition not met, 401 = not authorised | Failure detail | Yes | Keep |
| `complete_service_time` | Precomputed duration scheduled → complete (includes queueing); matches `complete.ts − scheduled.ts` for 418/461 instances (max deviation ≈ 31 s, mostly `/vgr/pick_up_and_transport`) | Redundant derived column; unreliable for a minority of instances | No | Drop (recompute from timestamps) |
| `SubProcessID` | UUID of the calling sub-process; only on `start` rows (2 missing) | Provenance only | No | Drop |
| `current_task` | Free-text task description; only on `start` rows (15 missing) | Redundant with `concept:name` + `parameters` | No | Drop |
| `requested_service_url` | REST URL of the service call; encodes resource (verified equal to `org:resource`) and start/end positions | Redundant with `org:resource` + `parameters` | No | Drop |
| `human_workstation_green_button_pressed` | 0/1 flag on `/hw/human_review` rows only (87 of 461 rows); sparse | Not needed for simulation | No | Drop |
| `unsatisfied_condition_description` | Detail of unmet preconditions on failed `complete` rows (27 rows) | Failure diagnostics only | No | Drop (failure cause already in `response_status_code`) |

## 3. Log Schema (confirmed via `set_log_schema`)

- Layout: **lifecycle** (one row per lifecycle transition)
- `case_col`: `case`
- `activity_col`: `concept:name`
- `resource_col`: `org:resource`
- `variant_col`: `process_model_id`
- `lifecycle_col`: `lifecycle:transition`
- `instance_col`: `identifier:id`
- `enabled_value` (request/queue entry): `scheduled`
- `start_value` (service start): `start`
- `complete_value` (completion): `complete`
- `start_col`: `time:timestamp`
- `end_col`: `operation_end_time`
- `state_col`: `lifecycle:state`, success = `success`, failure = `failure`

Verification (returned sample, no warnings): 461 instances, 38 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0` (waiting times observable), `end_missing = 0`. Sample instance: case WF_101_13, `/hbw/unload` on hbw_2, enabled t=0.0 s, start t=3.56 s, end t=55.91 s, success.

Derived time semantics:
- **Service time** = `operation_end_time` − `time:timestamp` on the `start` row (observed; mean ≈ 30.4 s, max ≈ 218.7 s).
- **Waiting time** = `time:timestamp`(`start` row) − `time:timestamp`(`scheduled` row).
- **Total sojourn** = `time:timestamp`(`complete` row) − `time:timestamp`(`scheduled` row).
- `planned_operation_time` is the nominal duration, not the observed one.
- Retries of failed operations appear as new activity instances of the same case (up to 6 instances of the same case+activity observed, e.g. `/vgr/pick_up_and_transport` on WF_101_13).

## 4. Excluded Columns

`event_id`, `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`, `complete_service_time` (8 columns; see table above for reasons).

## 5. Cleaning Summary

- Dropped 8 non-simulation-relevant columns (see §4).
- No rows dropped: no missing values in any schema key column (`case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`); 0 duplicate rows.
- Sparse columns retained: `parameters` (1 missing on a `complete` row — parameters are carried on the `scheduled`/`start` rows of the same instance), `response_status_code` (only on `complete` rows, by design).
- Output: `work_files/eventlog_cleaned.parquet` (1,383 × 12).

## 6. Remaining Ambiguities / Assumptions

1. `operation_end_time` is carried on all three rows of an instance but is not equal to the row timestamp on `scheduled`/`complete` rows (it is a per-instance field, not a per-row field). Assumed to be the authoritative service-end time; service time computed from the `start` row per the provided semantics.
2. `complete_service_time` deviates from `complete.ts − scheduled.ts` for 43/461 instances (max ≈ 31 s, mostly `/vgr/pick_up_and_transport`); treated as an unreliable derived column and dropped.
3. 6 `/hw/human_review` instances have zero observed service time on the `start` row (`operation_end_time` = start timestamp); kept as-is (human review is event-driven, not duration-driven).
4. `parameters` missing on one `complete` row (a_13242, `/hbw/unload`); not dropped since the same instance's `scheduled`/`start` rows carry the parameters.
5. `human_workstation_green_button_pressed` dropped per context (sparse, not needed); if human-review release modelling is later required, it would need to be re-added.
