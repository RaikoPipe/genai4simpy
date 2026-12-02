# Column Mapping Report — Fischertechnik Lab B Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw / cleaned) | 1383 / 1383 |
| Columns (raw / cleaned) | 20 / 12 |
| Activity instances | 461 (each = 3 lifecycle rows: scheduled → start → complete) |
| Cases (workpieces) | 38 |
| Activities | 20 |
| Resources | 15 |
| Process variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Time window | 2021-06-30 15:24:34.013 → 17:03:37.726 UTC (T ≈ 5943.7 s) |
| Outcomes | 452 success, 9 failure (kept — real factory behavior) |
| Duplicate rows | 0 |

Layout: **lifecycle layout** — one row per lifecycle transition (`scheduled` / `start` / `complete`), 461 instances × 3 rows. Every instance has exactly one row of each transition; `scheduled ≤ start ≤ complete` holds for all 461 instances.

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `identifier:id` | Activity-instance id (`a_13068`…), 461 unique, 1:1 with `event_id` | Instance key linking the 3 lifecycle rows of one activity instance | Yes | **Keep** — `instance_col` |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant identifier | No | **Drop** (per agreed decision; `identifier:id` kept) |
| `time:timestamp` | Row timestamp (ISO 8601, UTC, mixed precision) | Row time; on the `start` row = service start; on `scheduled` row = queue entry (request) | Yes | **Keep** — `start_col` (row time of the mapped transition) |
| `operation_end_time` | Timestamp (ISO 8601, UTC) | On the `start` row: service end → `actual_duration = operation_end_time − time:timestamp` (start row). On `complete` rows equals the row timestamp (417/461 exactly) | Yes | **Keep** — `end_col` |
| `lifecycle:transition` | `scheduled` (461) / `start` (461) / `complete` (461) | Lifecycle transition marker | Yes | **Keep** — `lifecycle_col` |
| `lifecycle:state` | `assigned` / `inProgress` / `success` (452) / `failure` (9) | Outcome of the instance (on `complete` row) | Yes | **Keep** — `state_col`; success = `success`, failure = `failure`. 9 failures kept (wt_1 ×4, hbw_2 ×4, vgr_1 ×1) |
| `case` | Workpiece id (`WF_101_13`), 38 unique | Case / workpiece | Yes | **Keep** — `case_col` |
| `case:concept:name` | Identical to `case` (verified 100% equal) | Redundant | No | **Drop** |
| `process_model_id` | Process variant (`WF_101`…), 9 unique, 1 per case | Product variant / process model | Yes | **Keep** — `variant_col` |
| `concept:name` | Activity name (`/hbw/unload`, `/vgr/pick_up_and_transport`, …), 20 unique | Activity | Yes | **Keep** — `activity_col` |
| `org:resource` | Executing resource (`hbw_1`, `vgr_2`, …), 15 unique | Resource | Yes | **Keep** — `resource_col` |
| `planned_operation_time` | Planned processing time, timedelta string (`0 days 00:00:52`), 22 unique, 5–222 s | Planned duration (parse to seconds) | Yes | **Keep** — parse to seconds |
| `parameters` | Activity parameters (positions, slots, burn size/thickness, NFC flag); 1 missing on a `complete` row | Activity parameters | Yes | **Keep** |
| `human_workstation_green_button_pressed` | 0/1 flag, 87 rows (29 `/hw/human_review` instances × 3 rows) | Human-review trigger signal | Yes | **Keep** |
| `requested_service_url` | REST URL incl. resource/start/end/business_key — fully derivable from other columns | Redundant | No | **Drop** |
| `SubProcessID` | UUID, only on `start` rows (459/461) | Internal bookkeeping | No | **Drop** |
| `current_task` | Free-text task description, only on `start` rows (446/461) | Redundant with `concept:name` | No | **Drop** |
| `response_status_code` | 200 (452) / 418 (7) / 401 (2), only on `complete` rows; redundant with `lifecycle:state` | Redundant outcome | No | **Drop** |
| `complete_service_time` | Full response time scheduled→complete (incl. queueing); verified = `complete.operation_end_time − scheduled.time:timestamp` (max diff 0.0 s) | **Not** the processing duration — do not use as service time | No | **Drop** (per agreed decision) |
| `unsatisfied_condition_description` | Precondition-failure detail, 27 rows (9 failed instances × 3 rows) | Diagnostic detail of the 9 failures | No | **Drop** (failures themselves kept via `lifecycle:state`) |

## 3. Log Schema (confirmed via `set_log_schema`)

- **Layout:** lifecycle (one row per transition)
- **case_col:** `case`
- **activity_col:** `concept:name`
- **resource_col:** `org:resource`
- **variant_col:** `process_model_id`
- **lifecycle_col:** `lifecycle:transition`
- **instance_col:** `identifier:id`
- **start_col (row time):** `time:timestamp`
- **end_col:** `operation_end_time`
- **enabled_value (queue entry):** `scheduled`
- **start_value (service start):** `start`
- **complete_value (completion):** `complete`
- **state_col:** `lifecycle:state` — success: `["success"]`, failure: `["failure"]`

Verification: 461 instances, 38 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable); `end_missing = 0`; no warnings.

### Duration semantics (authoritative)
- **Actual processing duration** = `operation_end_time − time:timestamp` evaluated on the **`start` row only** (range 0–218.7 s, mean 30.4 s, no negatives).
- `complete_service_time` = scheduled→complete response time **including queueing delay** — excluded from duration analysis (dropped).
- `planned_operation_time` parsed to seconds (5–222 s, 22 distinct values); planned ≠ actual for any instance (actuals are shorter on average, e.g. `/ov/burn` planned 222 s vs mean actual 34.2 s).
- `operation_end_time` preferred over row timestamps for the end of service.

## 4. Excluded Columns

`event_id`, `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `response_status_code`, `complete_service_time`, `unsatisfied_condition_description` (8 columns).

## 5. Cleaning Summary

- Dropped 8 non-simulation-relevant columns (see §4).
- No rows dropped: no missing values in key columns (`identifier:id`, `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `concept:name`, `org:resource`, `case`, `process_model_id`); no duplicate rows.
- 9 failure instances **kept** (real factory behavior).
- Result: 1383 rows × 12 columns → `eventlog_cleaned.parquet`.

## 6. Remaining Ambiguities / Notes

1. **`operation_end_time` on `scheduled` rows** is a predicted end time (scheduled ts + ~queue+service), not an observed end; only the `start` row's value is used for durations.
2. **`operation_end_time` on `complete` rows** equals the row timestamp for 417/461 instances (up to ~30.8 s later for the rest) — treated as the completion timestamp, not the service end.
3. **`/hw/human_review`** durations (mean 16.7 s vs planned 102 s) are gated by `human_workstation_green_button_pressed`; the flag is present on 29 of the 30 review instances (one instance lacks it).
4. **`parameters`** has 1 missing value (a `complete` row of one instance); the same instance's `scheduled`/`start` rows carry it, so no information is lost.
5. Two activities map to 2 resources each (e.g. `/vgr/pick_up_and_transport` → `vgr_1`/`vgr_2`); resource is taken per instance from `org:resource`.
