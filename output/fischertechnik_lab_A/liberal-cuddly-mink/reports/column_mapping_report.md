# Column Mapping Report — fischertechnik_lab_A

Run dir: `/beegfs2/scratch/rreider/genai4simpy/output/fischertechnik_lab_A/liberal-cuddly-mink`
Raw log: `work_files/eventlog.parquet` (576 rows × 20 cols) → Cleaned: `work_files/eventlog_cleaned.parquet` (576 rows × 21 cols)

## 1. Dataset Summary

- **Layout:** lifecycle layout — 3 rows per activity instance (`scheduled` → `start` → `complete`), 192 instances, 18 cases, 20 activities, 15 resources.
- **Observation window:** 2021-07-06 15:08:27.914751+00:00 → 2021-07-06 16:01:31.117000+00:00 (T ≈ 3183.2 s).
- **Outcomes:** 184 success, 8 failure (7× HTTP 418 precondition, 1× HTTP 401 auth), all on `complete` rows.
- **Data quality:** no duplicate rows; missingness is structural (per-transition columns), not random.

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp of the lifecycle transition; service start on `start` rows | Yes | Keep (schema `start_col`) |
| `operation_end_time` | Service end timestamp | Service end; actual_duration = `operation_end_time` − `time:timestamp` of the `start` row | Yes | Keep (schema `end_col`) |
| `lifecycle:transition` | `scheduled` / `start` / `complete` | Lifecycle transition | Yes | Keep (schema `lifecycle_col`) |
| `lifecycle:state` | `assigned` / `inProgress` / `success` / `failure` | Outcome on `complete` rows | Yes | Keep (schema `state_col`) |
| `event_id` | Integer event id (1:1 with `identifier:id`) | Instance identifier (redundant) | No | Keep (harmless) |
| `identifier:id` | Activity-instance id (`a_…`), 192 unique | Instance key linking the 3 lifecycle rows | Yes | Keep (schema `instance_col`) |
| `process_model_id` | Process model / variant (`WF_101`…`WF_1107`, 9 values) | Product variant / process model | Yes | Keep (schema `variant_col`) |
| `case` | Case id (`WF_xxx_n`, 18 unique) | Case / work-piece id | Yes | Keep (schema `case_col`) |
| `concept:name` | Activity name (`/vgr/pick_up_and_transport` etc., 20 values) | Activity | Yes | Keep (schema `activity_col`) |
| `requested_service_url` | REST URL of the requested service (encodes resource, positions, business_key) | Redundant with parsed columns | No | Keep (reference) |
| `org:resource` | Executing resource (`hbw_1`, `vgr_2`, …, 15 values) | Resource | Yes | Keep (schema `resource_col`) |
| `planned_operation_time` | Planned service duration (timedelta string) | Reference only — actual duration supersedes it | Low | Keep (reference) |
| `parameters` | Stringified dict of activity parameters | Source for parsed columns | Yes | **Dropped** after parsing |
| `case:concept:name` | Duplicate of `case` (verified identical) | Redundant | No | **Dropped** |
| `SubProcessID` | UUID present only on `start` rows (191/192) | Internal subprocess id | No | Keep (reference) |
| `current_task` | Free-text task description on `start` rows | Redundant with `concept:name` | No | Keep (reference) |
| `response_status_code` | HTTP status on `complete` rows (200/418/401) | Failure-type detail beyond `lifecycle:state` | Yes | Keep |
| `complete_service_time` | Full scheduled→complete span incl. queueing (on `complete` rows) | **Not** service time (mean +82.8 s vs actual) | No | Keep (reference, do not use for durations) |
| `human_workstation_green_button_pressed` | Green-button flag on `/hw/human_review` rows | Sparse, out of scope | No | **Dropped** |
| `unsatisfied_condition_description` | Precondition details on failed `complete` rows | Failure diagnostics | Yes | Keep |
| `start_position` *(new)* | Parsed from `parameters.parameter_start_position` | Activity parameter (342 non-null) | Yes | Added |
| `end_position` *(new)* | Parsed from `parameters.parameter_end_position` | Activity parameter (342 non-null) | Yes | Added |
| `quantity` *(new)* | Parsed from `parameters.parameter_quantity` (Int64; 33 non-null, values 4–10) | Activity parameter | Yes | Added |
| `workpiece_size` *(new)* | Parsed from `parameters.parameter_burn_workpiece_size` (57 non-null: regular/large/middle/maxi/30/40/50/60) | Activity parameter | Yes | Added |

Other parameter keys exist but are activity-specific and not requested for parsing: `parameter_burn_workpiece_thickness`, `parameter_use_nfc`, `parameter_sorting_machine_ejection_position`, `parameter_hbw_slot`, `parameter_temper_intensity` (still recoverable from `requested_service_url` if needed).

## 3. Log Schema (confirmed via `set_log_schema`)

- **Layout:** lifecycle — one row per transition, 3 rows per instance.
- `case_col=case`, `activity_col=concept:name`, `resource_col=org:resource`, `variant_col=process_model_id`
- `start_col=time:timestamp`, `end_col=operation_end_time`
- `lifecycle_col=lifecycle:transition`, `instance_col=identifier:id`
- `enabled_value=scheduled`, `start_value=start`, `complete_value=complete`
- `state_col=lifecycle:state`, success=`success`, failure=`failure`
- Verified: 192 instances, 18 cases, 20 activities, 15 resources; `enabled_observed_frac=1.0` (waiting times observable); 0 missing end times; no warnings.
- **Duration rule:** actual_duration = `operation_end_time` − `time:timestamp` of the `start` row (mean 31.9 s, min 0.016 s, max 245.7 s, no negatives). `complete_service_time` is NOT used (includes queueing).

## 4. Observation Window

- `t0` = 2021-07-06T15:08:27.914751+00:00, `T` = 3183.202249 s (≈ 53.1 min), end = 2021-07-06T16:01:31.117000+00:00.

## 5. Cleaning Summary

- **Dropped columns (3):** `human_workstation_green_button_pressed` (sparse, out of scope), `case:concept:name` (exact duplicate of `case`), `parameters` (replaced by parsed columns).
- **Added columns (4):** `start_position`, `end_position`, `quantity`, `workpiece_size`.
- **Rows:** none dropped (576 → 576); **duplicates:** none removed (0 present).
- Saved to `work_files/eventlog_cleaned.parquet`.

## 6. Remaining Ambiguities

- `workpiece_size` mixes categorical (`regular/large/middle/maxi`) and numeric (`30/40/50/60`) encodings — likely two size systems (burn size class vs. mm dimension); kept as-is per instruction.
- `SubProcessID` is missing on exactly one instance (191/192) — not used by the schema, no impact.
- `event_id` and `identifier:id` are 1:1; `identifier:id` chosen as instance key (semantic).
- `planned_operation_time` kept for reference only; actual durations supersede it.
