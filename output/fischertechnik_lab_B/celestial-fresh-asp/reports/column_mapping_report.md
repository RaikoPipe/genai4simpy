# Column Mapping Report — fischertechnik_lab_B / celestial-fresh-asp

## 1. Dataset Summary

- **Raw shape:** 1,383 rows × 20 columns (lifecycle layout: 3 rows per activity instance — `scheduled` / `start` / `complete`).
- **Cleaned shape:** 1,383 rows × 12 columns (no rows removed; 8 columns dropped).
- **Activity instances:** 461 (linked by `identifier:id`), all with the full `scheduled → start → complete` sequence in correct temporal order (verified: 461/461).
- **Cases (work pieces):** 38, each following one of 9 process models (`process_model_id`), e.g. `WF_101_13` → model `WF_101`.
- **Activities:** 20 distinct (`concept:name`), **Resources:** 15 distinct (`org:resource`).
- **Outcomes:** 452 success / 9 failure (failures kept — they reflect real factory behavior; HTTP 418/401 on `complete` rows).
- **Observation window:** 2021-06-30 15:24:34.013477+00:00 → 2021-06-30 17:03:37.726000+00:00 (≈ 99.1 min).

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition row (ISO 8601, mixed precision) | Event time; service start on `start` rows, queue entry on `scheduled` rows | Yes | Keep; parse to seconds (ISO8601) |
| `operation_end_time` | Timestamp of the operation/service end (ISO 8601) | Service end time; **preferred over `time:timestamp` for end** | Yes | Keep; parse to seconds |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` (461 each) | Lifecycle column of the log schema | Yes | Keep |
| `lifecycle:state` | State after transition: `assigned` / `inProgress` / `success` / `failure` | Outcome column (success/failure) | Yes | Keep; 9 `failure` rows retained |
| `event_id` | Integer event id (1,002–1,483), 1:1 with `identifier:id` | Redundant instance identifier | No | **Drop** |
| `identifier:id` | Activity instance id (e.g. `a_15900`), 461 unique | Instance column linking the 3 lifecycle rows of one activity instance | Yes | Keep |
| `process_model_id` | Process model / product variant (9 values: WF_101…WF_1107) | Variant column | Yes | Keep |
| `case` | Work-piece id (e.g. `WF_105_10`), 38 unique | Case column | Yes | Keep |
| `concept:name` | Activity name (20 values, e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `requested_service_url` | Full HTTP service URL incl. resource, positions, business_key | Redundant with `org:resource` + `parameters` (resource param verified identical to `org:resource` for all rows) | No | **Drop** |
| `org:resource` | Executing resource (15 values: vgr_1/2, hbw_1/2, mm_1/2, ov_1/2, sm_1/2, wt_1/2, hw_1, dm_2, pm_1) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned operation duration as timedelta string (5–222 s) | Planned processing time | Yes | Keep; parse to seconds |
| `parameters` | Activity parameters as nested dict string (positions, hbw slot, nfc flag); 1 missing (a `/hbw/unload` complete row) | Activity parameters (routing/positioning) | Yes | Keep |
| `case:concept:name` | Duplicate of `case` (verified identical for all rows) | Redundant | No | **Drop** |
| `SubProcessID` | UUID of the sub-process; only on `start` rows (459/461) | Not needed for simulation | No | **Drop** |
| `current_task` | Free-text task description; only on `start` rows (446/461) | Not needed for simulation | No | **Drop** |
| `complete_service_time` | Full response time scheduled→complete (incl. queueing), 3.4–1079 s; only on `complete` rows | Reference metric only; **actual duration must be computed from `start` rows** (`operation_end_time − time:timestamp`) | No (derived) | Keep for reference |
| `response_status_code` | HTTP status on `complete` rows (200/418/401); redundant with `lifecycle:state` | Redundant | No | **Drop** |
| `human_workstation_green_button_pressed` | Green-button flag for `/hw/human_review` (87 rows) | Not needed for simulation | No | **Drop** |
| `unsatisfied_condition_description` | Precondition failure details on the 9 failed instances | Diagnostic only | No | **Drop** |

### Duration semantics (agreed)
- **Actual duration** = `operation_end_time − time:timestamp` on **`start` rows only** (range 0.0–218.7 s; `operation_end_time ≥ time:timestamp` on all 461 start rows).
- `complete_service_time` records the full response time (scheduled → complete, including queueing delay) and is **not** the processing time.
- `planned_operation_time` parsed to seconds (5–222 s).
- Both `time:timestamp` and `operation_end_time` parsed to seconds; `operation_end_time` preferred for the service end.

## 3. Log Schema (spec section `log_schema`)

Lifecycle layout — one activity instance spans 3 rows linked by `identifier:id`:

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  instance_col: identifier:id
  lifecycle_col: lifecycle:transition
  enabled_value: scheduled      # queue entry / request
  start_value: start            # service start
  complete_value: complete      # service completion
  start_col: time:timestamp     # row timestamp; service start on 'start' rows
  end_col: operation_end_time   # service end (preferred over row timestamp)
  state_col: lifecycle:state
  success_values: [success]
  failure_values: [failure]
```

Verified by the schema tool: 461 instances, 38 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0` (waiting times observable), 0 missing end times, state counts 452 success / 9 failure, no warnings.

## 4. Observation Window (spec section `window`)

```yaml
window:
  t0: 2021-06-30T15:24:34.013477+00:00   # first 'scheduled' event
  T: 5943.712523                          # seconds; last event 2021-06-30T17:03:37.726000+00:00
```

## 5. Cleaning Summary

- **Dropped 8 columns:** `event_id`, `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `response_status_code`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`.
- **Rows removed:** 0 (no missing values in key columns; no duplicate rows).
- **Kept:** all 9 failure instances (real factory behavior).
- Output: `work_files/eventlog_cleaned.parquet` (1,383 × 12).

## 6. Remaining Ambiguities / Assumptions

1. **`case` vs `process_model_id`:** `case` is the work-piece id (38 unique) and `process_model_id` the variant (9 unique); the case id's prefix equals the model id for all rows (e.g. `WF_101_13` → `WF_101`). Mapped `case` → case, `process_model_id` → variant.
2. **`complete_service_time` kept** although not sim-relevant, as a reference for response-time analysis; actual duration is computed from `start` rows per the agreed rule.
3. **`parameters` has 1 missing value** (a `/hbw/unload` complete row); kept as-is since it is not a key column and no rows were dropped.
4. **Timestamp precision is mixed** (some rows lack microseconds); parsed with ISO8601 handling — no data loss.
5. **`event_id` vs `identifier:id`:** 1:1 correspondence verified; `identifier:id` retained as the instance key per the agreed mapping.
