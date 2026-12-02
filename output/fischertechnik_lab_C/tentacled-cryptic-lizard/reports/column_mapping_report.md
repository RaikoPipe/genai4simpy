# Column Mapping Report — fischertechnik_lab_C

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_C/tentacled-cryptic-lizard/`
Raw log: `work_files/eventlog.parquet` · Cleaned log: `work_files/eventlog_cleaned.parquet`

## 1. Dataset Summary

| Property | Value |
|---|---|
| Rows | 1,137 |
| Columns | 20 |
| Activity instances | 379 (each = exactly 3 rows: `scheduled` → `start` → `complete`) |
| Cases (work pieces) | 37 (`case`, e.g. `WF_104_18`) |
| Process models (variants) | 9 (`process_model_id`: WF_101…WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Activities | 21 (`concept:name`, prefixed by resource class: vgr, hbw, ov, wt, mm, sm, hw, dm, pm) |
| Resources | 15 (`org:resource`) |
| Time span | 2021-07-01 18:48:23.227456+00:00 → 2021-07-01 20:19:24.734000+00:00 (≈ 91 min) |
| Outcomes | 374 success / 5 failure (`lifecycle:state`) |
| Duplicate rows | 0 |
| Missingness | 23.1% overall, but entirely structural (columns populated only on specific lifecycle rows); all key columns have 0 missing |

The log is a **lifecycle layout**: one activity instance spans 3 rows (one per transition). Verified: every one of the 379 `identifier:id` groups contains exactly `scheduled`, `start`, `complete` in timestamp order, and `case`, `process_model_id`, `concept:name`, `org:resource` are constant within an instance.

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO8601, UTC; mixed precision — some rows lack microseconds) | Row time: request time on `scheduled` row, **service start** on `start` row, completion time on `complete` row | Yes | **Keep** (start_col) |
| `operation_end_time` | Timestamp; on `start` rows = actual service end (actual_duration = this − `time:timestamp`); on `complete` rows ≈ completion time; on `scheduled` rows a stale value (≠ ts+planned) | **Service end** (read from `start` rows only) | Yes | **Keep** (end_col) |
| `lifecycle:transition` | `scheduled` / `start` / `complete` (379 each) | Lifecycle transition | Yes | **Keep** (lifecycle_col) |
| `lifecycle:state` | `assigned` / `inProgress` / `success` (374) / `failure` (5) | Outcome state | Yes | **Keep** (state_col) |
| `event_id` | Integer ID, 1:1 with `identifier:id` | Redundant instance key | No | **Drop** |
| `identifier:id` | Activity-instance ID (379 unique, e.g. `a_29389`); links the 3 lifecycle rows | Instance key | Yes | **Keep** (instance_col) |
| `process_model_id` | Process model / product variant (9 values, e.g. `WF_104`) | Variant (routing model) | Yes | **Keep** (variant_col) |
| `case` | Work-piece / case ID (37 unique, e.g. `WF_104_18`) | Case ID | Yes | **Keep** (case_col) |
| `concept:name` | Activity name (21 values, e.g. `/vgr/pick_up_and_transport`, `/ov/burn`) | Activity | Yes | **Keep** (activity_col) |
| `requested_service_url` | HTTP service URL incl. query params (resource, start/end positions, business_key) | Fully redundant with `org:resource` + `parameters` + `case` | No | **Drop** |
| `org:resource` | Executing resource (15 values, e.g. `hbw_2`, `vgr_1`) | Resource | Yes | **Keep** (resource_col) |
| `planned_operation_time` | Target/planned operation duration (timedelta string, 22 distinct values, 5 s – 3:42) | **Target duration** | Yes | **Keep** |
| `parameters` | Nested-dict string of activity parameters (positions, hbw slot, use_nfc); 1 missing (a `start` row) | Context only — **not** used for routing (per task context) | Context | **Keep** (context) |
| `case:concept:name` | Identical to `case` in 100% of rows (verified) | Redundant | No | **Drop** |
| `SubProcessID` | UUID, 377 unique, present only on `start` rows (2 missing) | Redundant instance key (≈1:1 with `identifier:id`) | No | **Drop** |
| `current_task` | Free-text task description, present only on `start` rows (372) | Context only | No | **Drop** |
| `response_status_code` | HTTP status on `complete` rows: 200 (374), 418 (3), 401 (2) | Corroborates `lifecycle:state` failure | Context | **Keep** (context) |
| `complete_service_time` | Full response time scheduled→complete incl. queueing (timedelta string, `complete` rows only) | **Actual total response time** (per task context: target = `planned_operation_time`, actual = this) | Yes | **Keep** |
| `human_workstation_green_button_pressed` | 0/1 flag, only on `/hw/human_review` instances (17 of 51: 15×1, 2×0) | Context (operator behaviour during human review) | Context | **Keep** (context) |
| `unsatisfied_condition_description` | Failure/condition detail (NFC mismatch, missing workpiece in HBW), 15 rows = 5 failed instances × 3 rows | Context for failure analysis | Context | **Keep** (context) |

### Derived quantities (computed downstream, not stored in the cleaned file)
- `actual_duration` = `operation_end_time` − `time:timestamp` **on `start` rows only** (per task context). Verified: 379 values, 0 s – 3:05, none negative.
- `queue_wait` = `time:timestamp`(start row) − `time:timestamp`(scheduled row).
- `total_response` = `complete_service_time` (complete row). Verified: mean |`complete_service_time` − (complete_ts − scheduled_ts)| ≈ 0.51 s, confirming it is the scheduled→complete span.

## 3. Log Schema (confirmed via `set_log_schema`)

Layout: **lifecycle** (3 rows per activity instance).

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
| enabled_value (request/queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Tool-confirmed: 379 instances, 37 cases, 21 activities, 15 resources, `enabled_observed_frac = 1.0`, `end_missing = 0`, no warnings. Waiting times are observable (request time mapped).

### Window (persisted to `simulation_spec.json`)
- `t0` = `2021-07-01T18:48:23.227456+00:00`
- `horizon_s` = `5461.506544` (≈ 91.0 min; last event 20:19:24.734)

## 4. Excluded Columns

Dropped: `event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `requested_service_url` (all redundant or pure free-text context; none required by the log schema).

## 5. Cleaning Summary

- **Columns dropped:** 5 (above).
- **Rows dropped:** 0. No fully duplicate rows; all key columns (`case`, `identifier:id`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `process_model_id`) have 0 missing. All other missingness is structural (per-transition population) and must be preserved.
- **Output:** `work_files/eventlog_cleaned.parquet` (1,137 rows × 15 columns).

## 6. Failures

5 failed instances (1.3%): 3× `/vgr/pick_up_and_transport` (HTTP 418, unsatisfied NFC/light-barrier preconditions) and 2× `/hbw/unload` (HTTP 401, "High Bay Warehouse does not contain any workpiece with the given business_key WF_101"). `lifecycle:state = failure` is the authoritative indicator; `response_status_code` and `unsatisfied_condition_description` corroborate.

## 7. Assumptions & Remaining Ambiguities

1. **`operation_end_time` semantics**: used only from `start` rows (actual service end), per task context. On `complete` rows it ≈ completion timestamp (322/379 exact, max deviation 30 s); on `scheduled` rows it is a stale value (neither ts+planned nor the eventual end) and is ignored.
2. **`complete_service_time`** = full scheduled→complete response time incl. queueing (verified numerically); `planned_operation_time` = target. Actual service duration is derived from start rows, not from `complete_service_time`.
3. **`case:concept:name` ≡ `case`** (100% identical) → dropped as redundant.
4. **`event_id` ≡ `identifier:id`** (1:1) → dropped; `identifier:id` kept as instance key.
5. **Timestamps** are ISO8601 UTC with mixed precision (some rows lack microseconds); parsed with `format='ISO8601'`.
6. **`parameters`** kept for context only and not used for routing, per task context.
7. **`human_workstation_green_button_pressed`** is populated only for 17 of 51 `/hw/human_review` instances; treated as context, not a simulation input.
8. Multiple process models (WF_101…WF_1107) are interleaved in one stream; `process_model_id` is the variant used for per-model routing/behaviour.
