# Column Mapping Report — fischertechnik_lab_C

## 1. Dataset Summary

| Property | Value |
|---|---|
| File | `work_files/eventlog.parquet` (cleaned: `work_files/eventlog_cleaned.parquet`) |
| Rows | 1,137 (379 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 13 after cleaning |
| Cases (workpieces/orders) | 37 |
| Activity types | 21 |
| Resources (machines) | 15 |
| Product variants (process models) | 9 (WF_101…WF_110, WF_1106, WF_1107) |
| Time span | 2021-07-01 18:48:23 → 20:19:24 UTC (≈ 91 min) |
| Outcomes | 374 success, 5 failure (3× HTTP 418 precondition not met, 2× HTTP 401 not authorised) |
| Duplicates | 0 fully duplicate rows |

## 2. Log Layout

Lifecycle layout: each activity instance (keyed by `identifier:id`) appears as exactly three rows:

| `lifecycle:transition` | `lifecycle:state` | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Request queued at the resource (queue entry / request time) |
| `start` | `inProgress` | Service begins |
| `complete` | `success` / `failure` | Service ends; outcome on this row |

Verified invariants:
- Every instance has all three rows; ordering `scheduled ≤ start ≤ complete` holds for all 379 instances.
- **Service time** = `operation_end_time` − `time:timestamp` on the `start` row (mean 31.2 s, max 185 s). Two `/hw/human_review` instances have `time:timestamp == operation_end_time` (zero observed service time) — kept as-is.
- **`complete_service_time`** (on `complete` rows) spans `scheduled → complete` and therefore includes queueing delay; it matches `complete.ts − scheduled.ts` within a few seconds for most instances (max deviation ≈ 30 s, likely clock/logging granularity).
- **`planned_operation_time`** is the nominal (planned) duration, not observed.
- A retry of a failed operation appears as a **new activity instance** of the same case (new `identifier:id`).
- `org:resource` is the executing machine; suffix `_1` / `_2` denotes the shop floor.
- `process_model_id` is the product variant (workflow model); `case` identifies one workpiece/order (case name embeds its variant, e.g. `WF_101_25`).

## 3. Column Mapping

| Column | Meaning | Type | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle event (request / start / complete) | datetime (str) | Event timestamp; service start on `start` rows | Yes | Keep |
| `operation_end_time` | Service end timestamp (on `start` rows: service start + service time) | datetime (str) | Service end timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | categorical (3) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | State: `assigned` / `inProgress` / `success` / `failure` | categorical (4) | Outcome column (success/failure on `complete` rows) | Yes | Keep |
| `identifier:id` | Activity instance id (links the 3 rows of one execution) | str (379 unique) | Instance column | Yes | Keep |
| `event_id` | Numeric id, 1:1 with `identifier:id` | int64 (379 unique) | Redundant instance id | No | Drop |
| `case` | Workpiece / order id (37 unique) | str | Case column | Yes | Keep |
| `case:concept:name` | Identical to `case` (verified 100% equal) | str | Redundant | No | Drop |
| `process_model_id` | Product variant / workflow model (9 unique) | str | Variant column | Yes | Keep |
| `concept:name` | Activity name, e.g. `/ov/burn`, `/hbw/unload` (21 unique) | str | Activity column | Yes | Keep |
| `org:resource` | Executing machine; `_1`/`_2` = shop floor (15 unique) | str | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal (planned) operation duration | timedelta (str) | Planned duration (not observed) | Yes | Keep |
| `parameters` | Activity parameters (start/end positions, hbw slot, use_nfc) | str (46 unique) | Activity parameters | Yes | Keep |
| `requested_service_url` | Full HTTP URL incl. resource & parameters | str (148 unique) | Redundant with `org:resource` + `parameters` | No | Drop |
| `SubProcessID` | Subprocess UUID; only on `start` rows, 2 missing | str | Not needed for simulation | No | Drop |
| `current_task` | Free-text task description; only on `start` rows | str | Not needed for simulation | No | Drop |
| `response_status_code` | HTTP outcome on `complete` rows: 200 / 418 (precondition not met) / 401 (not authorised) | float64 | Failure detail (redundant with `lifecycle:state`) | No | Drop |
| `complete_service_time` | Total time scheduled → complete (incl. queueing) | timedelta (str) | Derived metric (recomputable from timestamps) | No | Drop |
| `human_workstation_green_button_pressed` | Sparse flag (51 rows, `/hw/human_review` only) | float64 | Not needed (per context) | No | Drop |
| `unsatisfied_condition_description` | Failure detail text on 5 failed instances | str | Failure detail (redundant with status code) | No | Drop |

## 4. Log Schema (confirmed via `set_log_schema`)

```yaml
log_schema:
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  start_col: time:timestamp
  end_col: operation_end_time
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: lifecycle:state
  success_values: [success]
  failure_values: [failure]
```

Confirmation output: 379 instances, 37 cases, 21 activities, 15 resources, `enabled_observed_frac = 1.0`, `end_missing = 0`, state counts {success: 374, failure: 5}, no warnings.

## 5. Cleaning Summary

- Dropped 7 columns: `case:concept:name`, `event_id`, `SubProcessID`, `current_task`, `requested_service_url`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`.
- No rows dropped (no missing values in key columns; no duplicate rows).
- Result: 1,137 rows × 13 columns → `work_files/eventlog_cleaned.parquet`.

## 6. Assumptions & Remaining Ambiguities

1. **Zero service time for 2 `/hw/human_review` instances** (`a_27823`, `a_28778`): `time:timestamp == operation_end_time`. Kept as observed; likely a logging artifact of the human review step.
2. **`complete_service_time` deviations** (up to ≈ 30 s vs. `complete.ts − scheduled.ts`): treated as logging granularity; the column was dropped in favour of recomputing from timestamps.
3. **`response_status_code` / `unsatisfied_condition_description` dropped**: failure causes (418 precondition, 401 not authorised) are recoverable from the raw file if a failure-retry model is needed later; `lifecycle:state` carries the success/failure signal used by the schema.
4. **`parameters` kept as raw string**: structured start/end positions are embedded in it; parsing is left to later parameter-extraction steps.
5. **Retries**: failed instances are not linked to their retry in the log (no explicit link column); retries are identified as new instances of the same case with the same activity.
