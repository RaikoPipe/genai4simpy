# Column Mapping Report — Fischertechnik Lab B Event Log

## 1. Dataset Summary

- **Source**: `eventlog.parquet` (raw), cleaned output: `eventlog_cleaned.parquet`
- **Shape**: 1,383 rows × 20 columns (raw) → 1,383 rows × 10 columns (cleaned)
- **Structure**: lifecycle layout — each activity instance spans exactly 3 rows, one per lifecycle transition (`scheduled` → `start` → `complete`); 461 instances × 3 = 1,383 rows.
- **Observation window**: 2021-06-30 15:24:34.013477+00:00 → 2021-06-30 17:03:37.726000+00:00 (duration ≈ 5,943.7 s ≈ 99.1 min).
- **Entities**: 38 cases (workpieces), 9 process variants, 20 activity types, 15 resources.
- **Outcomes**: 452 successful, 9 failed activity instances (kept — real factory behavior).
- **Data quality**: no fully duplicate rows; no missing values in any key column; 0 instances with inconsistent transition ordering (scheduled < start ≤ complete verified for all 461).

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO 8601, mixed precision; parse with `format='ISO8601'`) | Event time; on `start` rows = service start (queue entry on `scheduled` rows) | Yes | Keep |
| `operation_end_time` | Timestamp of service end (ISO 8601) | Service end; **preferred over `time:timestamp` of the complete row** | Yes | Keep |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` (461 each) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column (success/failure) | Yes | Keep |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant instance id | No | **Drop** |
| `identifier:id` | Activity instance id (e.g. `a_13328`), 461 unique, links the 3 lifecycle rows | Instance column | Yes | Keep |
| `process_model_id` | Process variant (WF_101…WF_1107), 9 values; 1:1 with case | Variant column | Yes | Keep |
| `case` | Workpiece id = `process_model_id` + `_` + sequence (38 unique) | Case column | Yes | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`), 20 values | Activity column | Yes | Keep |
| `requested_service_url` | REST URL of the service request (resource/slot/position params embedded) | Redundant with `org:resource` + `parameters` | No | **Drop** |
| `org:resource` | Executing resource (15 values: vgr_1/2, wt_1/2, hbw_1/2, hw_1, mm_1/2, ov_1/2, sm_1/2, dm_2, pm_1) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned/standard operation time as timedelta string (e.g. `0 days 00:00:27`); 22 distinct values, 5–222 s | Planned duration (parse to seconds) | Yes | Keep |
| `parameters` | Service parameters as nested dict string (positions, slots, nfc flag); 1 missing | Redundant with URL; not needed for mapping | No | **Drop** |
| `case:concept:name` | Duplicate of `case` (identical in all 1,383 rows) | Redundant | No | **Drop** |
| `SubProcessID` | UUID of the sub-process (populated only on `start` rows, 459/461) | Redundant instance linkage | No | **Drop** |
| `current_task` | Free-text task description (populated only on `start` rows, 446/461) | Documentation only | No | **Drop** |
| `response_status_code` | HTTP status on `complete` rows: 200 (452), 418 (7), 401 (2) | Redundant with `lifecycle:state` | No | **Drop** |
| `complete_service_time` | Full response time scheduled→complete incl. queueing (timedelta string, `complete` rows only) | Redundant; derivable from timestamps | No | **Drop** |
| `human_workstation_green_button_pressed` | Green-button flag for `/hw/human_review` (87 rows) | Not needed for mapping | No | **Drop** |
| `unsatisfied_condition_description` | Precondition failure details (27 rows = 9 failed instances × 3 rows) | Failure cause detail; outcome already in `lifecycle:state` | No | **Drop** |

## 3. Log Schema (spec section `log_schema`)

Layout: **lifecycle** (one row per lifecycle transition).

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id
  enabled_value: scheduled      # queue entry / request
  start_value: start            # service start
  complete_value: complete      # service end
  start_col: time:timestamp     # timestamp of the row's transition
  end_col: operation_end_time   # service end (preferred over complete-row timestamp)
  state_col: lifecycle:state
  success_values: [success]
  failure_values: [failure]
```

Verified by `set_log_schema`: 461 instances, 38 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0`, `end_missing = 0`, no warnings.

### Derived quantities (per agreed semantics)
- **Actual duration** (service time only): `actual_duration = operation_end_time(complete row) − time:timestamp(start row)`. Verified: 461/461 non-negative; mean 32.7 s, median 33.8 s, max 219.8 s.
- **Queueing delay**: `time:timestamp(start row) − time:timestamp(scheduled row)` (observable for 100% of instances).
- **Planned duration**: `planned_operation_time` parsed to seconds (5–222 s).
- **Response time** (scheduled→complete): derivable from timestamps; `complete_service_time` was consistent with it within ~0.3 s for 434/461 instances (larger deviations on the 9 failed instances and a few retries) — hence dropped as redundant.

## 4. Excluded Columns

`event_id`, `requested_service_url`, `SubProcessID`, `current_task`, `case:concept:name`, `response_status_code`, `complete_service_time`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`, `parameters` — all redundant with kept columns or documentation-only.

## 5. Cleaning Summary

- Dropped 10 columns (above).
- Dropped 0 rows: no missing values in key columns (`identifier:id`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `case`, `concept:name`, `org:resource`); no fully duplicate rows.
- Kept all 9 failed instances (452 success + 9 failure) — reflects real factory behavior.
- Result: `eventlog_cleaned.parquet`, 1,383 rows × 10 columns.

## 6. Observation Window (spec section `window`)

```yaml
window:
  t0: 2021-06-30T15:24:34.013477+00:00   # earliest scheduled timestamp
  T: 5943.712523                          # seconds; latest operation_end_time
  end: 2021-06-30T17:03:37.726000+00:00
```

## 7. Remaining Ambiguities / Assumptions

1. **Timestamp parsing**: `time:timestamp` mixes microsecond and second precision (e.g. `2021-06-30 15:58:25+00:00`); must be parsed with `format='ISO8601'` (or `mixed`), not a single fixed strptime format.
2. **`operation_end_time` on `scheduled`/`start` rows**: present on all rows, but only the value on the `complete` row is used as service end (per agreed semantics).
3. **`complete_service_time` deviations**: for 27 instances it deviates from (complete − scheduled) by up to ~31 s (all 9 failures + 18 others, likely retries/re-scheduling); treated as redundant and dropped.
4. **Resource multiplicity**: several activities can run on 2 resources (e.g. `/mm/mill` on mm_1/mm_2, `/hbw/store_empty_bucket` on hbw_1/hbw_2); `org:resource` is the actual executing resource per instance — no ambiguity for mapping.
5. **`case` vs `case:concept:name`**: identical in every row; kept `case`, dropped the duplicate.
6. **Failure semantics**: failures end the instance (no retry rows in the log); `response_status_code` 418/401 aligns with the 9 `failure` states.
