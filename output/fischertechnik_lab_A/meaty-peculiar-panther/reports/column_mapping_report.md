# Column Mapping Report — Fischertechnik Lab A Event Log

## 1. Dataset Summary
- **Source:** `eventlog.parquet` (raw), cleaned output: `eventlog_cleaned.parquet`
- **Shape:** 576 rows × 20 columns (raw) → 576 rows × 22 columns (cleaned; 9 parsed parameter columns added, 7 columns dropped)
- **Structure:** lifecycle layout — 3 rows per activity instance (`scheduled` → `start` → `complete`), 192 instances, 18 cases, 20 activities, 15 resources
- **Observation window:** `t0 = 2021-07-06T15:08:27.914751+00:00`, duration `T ≈ 3183.2 s` (≈ 53 min; last event `2021-07-06T16:01:31.117000+00:00`)
- **Outcomes:** 184 success / 8 failure (failures: 5× `/vgr/pick_up_and_transport` on `vgr_1` with HTTP 418, 2× `/hbw/store_empty_bucket` on `hbw_2` with 418, 1× `/hbw/unload` on `hbw_2` with 401)
- **Data quality:** 0 duplicate rows; missingness is structural (columns populated only on specific lifecycle transitions), not random

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event time of the lifecycle transition (ISO 8601, UTC) | Timestamp of request (`scheduled`), service start (`start`), completion (`complete`) | Yes | Keep |
| `operation_end_time` | Timestamp of the actual service end (constant per instance; on the `start` row it is the authoritative service-end time) | Service end → `actual_duration = operation_end_time(start row) − time:timestamp(start row)` | Yes | Keep |
| `lifecycle:transition` | Lifecycle transition: `scheduled` / `start` / `complete` | Lifecycle column (request / start / complete) | Yes | Keep |
| `lifecycle:state` | State at transition: `assigned` / `inProgress` / `success` / `failure` | Outcome column (success/failure) | Yes | Keep |
| `identifier:id` | Activity-instance id (`a_…`), 1:1 with `event_id` | Instance column linking the 3 rows of one activity instance | Yes | Keep |
| `event_id` | Integer event id, 1:1 with `identifier:id` | Redundant instance id | No | Drop (redundant) |
| `process_model_id` | Process model / product variant (`WF_101`…`WF_1107`, 9 values) | Variant column | Yes | Keep |
| `case` | Case / work-piece id (`WF_103_30` = variant + sequence) | Case column | Yes | Keep |
| `case:concept:name` | Identical to `case` (verified 100% equal) | Redundant | No | Drop (redundant) |
| `concept:name` | Activity name (20 values, e.g. `/vgr/pick_up_and_transport`, `/ov/burn`) | Activity column | Yes | Keep |
| `org:resource` | Executing resource (15 values: `vgr_1/2`, `hbw_1/2`, `mm_1/2`, `ov_1/2`, `sm_1/2`, `wt_1`, `hw_1`, `dm_2`, `pm_1`) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned (nominal) service duration (timedelta string) | Reference only — actual duration supersedes it | Low priority | Keep (reference) |
| `parameters` | String-encoded dict of activity parameters | Source for parsed parameter columns | Yes | Drop after parsing |
| `requested_service_url` | REST URL of the service request (resource/positions embedded as query params) | Redundant with `org:resource` + parsed parameters | No | Drop |
| `response_status_code` | HTTP status on completion: 200 / 418 (precondition) / 401 (auth) | Failure-type detail beyond `lifecycle:state` | Yes | Keep |
| `complete_service_time` | Full scheduled→complete span (includes queueing delay), on `complete` rows only | NOT service time — superseded by `operation_end_time` | No | Keep (reference, do not use for duration) |
| `SubProcessID` | UUID of the calling sub-process, only on `start` rows (191/192) | Provenance, not needed for simulation | No | Drop |
| `current_task` | Free-text task description, only on `start` rows (186/192) | Redundant with `concept:name` + parameters | No | Drop |
| `human_workstation_green_button_pressed` | Green-button flag at human workstation (14 rows) | Sparse, out of scope | No | Drop |
| `unsatisfied_condition_description` | Dict of unsatisfied preconditions (light barriers, NFC, resource state) on the 8 failed instances | Failure-cause detail | Yes | Keep |
| `start_position` *(parsed)* | Start position of transport activities (342/576) | Activity parameter | Yes | Add |
| `end_position` *(parsed)* | End position of transport activities (342/576) | Activity parameter | Yes | Add |
| `quantity` *(parsed)* | Number of holes/punches (4/6/8/10) on drill/punch activities (33/576) | Activity parameter | Yes | Add |
| `workpiece_size` *(parsed)* | Workpiece size: `regular/middle/large/maxi` (burn) or drill diameter `30/40/50/60` (57/576) | Activity parameter | Yes | Add |
| `hbw_slot` *(parsed)* | High-bay-warehouse slot position (138/576) | Activity parameter | Yes | Add |
| `use_nfc` *(parsed)* | NFC reader usage flag (156/576) | Activity parameter | Yes | Add |
| `temper_intensity` *(parsed)* | Oven tempering intensity (15/576) | Activity parameter | Yes | Add |
| `burn_workpiece_thickness` *(parsed)* | Workpiece thickness `thin/thick` (39/576) | Activity parameter | Yes | Add |
| `sorting_machine_ejection_position` *(parsed)* | Sorting-machine ejection position 1–3 (12/576) | Activity parameter | Yes | Add |

## 3. Log Schema (confirmed via `set_log_schema`)
- **Layout:** lifecycle (one row per lifecycle transition)
- **case_col:** `case`
- **activity_col:** `concept:name`
- **resource_col:** `org:resource`
- **variant_col:** `process_model_id`
- **lifecycle_col:** `lifecycle:transition`
- **instance_col:** `identifier:id`
- **enabled_value (request/queue entry):** `scheduled`
- **start_value (service start):** `start`
- **complete_value (completion):** `complete`
- **start_col:** `time:timestamp` (timestamp of the respective transition row)
- **end_col:** `operation_end_time` (service end; authoritative on the `start` row)
- **state_col:** `lifecycle:state`, success = `success`, failure = `failure`
- **Duration rule:** `actual_duration = operation_end_time − time:timestamp` evaluated on the `start`-transition row only. `complete_service_time` is NOT used (it spans scheduled→complete and includes queueing delay).
- **Verification:** 192 instances, 18 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times observable); `end_missing = 0`; no warnings. Sample instance: `WF_101_30 / /hbw/unload @ hbw_2`: enabled 0.0 s → start 3.52 s → end 55.77 s, success.
- **Window:** `t0 = 2021-07-06T15:08:27.914751+00:00`, `T = 3183.202249 s`

## 4. Excluded Columns
`event_id` (redundant with `identifier:id`), `case:concept:name` (identical to `case`), `parameters` (replaced by parsed columns), `requested_service_url` (redundant), `SubProcessID` (provenance only), `current_task` (free text, redundant), `human_workstation_green_button_pressed` (sparse, out of scope).

## 5. Cleaning Summary
- **Rows:** 576 → 576 (no row removal, no duplicate removal — per instruction; 0 duplicates existed)
- **Columns:** 20 → 22 (7 dropped, 9 parsed parameter columns added)
- **Transformations:** `parameters` string-dict parsed into `start_position`, `end_position`, `quantity`, `workpiece_size` (+ `hbw_slot`, `use_nfc`, `temper_intensity`, `burn_workpiece_thickness`, `sorting_machine_ejection_position` for completeness)
- **Saved:** `eventlog_cleaned.parquet`

## 6. Remaining Ambiguities / Notes
- `operation_end_time` is constant per instance; on `complete` rows it equals the complete timestamp for 161/192 instances and is up to ~31 s earlier for 31 (likely recorded at service end, logged at completion). The `start`-row value is used as the service end, per the binding semantics.
- `workpiece_size` mixes two domains: qualitative sizes (`regular/middle/large/maxi`) for `/ov/burn` and numeric drill diameters (`30/40/50/60`) for drill activities. Kept as one column per instruction; downstream consumers should branch on activity.
- `quantity` values are strings (`'4'`, `'6'`, `'8'`, `'10'`); kept as-is.
- 42 instances have empty parameter children (e.g. `/hw/human_review`) — parsed columns are NaN for those, which is expected.
