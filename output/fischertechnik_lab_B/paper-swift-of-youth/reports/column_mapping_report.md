# Column Mapping Report — Fischertechnik Lab B Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows | 1,383 (461 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 12 after cleaning |
| Time span | 2021-06-30 15:24:34.013477+00:00 → 2021-06-30 17:03:37.726000+00:00 (≈ 5,943.7 s ≈ 99.1 min) |
| Cases | 38 (e.g. `WF_101_13`) |
| Activity types | 20 (e.g. `/vgr/pick_up_and_transport`, `/ov/burn`) |
| Resources | 15 (e.g. `vgr_1`, `hbw_2`, `mm_1`) |
| Process variants | 9 (`WF_101`…`WF_110`, `WF_1106`, `WF_1107`) |
| Outcomes | 452 success, 9 failure (kept — real factory behavior) |
| Duplicates | 0 fully duplicate rows |
| Missing values | 6,358 cell-level (22.99%), all in auxiliary columns; no missing values in any schema-relevant column |

## 2. Column Mapping

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO 8601, mixed precision — parse with `format='ISO8601'`) | Row timestamp; service start on `start` rows; queue entry on `scheduled` rows | Yes | Keep (parse to seconds) |
| `operation_end_time` | Timestamp of the operation's service end (ISO 8601) | Service end; **preferred** end time over `time:timestamp` of the `complete` row | Yes | Keep (parse to seconds) |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` (461 each) | Lifecycle column | Yes | Keep |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column (success/failure) | Yes | Keep (9 failures retained) |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant instance id | No | **Drop** (keep `identifier:id`) |
| `identifier:id` | Activity instance id (e.g. `a_17503`), constant across the 3 rows of an instance | Instance link column | Yes | Keep |
| `process_model_id` | Process model / product variant (9 values) | Variant column | Yes | Keep |
| `case` | Work-piece id = variant + sequence (e.g. `WF_108_7`); always starts with `process_model_id` | Case column | Yes | Keep |
| `concept:name` | Activity name (20 values, e.g. `/ov/burn`) | Activity column | Yes | Keep |
| `requested_service_url` | Full HTTP service request URL incl. resource/slot/position query params | Redundant with `org:resource` + `parameters` | No | Keep (not dropped; auxiliary) |
| `org:resource` | Executing resource (15 values) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned operation duration as timedelta string (e.g. `0 days 00:03:42`) | Planned duration | Yes | Keep (parse to seconds; 22 distinct values, 5–222 s) |
| `parameters` | Nested parameter dict (positions, slots, size/thickness, quantity); 1 missing on a `complete` row | Activity parameters | Yes | Keep |
| `case:concept:name` | Duplicate of `case` (verified identical) | Redundant | No | **Drop** |
| `SubProcessID` | UUID, only on `start` rows (459/461) | Auxiliary | No | **Drop** |
| `current_task` | Free-text task description, only on `start` rows (446) | Auxiliary | No | **Drop** |
| `response_status_code` | HTTP status on `complete` rows: 200 (452), 418 (7), 401 (2) | Redundant with `lifecycle:state` | No | **Drop** |
| `complete_service_time` | Full response time scheduled→complete (incl. queueing); equals `operation_end_time(complete) − time:timestamp(scheduled)` exactly | Redundant (derivable) | No | **Drop** |
| `human_workstation_green_button_pressed` | 0/1 flag, only on `/hw/human_review` rows | Auxiliary | No | **Drop** |
| `unsatisfied_condition_description` | Precondition failure details, only on the 9 failed instances | Auxiliary (diagnostic) | No | **Drop** |

## 3. Log Schema (confirmed via `set_log_schema`)

**Layout:** lifecycle — one row per lifecycle transition; 3 rows per activity instance.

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
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

**Verified properties:**
- 461 instances, 38 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable), `end_missing = 0`; no warnings.
- Strict ordering `scheduled < start < complete` holds for all 461 instances.
- `operation_end_time` is constant per instance on `start` and `complete` rows (the `scheduled` row carries a different, earlier value — do not use it).
- **Actual duration** = `operation_end_time − time:timestamp` on the `start` row (per user semantics). Range 0–218.7 s, median 31.9 s; 6 zero-duration instances, all `/hw/human_review` (human review completed at the start timestamp).
- `complete_service_time` ≡ `operation_end_time(complete) − time:timestamp(scheduled)` exactly (max abs diff 0.0 s) — i.e. full response time including queueing; hence dropped as redundant.
- Queueing time (`start` ts − `scheduled` ts): 1.4–1,034.3 s, median 4.4 s, never negative.
- 9 failures: 7× HTTP 418, 2× HTTP 401, on `/hbw/store_empty_bucket`, `/wt/pick_up_and_transport`, `/hbw/unload`, `/vgr/pick_up_and_transport`; all have full 3-row lifecycles and are retained.

### Spec section `log_schema`

```yaml
log_schema:
  layout: lifecycle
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
  notes:
    - Timestamps are ISO 8601 strings with mixed precision; parse with format='ISO8601'.
    - actual_duration = operation_end_time - time:timestamp on the 'start' row only.
    - operation_end_time is constant per instance on start/complete rows; the scheduled row's value differs and must not be used.
    - complete_service_time (dropped) = operation_end_time(complete) - time:timestamp(scheduled), i.e. response time incl. queueing.
    - planned_operation_time is a timedelta string; parse to seconds (5-222 s, 22 distinct values).
    - 9 failure instances (lifecycle:state=failure) are retained.
```

### Spec section `window`

```yaml
window:
  t0: 2021-06-30T15:24:34.013477+00:00   # first 'scheduled' timestamp
  T: 5943.712523                          # seconds; last 'complete' timestamp = t0 + T
  t_end: 2021-06-30T17:03:37.726000+00:00
```

## 4. Excluded Columns

Dropped (8): `event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `response_status_code`, `complete_service_time`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`.

Kept as auxiliary (not schema-relevant but retained): `requested_service_url`, `parameters`.

## 5. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 8 (see above) |
| Rows dropped | 0 (no missing values in key columns; no fully duplicate rows) |
| Rows before / after | 1,383 / 1,383 |
| Output | `eventlog_cleaned.parquet` (12 columns) |

## 6. Remaining Ambiguities

- `operation_end_time` on `scheduled` rows differs from the instance's service end (it precedes the `start` timestamp by up to ~1 s). It is only meaningful on `start`/`complete` rows; downstream tools must read it from those rows.
- 6 `/hw/human_review` instances have zero actual duration (start ts == operation_end_time); treated as instantaneous, not as data errors.
- `parameters` has 1 missing value (on a `complete` row of one instance); the same instance's `scheduled`/`start` rows carry the value, so no row was dropped.
- `requested_service_url` and `parameters` were kept as auxiliary context; they can be dropped in a later phase if strictly unnecessary.
