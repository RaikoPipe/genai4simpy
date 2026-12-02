# Column Mapping Report — fischertechnik_lab_B (gifted-electronic-owl)

## 1. Dataset Summary

- **Source file:** `work_files/eventlog.parquet`
- **Cleaned file:** `work_files/eventlog_cleaned.parquet` (canonical for all later agents)
- **Shape (raw):** 1,383 rows × 20 columns → **1,383 rows × 11 columns** after cleaning (no rows dropped)
- **Structure:** lifecycle layout — each activity instance = exactly 3 rows linked by `identifier:id` (`scheduled` → `start` → `complete`). 461 instances, all complete (461/461 have all three transitions).
- **Cases (workpieces/orders):** 38 (`case`, e.g. `WF_101_13`)
- **Product variants (workflow models):** 9 (`process_model_id`: WF_101…WF_105, WF_108, WF_109, WF_1106, WF_1107)
- **Activities:** 20 (`concept:name`, e.g. `/vgr/pick_up_and_transport`, `/ov/burn`, `/mm/mill`)
- **Resources (machines):** 15 (`org:resource`: pm_1, hbw_1/2, vgr_1/2, wt_1/2, ov_1/2, mm_1/2, sm_1/2, dm_2, hw_1). Suffix `_1`/`_2` = shop floor.
- **Outcomes:** 452 success, 9 failure (7× HTTP 418 precondition not met, 2× HTTP 401 not authorised). Failed operations are retried as new instances of the same case (e.g. `WF_104_8` has 3 instances of `/wt/pick_up_and_transport` on `wt_1`).
- **Observation window:** 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (≈ 99 min, single shift segment).

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `identifier:id` | Unique id of one activity instance (e.g. `a_13068`); links its 3 lifecycle rows | Instance key (lifecycle layout) | Yes | Keep |
| `case` | Workpiece/order id (e.g. `WF_101_13`) | Case id | Yes | Keep |
| `case:concept:name` | Duplicate of `case` (100% equal) | — | No | **Dropped** |
| `process_model_id` | Product variant / workflow model (WF_101…) | Variant | Yes | Keep |
| `concept:name` | Activity name (e.g. `/ov/burn`) | Activity | Yes | Keep |
| `org:resource` | Executing machine (e.g. `vgr_1`) | Resource | Yes | Keep |
| `lifecycle:transition` | Row type: `scheduled` / `start` / `complete` (461 each) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | `assigned` (scheduled row), `inProgress` (start row), `success`/`failure` (complete row) | Outcome column | Yes | Keep |
| `time:timestamp` | Event time of the row: request time (scheduled), service start (start), service end (complete) | Timestamp (start_col; end via complete row) | Yes | Keep |
| `operation_end_time` | On **start** rows: *planned* end time (≈ scheduled + planned_operation_time; always ≤ actual complete time, median 1.2 s early). On **complete** rows: equals `time:timestamp` (44 rows up to 30.8 s later). On scheduled rows: ≈ scheduled + 3 s. | end_col (schema); **not** the observed service end | Yes (with caveat) | Keep |
| `planned_operation_time` | Nominal (planned) duration, e.g. `00:00:47` | Planned duration (not observed) | Yes | Keep |
| `response_status_code` | HTTP status on complete rows: 200 (452), 418 precondition not met (7), 401 not authorised (2) | Failure detail | Yes | Keep |
| `complete_service_time` | Duration scheduled → complete (includes queueing); redundant, derivable from timestamps | — | No | **Dropped** |
| `event_id` | Integer id, 1:1 with `identifier:id` | Redundant instance key | No | **Dropped** |
| `requested_service_url` | REST URL of the service request (encodes resource, positions, business_key) | Redundant with other columns | No | **Dropped** |
| `parameters` | Service parameters as nested dict string (positions, burn size/thickness, NFC flag); 1 missing | Activity parameters (derivable from URL/activity) | No | **Dropped** |
| `SubProcessID` | UUID on start rows (459/461), unique per instance | Redundant instance key | No | **Dropped** |
| `current_task` | Free-text task description on start rows (446/461) | — | No | **Dropped** |
| `unsatisfied_condition_description` | Error detail on the 9 failed instances (all 3 rows) | Failure detail (redundant with status code) | No | **Dropped** |
| `human_workstation_green_button_pressed` | Sparse flag (87/1,383 rows) | Not needed per context | No | **Dropped** |

## 3. Log Schema (spec section `log_schema`)

Layout: **lifecycle** (one row per lifecycle transition).

```yaml
log_schema:
  case_col: case
  activity_col: "concept:name"
  resource_col: "org:resource"
  variant_col: process_model_id
  start_col: "time:timestamp"          # service start = ts of 'start' row
  end_col: "operation_end_time"        # see caveat below
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  enabled_value: scheduled             # request / queue entry
  start_value: start                   # service start
  complete_value: complete             # service end
  state_col: "lifecycle:state"
  success_values: [success]
  failure_values: [failure]
```

**Verified semantics (checked against the data):**
- Request (queue entry) time = `time:timestamp` of the `scheduled` row → waiting times are observable (100% of instances have a scheduled row).
- Service start = `time:timestamp` of the `start` row.
- **Observed service end = `time:timestamp` of the `complete` row.**
- ⚠️ **Caveat on `end_col`:** `operation_end_time` on the `start` row is the *planned* end (≈ scheduled + planned_operation_time; median 1.2 s before the actual complete time, up to 33 s early). The true observed service end is the `complete` row's `time:timestamp`. Downstream tools should treat `complete.ts − start.ts` as the observed service time and `start.ts − scheduled.ts` as the queue time. `planned_operation_time` is the nominal duration.
- `complete_service_time` (dropped) = scheduled → complete, i.e. queue + service.
- Retries: a failed operation re-appears as a **new** `identifier:id` instance of the same case/activity/resource.

## 4. Window (spec section `window`)

```yaml
window:
  start: 2021-06-30T15:24:34.013477+00:00
  end:   2021-06-30T17:03:37.726000+00:00
  duration_s: 5943.71
  note: >
    Single continuous observation segment (one shift). All 461 instances are
    fully contained (no censored instances: every instance has scheduled,
    start and complete rows).
```

## 5. Excluded Columns

Dropped (9): `event_id`, `case:concept:name`, `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `unsatisfied_condition_description`, `human_workstation_green_button_pressed`, `complete_service_time`.

Rationale: redundant keys/duplicates, free text, or derivable from the kept timestamp columns. `response_status_code` is **kept** (failure classification 418/401).

## 6. Cleaning Summary

- Rows: 1,383 → 1,383 (no rows dropped; no missing values in any key column; no duplicate rows).
- Columns: 20 → 11 (9 dropped, see §5).
- Output: `work_files/eventlog_cleaned.parquet`.

## 7. Remaining Ambiguities / Assumptions

1. **`operation_end_time` semantics** — interpreted as *planned* end on start rows (evidence: ≈ scheduled + planned_operation_time, always ≤ actual complete). If a later tool needs the observed end, use the `complete` row's `time:timestamp`.
2. **`planned_operation_time`** treated as nominal duration per activity (22 distinct values across 20 activities; a few activities have 2 variants, e.g. burn by size/thickness).
3. **`parameters`** dropped although it encodes activity-specific settings (burn size/thickness, positions); these are also embedded in `requested_service_url` (dropped) and are not needed for the core schema. Re-derive from raw file if variant-level process parameters become necessary.
4. **`unsatisfied_condition_description`** dropped; the 9 failures are fully classified by `response_status_code` (418/401). Raw file retains the detail if needed.
5. **`human_workstation_green_button_pressed`** dropped per context (sparse, not needed).
6. Timestamps are stored as ISO-8601 strings with mixed precision (µs vs s); parse with `format='ISO8601'`.
