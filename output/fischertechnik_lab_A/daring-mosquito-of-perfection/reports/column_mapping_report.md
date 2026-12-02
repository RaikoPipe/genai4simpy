# Column Mapping Report — Fischertechnik Lab A Event Log

## 1. Dataset Summary

- **Source:** `work_files/eventlog.parquet` (raw), cleaned output: `work_files/eventlog_cleaned.parquet`
- **Shape:** 576 rows × 20 columns (raw); 576 rows × 28 columns (cleaned — `parameters` replaced by 7 parsed columns, `actual_duration` added, 1 column dropped)
- **Structure:** Lifecycle layout — exactly **3 rows per activity instance** (`scheduled` → `start` → `complete`), 192 activity instances, 18 cases, 20 activities, 15 resources, 9 process-model variants.
- **Time range:** 2021-07-06 15:08:27.914751+00:00 → 2021-07-06 16:01:31.117000+00:00 (duration ≈ 3183.2 s ≈ 53.1 min)
- **Outcomes:** 184 success / 8 failure (failures: 7× HTTP 418 precondition, 1× HTTP 401 auth)
- **Data quality:** 0 duplicate rows; missingness is structural (fields populated only on specific lifecycle rows), not random.

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (row time) | Event time; service start on `start` rows, request/queue-entry on `scheduled` rows, completion on `complete` rows | Yes | Keep (parsed to tz-aware datetime) |
| `operation_end_time` | Scheduled/actual service end time of the instance (constant per instance) | Service end timestamp; `actual_duration = operation_end_time − time:timestamp` on `start` rows | Yes | Keep (parsed to tz-aware datetime) |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` | Lifecycle column (192 rows each) | Yes | Keep |
| `lifecycle:state` | State after transition: `assigned` / `inProgress` / `success` / `failure` | Outcome column on `complete` rows (success=184, failure=8) | Yes | Keep |
| `event_id` | Integer id of the activity instance (192 unique, 3 rows each) | Instance identifier (redundant with `identifier:id`) | Yes | Keep |
| `identifier:id` | Activity-instance id (`a_XXXXX`, 192 unique) | **Instance column** linking the 3 lifecycle rows of one activity instance | Yes | Keep |
| `process_model_id` | Process model / product variant (`WF_101`…`WF_1107`, 9 values) | **Variant column** | Yes | Keep |
| `case` | Case id = variant + instance number (e.g. `WF_104_20`, 18 unique) | **Case column** (work piece) | Yes | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`, 20 values) | **Activity column** | Yes | Keep |
| `requested_service_url` | Full HTTP service request URL incl. query params (resource, positions, business_key) | Redundant with `org:resource` + parsed parameters; useful for cross-checking | No (redundant) | Keep (reference) |
| `org:resource` | Executing resource (15 values: `vgr_1/2`, `hbw_1/2`, `mm_1/2`, `sm_1/2`, `dm_2`, `ov_1/2`, `wt_1`, `hw_1`, `pm_1`) | **Resource column** | Yes | Keep |
| `planned_operation_time` | Planned service duration (timedelta string, 24 distinct values) | Reference only — actual duration supersedes it | Low | Keep (reference) |
| `parameters` | String-encoded dict of activity parameters (`{'value': None, 'children': [(k, v), …]}`) | Source of activity parameters | Yes | **Parsed** into `start_position`, `end_position`, `quantity`, `workpiece_size` (+ `hbw_slot`, `use_nfc`, `burn_workpiece_thickness`, `temper_intensity`, `sorting_machine_ejection_position`); original column dropped |
| `case:concept:name` | Duplicate of `case` (identical values) | Redundant | No | Keep (reference) |
| `SubProcessID` | UUID of the running subprocess (only on `start` rows, 191/192) | Runtime trace id, not needed for simulation | No | Keep (reference) |
| `current_task` | Human-readable task description (only on `start` rows, 186/192) | Documentation | No | Keep (reference) |
| `response_status_code` | HTTP status on `complete` rows: 200 (184), 418 (7), 401 (1) | Failure-type detail beyond `lifecycle:state` | Yes | Keep |
| `complete_service_time` | Full scheduled→complete span incl. queueing (only on `complete` rows) | **Not** service time — do not use for duration extraction | No | Keep (reference) |
| `human_workstation_green_button_pressed` | Green-button flag at human workstation (42/576 rows) | Sparse, out of scope | No | **Dropped** |
| `unsatisfied_condition_description` | Precondition-check details for failed requests (8 instances) | Failure diagnostics | No | Keep (reference) |
| `actual_duration` *(new)* | `operation_end_time − time:timestamp` on `start` rows only; NaN elsewhere | **Actual service duration** (192 values, 0.016–245.7 s, mean ≈ 31.9 s) | Yes | **Added** |

### Parsed parameter columns (from `parameters`)

| New column | Source key | Populated rows | Values |
|---|---|---|---|
| `start_position` | `parameter_start_position` | 342 | position codes (e.g. `hbw_2_pos`, `sm_1_lb_1_pos`) |
| `end_position` | `parameter_end_position` | 342 | position codes (e.g. `dm_2_sink_pos`) |
| `quantity` | `parameter_quantity` | 33 | numeric: 4, 6, 8, 10 (cast to float) |
| `workpiece_size` | `parameter_burn_workpiece_size` | 57 | `30/40/50/60`, `large`, `maxi`, `middle`, `regular` |
| `hbw_slot` | `parameter_hbw_slot` | 146 | e.g. `hbw_2_automatic_pos` |
| `use_nfc` | `parameter_use_nfc` | 146 | `true`/`false` |
| `burn_workpiece_thickness` | `parameter_burn_workpiece_thickness` | 8 | e.g. `thin` |
| `temper_intensity` | `parameter_temper_intensity` | 39 | e.g. `ov_1_temper_high` |
| `sorting_machine_ejection_position` | `parameter_sorting_machine_ejection_position` | 5 | position codes |

## 3. Log Schema (confirmed via `set_log_schema`)

Layout: **lifecycle** — one row per lifecycle transition; 3 rows per activity instance.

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
| state_col (outcome) | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verification (from `set_log_schema`): 192 instances, 18 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0` (waiting times observable), `end_missing = 0`, no warnings. Sample instance: `WF_101_30 / /hbw/unload @ hbw_2` — enabled t=0.0 s, start t=3.52 s, end t=55.77 s, success.

### Spec section `log_schema`

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: "concept:name"
  resource_col: "org:resource"
  variant_col: process_model_id
  start_col: "time:timestamp"
  end_col: operation_end_time
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: "lifecycle:state"
  success_values: [success]
  failure_values: [failure]
  duration_rule: >
    actual_duration = operation_end_time - time:timestamp, computed on rows with
    lifecycle:transition == 'start' only. Do NOT use complete_service_time
    (it spans scheduled→complete and includes queueing delay).
```

### Spec section `window`

```yaml
window:
  t0: 2021-07-06T15:08:27.914751+00:00
  t_end: 2021-07-06T16:01:31.117000+00:00
  duration_s: 3183.202249
  note: Full observed log horizon; all 192 instances fall inside it.
```

## 4. Excluded Columns

- `human_workstation_green_button_pressed` — dropped (sparse: 42/576 rows; out of scope per data-semantics context).
- `parameters` — replaced by its parsed columns (content fully preserved).

## 5. Cleaning Summary

1. Parsed `parameters` string-dict into 9 separate columns; `parameter_burn_workpiece_size` renamed to `workpiece_size`; `quantity` cast to numeric.
2. Computed `actual_duration` = `operation_end_time − time:timestamp` on `start` rows only (192 values; NaN on `scheduled`/`complete` rows).
3. Dropped `human_workstation_green_button_pressed`.
4. Parsed `time:timestamp` and `operation_end_time` to tz-aware (UTC) datetimes.
5. **No rows dropped, no duplicates removed** (0 duplicates existed); all 576 rows retained.
6. Saved to `work_files/eventlog_cleaned.parquet`.

## 6. Assumptions & Remaining Ambiguities

1. **Spec persistence:** No dedicated spec-writing tool is available in this agent; the `log_schema` and `window` spec sections are therefore embedded in this report (YAML blocks above) for the orchestrator to register.
2. **`operation_end_time` on `complete` rows** differs slightly from the `complete` row's `time:timestamp` in some instances (completion event logged a few ms after the nominal end); per the binding semantics, `operation_end_time` is the authoritative service end.
3. **`workpiece_size`** is a mixed domain (numeric plate sizes `30/40/50/60` and categorical `large/middle/regular/maxi`); kept as string.
4. **`case` vs `case:concept:name`** are identical; `case` chosen as the case column, the other kept as reference.
5. **`event_id` vs `identifier:id`** both identify instances; `identifier:id` chosen as the instance column (stable string id), `event_id` kept.
6. **Failures (8 instances)** have no service performed (start row exists but the request was rejected: 418 precondition / 401 auth); their `actual_duration` on the `start` row is still computed per the binding rule and should be treated as not-a-service by downstream extraction.
