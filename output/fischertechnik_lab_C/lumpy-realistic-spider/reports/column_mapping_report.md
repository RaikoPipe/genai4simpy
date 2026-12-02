# Column Mapping Report — fischertechnik_lab_C (run: lumpy-realistic-spider)

## 1. Dataset Summary

| Property | Value |
|---|---|
| Raw file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows (raw / cleaned) | 1137 / 1137 |
| Columns (raw / cleaned) | 20 / 14 |
| Activity instances | 379 (one `event_id` each; 3 rows per instance: scheduled / start / complete) |
| Cases (workpieces) | 37 |
| Activities | 21 |
| Resources | 15 |
| Outcomes | 374 success, 5 failure |
| Observation window | t0 = 2021-07-01 18:48:23.227 UTC, horizon ≈ 5461.5 s (~91 min) |

The log is a **lifecycle layout**: each activity instance appears as three rows
(`lifecycle:transition` = `scheduled` → `start` → `complete`), linked by `event_id`.
`time:timestamp` is the timestamp of each transition row; the service start time is the
`start` row's timestamp and the service end time is the `complete` row's timestamp.

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition row | Timestamp (start/end via lifecycle rows) | Yes | Keep — schema `start_col` |
| `operation_end_time` | End of the operation window for the row (planned/actual end) | Auxiliary timestamp | No (redundant for schema) | Keep (context) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` | Lifecycle column | Yes | Keep — schema `lifecycle_col` |
| `lifecycle:state` | State: `assigned` / `inProgress` / `success` / `failure` | Outcome column | Yes | Keep — schema `state_col` |
| `event_id` | Unique id of one activity instance (links its 3 rows) | Instance key | Yes | Keep — schema `instance_col` |
| `identifier:id` | Internal activity-instance identifier (1:1 with `event_id`) | Redundant id | No | **Drop** |
| `process_model_id` | Process model / product variant (e.g. `WF_101`) | Variant | Yes | Keep — schema `variant_col` |
| `case` | Workpiece id (e.g. `WF_101_25`) | Case id | Yes | Keep — schema `case_col` |
| `concept:name` | Activity name (e.g. `/hbw/unload`) | Activity | Yes | Keep — schema `activity_col` |
| `requested_service_url` | HTTP service URL incl. query params | Redundant with activity + resource + params | No | **Drop** |
| `org:resource` | Executing resource (e.g. `hbw_2`) | Resource | Yes | Keep — schema `resource_col` |
| `planned_operation_time` | Planned duration of the operation | Context / reference duration | Yes (context) | Keep |
| `parameters` | Activity parameters (slot, use_nfc, …) | Context | Yes (context) | Keep |
| `case:concept:name` | Duplicate of `case` | Redundant | No | **Drop** |
| `SubProcessID` | Sub-process uuid (only on `start` rows) | Redundant sub-process marker | No | **Drop** |
| `current_task` | Free-text task description (only on `start` rows) | Redundant free text | No | **Drop** |
| `response_status_code` | HTTP status of completion (200 / 401 / 418) | Failure detail | No (outcome already in `lifecycle:state`) | **Drop** |
| `complete_service_time` | Measured service duration (timedelta string, on `complete` rows) | Duration | Yes | Keep |
| `human_workstation_green_button_pressed` | Green-button flag at human workstation (45×1, 6×0, rest NaN) | Context (human activity) | Yes (context) | Keep |
| `unsatisfied_condition_description` | Failure reason (NFC mismatch / missing workpiece) | Failure detail | Yes (context) | Keep |

### Activities (21)
`/dm/cylindrical_drill`, `/dm/drill`, `/dm/lower`, `/hbw/get_empty_bucket`, `/hbw/store`,
`/hbw/store_empty_bucket`, `/hbw/unload`, `/hw/human_review`, `/mm/deburr`, `/mm/drill`,
`/mm/mill`, `/mm/transport_from_to`, `/ov/burn`, `/ov/temper`, `/pm/punch_gill`,
`/pm/punch_recesses`, `/pm/punch_ribbing`, `/sm/sort`, `/sm/transport`,
`/vgr/pick_up_and_transport`, `/wt/pick_up_and_transport`

### Resources (15)
`dm_2`, `hbw_1`, `hbw_2`, `hw_1`, `mm_1`, `mm_2`, `ov_1`, `ov_2`, `pm_1`, `sm_1`,
`sm_2`, `vgr_1`, `vgr_2`, `wt_1`, `wt_2`

### Variants (process models, 9)
`WF_101`, `WF_102`, `WF_103`, `WF_104`, `WF_105`, `WF_108`, `WF_109`, `WF_1106`, `WF_1107`

## 3. Log Schema (confirmed, stored in `simulation_spec.json` → `log_schema`)

| Field | Value |
|---|---|
| Layout | Lifecycle (3 rows per instance) |
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `variant_col` | `process_model_id` |
| `start_col` | `time:timestamp` (of the `start` row) |
| `end_col` | — (end = `time:timestamp` of the `complete` row) |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `enabled_value` (queue entry) | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

Verification (from `set_log_schema`): 379 instances, 37 cases, 21 activities, 15
resources; `enabled_observed_frac = 1.0` (waiting times fully observable);
`end_missing = 0`; state counts 374 success / 5 failure; no warnings.

## 4. Excluded Columns (6)

`identifier:id`, `case:concept:name`, `SubProcessID`, `current_task`,
`requested_service_url`, `response_status_code` — all redundant with the schema
columns or with each other (see mapping table).

## 5. Cleaning Summary

- Dropped 6 columns: `identifier:id`, `case:concept:name`, `SubProcessID`, `current_task`, `requested_service_url`, `response_status_code`.
- Rows dropped: 0 (no missing key values; no duplicate rows).
- Result: 1137 rows × 14 columns → `work_files/eventlog_cleaned.parquet`.

## 6. Failure Handling (confirmed)

The 5 failed instances are **real failures** and are to be modelled as a
per-activity failure probability that ends the case (scrap):

| Instance | Case | Activity | Resource | HTTP | Cause |
|---|---|---|---|---|---|
| 2155 | WF_104_17 | `/vgr/pick_up_and_transport` | vgr_1 | 418 | NFC read mismatch (business_key not found) |
| 2164 | WF_101_26 | `/hbw/unload` | hbw_2 | 401 | Workpiece not present in HBW |
| 2252 | WF_1107_13 | `/vgr/pick_up_and_transport` | vgr_1 | 418 | NFC read mismatch |
| 2322 | WF_101_28 | `/hbw/unload` | hbw_2 | 401 | Workpiece not present in HBW |
| 2378 | WF_103_27 | `/vgr/pick_up_and_transport` | vgr_1 | 418 | NFC read mismatch |

Failed instances are **excluded from success-duration statistics**.

## 7. Remaining Ambiguities

- `operation_end_time` on `scheduled`/`start` rows appears to be a planned/expected end
  time rather than the actual end; the actual end is the `complete` row's
  `time:timestamp`. Kept as context only.
- `planned_operation_time` is a per-row planned duration; useful as a reference for
  duration modelling but not part of the schema.
- `human_workstation_green_button_pressed` is only populated for `/hw/human_review`
  rows (51 of 51 human-review instances); treated as context for the human activity.
