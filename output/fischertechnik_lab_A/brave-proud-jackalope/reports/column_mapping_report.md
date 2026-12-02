# Column Mapping Report — Fischertechnik Lab Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| File | `eventlog.parquet` (cleaned: `eventlog_cleaned.parquet`) |
| Rows | 576 (192 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 11 after cleaning |
| Time window | 2021-07-06 15:08:27.914751+00:00 → 2021-07-06 16:01:31.117000+00:00 (≈ 53 min, T = 3183.2 s) |
| Cases (workpieces/orders) | 18 |
| Activity types | 20 |
| Resources (machines) | 15 |
| Outcomes | 184 success, 8 failure (7× HTTP 418 precondition not met, 1× HTTP 401 not authorised) |
| Missing values | 2629 cells (22.8%) — all in sparse per-transition columns, none in key columns |
| Duplicate rows | 0 |

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle event (row time) | Event time; service start on `start` rows, queue entry on `scheduled` rows, service end on `complete` rows | Yes | Keep — `start_col` |
| `operation_end_time` | Operation end timestamp (per row) | Service end on `start`/`complete` rows; on `scheduled` rows it is the *predicted* end (planned start+duration) | Yes | Keep — `end_col` |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | Lifecycle column defining the 3 rows per activity instance | Yes | Keep — `lifecycle_col` |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column on `complete` rows | Yes | Keep — `state_col` |
| `event_id` | Numeric event id, 1:1 with `identifier:id` | Redundant instance identifier | No | Drop |
| `identifier:id` | Identifier linking the 3 rows of one activity instance (e.g. `a_31773`) | Instance key | Yes | Keep — `instance_col` |
| `process_model_id` | Workflow model id (WF_101 … WF_1107) | Product variant / process model | Yes | Keep — `variant_col` |
| `case` | Workpiece/order id (e.g. `WF_101_30`); 1:1 with its `process_model_id` | Case id | Yes | Keep — `case_col` |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`, `/mm/mill`, `/hw/human_review`) | Activity | Yes | Keep — `activity_col` |
| `requested_service_url` | Full HTTP service URL incl. resource, positions, business_key | Redundant with `org:resource` + `parameters` | No | Drop |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`); suffix `_1`/`_2` = shop floor | Resource | Yes | Keep — `resource_col` |
| `planned_operation_time` | Nominal (planned) operation duration, constant per activity | Planned duration (not observed) | Yes | Keep |
| `parameters` | Service parameters as nested string (positions, slot, NFC, quantity, workpiece size) | Activity parameters (start/end positions, quantity) | Yes | Keep |
| `case:concept:name` | Duplicate of `case` (identical in all 576 rows) | Redundant | No | Drop |
| `SubProcessID` | UUID, only on `start` rows (191 of 192) | Internal subprocess id, not needed | No | Drop |
| `current_task` | Human-readable task description, only on `start` rows (59 of 192) | Redundant with `concept:name` + `parameters` | No | Drop |
| `response_status_code` | HTTP status on `complete` rows: 200 ok, 418 precondition not met, 401 not authorised | Failure detail | Yes | Keep |
| `complete_service_time` | Precomputed duration scheduled → complete (incl. queueing) | Derived quantity, recomputable from timestamps | No | Drop |
| `human_workstation_green_button_pressed` | 1/0 flag, only on `hw_1` `/hw/human_review` rows | Sparse, not needed per context | No | Drop |
| `unsatisfied_condition_description` | JSON of unsatisfied preconditions on failed `complete` rows (24 rows) | Failure diagnosis detail | Yes | Keep |

## 3. Log Schema (confirmed via `set_log_schema`)

**Layout:** lifecycle — one activity instance = 3 rows linked by `identifier:id`.

| Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| start_col | `time:timestamp` |
| end_col | `operation_end_time` |
| lifecycle_col | `lifecycle:transition` |
| instance_col | `identifier:id` |
| enabled_value (queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (service end) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

**Verified invariants (all 192 instances):**
- Exactly 3 rows per `identifier:id` (scheduled/start/complete); `event_id` is 1:1 with `identifier:id`.
- `scheduled.ts ≤ start.ts ≤ complete.ts` holds for every instance.
- Service time = `operation_end_time` − `time:timestamp` on the `start` row (mean ≈ 32 s, max ≈ 246 s).
- `complete_service_time` = scheduled → complete span (includes queueing); max deviation from recomputation 30.7 s (precomputed field, dropped).
- `lifecycle:state` on `complete` rows: 184 `success`, 8 `failure`; failures carry `response_status_code` 418 (×7) or 401 (×1).
- Retries of failed operations appear as new instances of the same case (e.g. up to 5 instances of `/vgr/pick_up_and_transport` for one case).
- Schema check returned: 192 instances, 18 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0`, no missing ends, no warnings.

**Window:** `t0 = 2021-07-06T15:08:27.914751+00:00`, `T = 3183.2 s` (end 16:01:31.117+00:00).

## 4. Excluded Columns

`case:concept:name` (duplicate of `case`), `event_id` (redundant instance id), `SubProcessID` (sparse internal UUID), `current_task` (redundant free text), `requested_service_url` (redundant with resource+parameters), `complete_service_time` (derived, recomputable), `human_workstation_green_button_pressed` (sparse, not needed per context).

## 5. Cleaning Summary

- Dropped 9 columns (see §4). No rows dropped: no missing values in key columns (`case`, `identifier:id`, `org:resource`, `time:timestamp`, `lifecycle:transition`), no duplicate rows.
- Result: 576 rows × 11 columns → `eventlog_cleaned.parquet`.

## 6. Remaining Ambiguities / Assumptions

1. **`operation_end_time` on `scheduled` rows** is a *predicted* end (planned start + planned duration), not an observed end. The schema uses it as `end_col`, which is correct for `start`/`complete` rows; tools must read service end from the `start` row (or `complete` row) only.
2. **`operation_end_time` differs across the 3 rows of an instance** (191/192 instances): on `complete` rows it equals the complete timestamp in 161/192 cases; on the other 31 it lags the complete timestamp by up to ~30.7 s (likely the predicted end carried over). Observed service end is therefore taken from the `start` row per the authoritative context.
3. **`planned_operation_time`** is constant per activity type (24 distinct values) — treated as the nominal duration parameter, not an observed value.
4. **`case` embeds the variant** (`WF_101_30` = model WF_101, workpiece 30); `case` and `process_model_id` are 1:1, so variant is fully determined by case.
5. **`/hw/human_review`** runs on `hw_1` and is the only activity with the green-button flag; treated as a normal (human) resource activity.
6. **Two resources per some activities** (e.g. `/vgr/pick_up_and_transport` on `vgr_1` and `vgr_2`) — resource is instance-specific, as expected for parallel machines.
