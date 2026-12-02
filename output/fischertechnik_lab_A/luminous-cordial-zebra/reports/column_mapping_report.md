# Column Mapping Report — fischertechnik_lab_A (luminous-cordial-zebra)

## 1. Dataset Summary

- **Source**: `work_files/eventlog.parquet`
- **Shape**: 576 rows × 20 columns (raw); 576 rows × 14 columns (cleaned)
- **Layout**: lifecycle layout — 3 rows per activity instance (`scheduled` → `start` → `complete`), 192 instances
- **Cases**: 18 (workpiece batches, e.g. `WF_104_20`); **Variants** (process models): 9 (`WF_101`…`WF_1107`); **Activities**: 20; **Resources**: 15
- **Observation window**: 2021-07-06 15:08:27.914751+00:00 → 2021-07-06 16:01:31.117000+00:00 (T ≈ 3183.2 s)
- **Outcomes**: 184 success, 8 failure (7× HTTP 418 precondition, 1× HTTP 401 auth)
- **Data quality**: 0 duplicate rows; missingness is structural (columns populated only on specific lifecycle transitions), not random

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition row | Event time; service start = timestamp of the `start` row; request/queue entry = timestamp of the `scheduled` row | Yes | Keep |
| `operation_end_time` | End time of the operation for the row's instance (per-row value; on the `start` row it is the actual service end) | Service end; **actual_duration = operation_end_time − time:timestamp of the `start` row** (do NOT use `complete_service_time`) | Yes | Keep |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` (192 each) | Lifecycle column of the log schema | Yes | Keep |
| `lifecycle:state` | State at transition: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column (success/failure) | Yes | Keep |
| `event_id` | Integer id of the activity instance (192 unique, 1:1 with `identifier:id`) | Instance column linking the 3 lifecycle rows of one activity instance | Yes | Keep |
| `identifier:id` | String activity-instance id (`a_32365`), 1:1 with `event_id` | Redundant instance id | No | Drop (redundant with `event_id`) |
| `process_model_id` | Process model / product variant (`WF_101`…`WF_1107`, 9 values) | Variant column (process model of the case) | Yes | Keep |
| `case` | Case / workpiece batch id (`WF_104_20`, 18 values) | Case column | Yes | Keep |
| `concept:name` | Activity name (20 values, e.g. `/vgr/pick_up_and_transport`, `/hbw/unload`, `/ov/burn`) | Activity column | Yes | Keep |
| `requested_service_url` | Full HTTP URL of the service request (embeds resource, positions, business_key) | Redundant with `org:resource` + `parameters` + `case` | No | Drop (redundant) |
| `org:resource` | Executing resource (15 values: `vgr_1/2`, `hbw_1/2`, `mm_1/2`, `ov_1/2`, `sm_1/2`, `wt_1/2`, `hw_1`, `pm_1`, `dm_2`) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned (nominal) operation duration, e.g. `0 days 00:00:46` | Reference nominal duration (superseded by actual duration; low priority) | Yes (reference) | Keep |
| `parameters` | Stringified dict of activity parameters (`parameter_start_position`, `parameter_end_position`, `parameter_quantity`, `parameter_burn_workpiece_size`, `parameter_burn_workpiece_thickness`, `parameter_hbw_slot`, `parameter_use_nfc`, `parameter_temper_intensity`, `parameter_sorting_machine_ejection_position`) | Activity parameters; to be parsed into separate columns: `start_position`, `end_position`, `quantity`, `workpiece_size` | Yes | Keep (parse downstream) |
| `case:concept:name` | Duplicate of `case` (identical in all 576 rows) | Redundant | No | Drop (redundant) |
| `SubProcessID` | UUID of the executing subprocess (191 unique; populated only on `start` rows) | Internal orchestration id, no simulation meaning | No | Drop |
| `current_task` | Free-text task description (populated only on `start` rows) | Human-readable description, redundant with activity + parameters | No | Drop |
| `response_status_code` | HTTP status of the completion request: 200 (184), 418 (7), 401 (1); populated only on `complete` rows | Failure-type detail beyond `lifecycle:state` (401 = auth, 418 = precondition) | Yes | Keep |
| `complete_service_time` | Full scheduled→complete span incl. queueing delay (populated only on `complete` rows) | NOT service time — misleading for duration analysis | No (misleading) | Keep raw, do not use for duration |
| `human_workstation_green_button_pressed` | Green-button press flag at human workstation (sparse: 42 rows) | Out of scope | No | Drop |
| `unsatisfied_condition_description` | Dict of unsatisfied preconditions at scheduling (light barriers, NFC, resource state); populated only on `scheduled` rows (8 rows) | Failure-cause detail for the 8 failed instances | Yes (diagnostic) | Keep |

## 3. Log Schema (spec section `log_schema`)

```yaml
log_schema:
  layout: lifecycle            # one row per lifecycle transition, 3 rows per activity instance
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  start_col: time:timestamp    # timestamp of the row; service start = timestamp of the 'start' row
  end_col: operation_end_time  # service end; actual_duration = operation_end_time - time:timestamp (start row)
  lifecycle_col: lifecycle:transition
  instance_col: event_id       # links the 3 rows of one activity instance (1:1 with identifier:id)
  enabled_value: scheduled     # request / queue entry
  start_value: start           # service start
  complete_value: complete     # completion; lifecycle:state on this row gives success/failure
  state_col: lifecycle:state
  success_values: [success]
  failure_values: [failure]
```

Notes:
- Waiting times are observable: `enabled` (scheduled) time is present for 100% of instances.
- `operation_end_time` is a per-row column: on the `start` row it equals the actual service end; on the `complete` row it equals the completion timestamp (161/192) or a slightly later end time (31/192). Duration must be computed from the **start row** only.
- `complete_service_time` measures scheduled→complete (includes queueing) and must not be used as service time.
- Verified: 192 instances × 3 rows, each with exactly one case/activity/resource; timestamps strictly ordered within every instance; 0 negative durations.

## 4. Observation Window (spec section `window`)

```yaml
window:
  t0: 2021-07-06T15:08:27.914751+00:00   # first 'scheduled' event
  t_end: 2021-07-06T16:01:31.117000+00:00 # last 'complete' event
  duration_s: 3183.20
```

## 5. Excluded Columns

Dropped (6): `human_workstation_green_button_pressed` (sparse, out of scope), `case:concept:name` (duplicate of `case`), `identifier:id` (redundant with `event_id`), `requested_service_url` (redundant with resource + parameters + case), `SubProcessID` (internal orchestration UUID), `current_task` (free text, redundant).

Kept but not used for duration: `complete_service_time` (scheduled→complete span incl. queueing).

## 6. Cleaning Summary

- Rows: 576 → 576 (no row removal, no duplicate removal — per instruction)
- Columns: 20 → 14 (6 dropped, see above)
- Output: `work_files/eventlog_cleaned.parquet`

## 7. Remaining Ambiguities / Decisions

1. **`operation_end_time` semantics** — it differs per row of an instance. Decision: treat the value on the `start` row as the actual service end (per authoritative context); the `complete`-row value is the completion timestamp (or slightly later).
2. **`event_id` vs `identifier:id` as instance key** — both are 1:1; chose `event_id` (integer, compact) as `instance_col`.
3. **`process_model_id` as variant** — 9 process models across 18 cases (some cases share a model, e.g. `WF_103_29`/`WF_103_30`); treated as the product-variant/process-model column.
4. **`parameters` parsing** — kept as raw string in the cleaned log; parsing into `start_position`, `end_position`, `quantity`, `workpiece_size` (plus `workpiece_thickness`, `hbw_slot`, `use_nfc`, `temper_intensity`, `sorting_machine_ejection_position`) is delegated to the downstream parameter-extraction step.
5. **`unsatisfied_condition_description`** — kept as diagnostic detail for the 8 failures (7× 418, 1× 401); not part of the log schema.
