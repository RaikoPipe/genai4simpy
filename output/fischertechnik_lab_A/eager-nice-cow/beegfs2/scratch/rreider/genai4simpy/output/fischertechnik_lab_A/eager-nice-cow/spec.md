# Spec — fischertechnik_lab_A (eager-nice-cow)

## log_schema

Cleaned event-log schema. File: `work_files/eventlog_cleaned.parquet`
(576 rows × 22 columns; 192 activity instances × 3 lifecycle transitions each; 18 cases; 20 activities; 15 resources).

### Layout

Lifecycle layout: one row per lifecycle transition (`scheduled` → `start` → `complete`);
rows of one activity instance are linked by `identifier:id`.

### Columns

| Column | Type | Semantics |
|---|---|---|
| `time:timestamp` | str (ISO-8601, UTC) | Timestamp of the lifecycle transition. On `start` rows: service start (queue exit). On `scheduled` rows: request / queue entry (waiting time = start − scheduled). On `complete` rows: completion time. |
| `operation_end_time` | str (ISO-8601, UTC) | Service end time. On `start` rows: actual service end ⇒ **actual_duration = operation_end_time(start row) − time:timestamp(start row)**. On `complete` rows it equals the completion timestamp. |
| `lifecycle:transition` | str | Lifecycle transition: `scheduled` (request/queue entry), `start` (service start), `complete` (service end). |
| `lifecycle:state` | str | Outcome/state per transition: `assigned` (scheduled), `inProgress` (start), `success` / `failure` (complete). 184 success, 8 failure. |
| `event_id` | int64 | Numeric id of the activity instance (1:1 with `identifier:id`). |
| `identifier:id` | str | Activity-instance id (e.g. `a_32642`); links the 3 rows of one instance. Instance key. |
| `process_model_id` | str | Product variant / process model (e.g. `WF_101`, `WF_1106`). 9 variants. |
| `case` | str | Case / work-piece id (e.g. `WF_101_30`); prefix encodes the variant. 18 cases. |
| `concept:name` | str | Activity name (e.g. `/vgr/pick_up_and_transport`). 20 activities. |
| `requested_service_url` | str | REST URL of the requested service incl. resource and parameter query string. |
| `org:resource` | str | Executing resource (e.g. `vgr_1`, `hbw_2`). 15 resources. |
| `planned_operation_time` | str (timedelta) | Planned (nominal) service duration. Kept for reference only; actual duration supersedes it. |
| `parameters` | str (Python-dict repr) | Raw parameter dict `{'value': None, 'children': [(key, value), ...]}`. Parsed into the columns below. |
| `SubProcessID` | str | UUID of the executing subprocess; populated only on `start` rows (191/192). |
| `current_task` | str | Free-text task description; populated mostly on `start` rows. |
| `response_status_code` | float64 | HTTP status of the service response on `complete` rows: 200 (184), 418 precondition (7), 401 auth (1). Failure-type detail beyond `lifecycle:state`. |
| `complete_service_time` | str (timedelta) | Full scheduled→complete span (includes queueing delay). NOT service time; retained for reference only. |
| `unsatisfied_condition_description` | str | Precondition-check detail for failed completions (8 rows). |
| `start_position` | str | Parsed from `parameters.parameter_start_position`; transport source position. 342/576 rows. |
| `end_position` | str | Parsed from `parameters.parameter_end_position`; transport target position. 342/576 rows. |
| `quantity` | Int64 | Parsed from `parameters.parameter_quantity`; workpiece count (3–10). 33/576 rows. |
| `workpiece_size` | str | Parsed from `parameters.parameter_burn_workpiece_size`; mixed domain — categorical (`regular`, `middle`, `large`, `maxi`) and numeric (`30`–`60`); kept as string. 57/576 rows. |

### Log schema (for deterministic tools)

- case_col: `case`
- activity_col: `concept:name`
- resource_col: `org:resource`
- variant_col: `process_model_id`
- lifecycle_col: `lifecycle:transition`
- instance_col: `identifier:id`
- enabled_value (request / queue entry): `scheduled`
- start_value (service start): `start`
- complete_value (completion): `complete`
- start_col: `time:timestamp`
- end_col: `operation_end_time`
- state_col: `lifecycle:state`, success_values: [`success`], failure_values: [`failure`]

### Dropped columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (42/576), out of scope (confirmed decision). |
| `case:concept:name` | Exact duplicate of `case` (verified 100% equal). |

### Cleaning summary

- Rows: 576 → 576 (no row or duplicate removal, per confirmed decision).
- Columns: 20 → 18 after drops, +4 parsed parameter columns = 22.
- No missing values in any schema-relevant key column (`case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`, `operation_end_time`).
