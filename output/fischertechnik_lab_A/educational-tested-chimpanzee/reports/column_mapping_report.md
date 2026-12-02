# Column Mapping Report — fischertechnik_lab_A / educational-tested-chimpanzee

Source: `work_files/eventlog.parquet` (576 rows × 20 columns, 0.33 MB)

## 1. Dataset Summary

- **Layout**: lifecycle event log. Each activity execution (instance) appears as exactly **3 rows** linked by `identifier:id`: `scheduled` (request queued at the resource), `start` (service begins), `complete` (service ends). 192 instances × 3 = 576 rows.
- **Observation window**: 2021-07-06 15:08:27.914751 → 16:01:31.117 UTC (T ≈ 3183.2 s ≈ 53.1 min).
- **Entities**: 18 cases (workpieces/orders), 9 process models (product variants), 20 activities, 15 resources (machines; suffix `_1`/`_2` = shop floor).
- **Outcomes**: 184 success, 8 failure (7× HTTP 418 precondition not met, 1× HTTP 401 not authorised). A retry of a failed operation appears as a **new activity instance** of the same case.
- **Data quality**: no missing values in any key column; no fully duplicate rows. See §5.

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event time of the row (ISO-8601, UTC, µs precision). On `scheduled` row = request/queue entry; on `start` row = service start; on `complete` row = service end. | Timestamp (request & service start) | Yes | Keep — `start_col`, request time |
| `operation_end_time` | Datetime. On the **complete** row: actual service end (service time = this − `time:timestamp` of the start row). On scheduled/start rows: a *predicted* end time (differs from actual end by up to ~31 s) — not the observed end. | Timestamp (service end) | Yes | Keep — `end_col` (read from complete row only) |
| `lifecycle:transition` | Row type: `scheduled` / `start` / `complete` (192 each). | Lifecycle transition | Yes | Keep — `lifecycle_col` |
| `lifecycle:state` | Row state: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete). | Outcome state | Yes | Keep — `state_col` |
| `identifier:id` | Activity instance id (e.g. `a_31551`), 192 unique; links the 3 rows of one instance. | Instance identifier | Yes | Keep — `instance_col` |
| `event_id` | Integer event id, 1:1 with `identifier:id` (redundant). | Instance identifier (redundant) | No | Keep (harmless) / candidate for drop |
| `case` | Workpiece/order id (e.g. `WF_101_30`), 18 unique. | Case id | Yes | Keep — `case_col` |
| `case:concept:name` | Identical to `case` on every row (verified). | Case id (redundant) | No | Candidate for drop |
| `process_model_id` | Product variant / workflow model (WF_101…WF_1107), 9 unique. | Variant | Yes | Keep — `variant_col` |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`), 20 unique. | Activity | Yes | Keep — `activity_col` |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`), 15 unique; suffix `_1`/`_2` = shop floor. | Resource | Yes | Keep — `resource_col` |
| `planned_operation_time` | Nominal (planned) operation duration, timedelta string (e.g. `0 days 00:00:52`), 24 distinct values. **Not** the observed duration. | Planned duration | Yes | Keep |
| `complete_service_time` | Timedelta on complete rows only: scheduled → complete, i.e. **includes queueing delay** (verified: equals `operation_end_time` − scheduled `time:timestamp` exactly). | Total flow time (derived) | No (derivable) | Candidate for drop |
| `response_status_code` | HTTP status on complete rows only: 200 = success, 418 = precondition not met (7), 401 = not authorised (1). | Failure detail | Yes | Keep |
| `unsatisfied_condition_description` | Failed-precondition detail (JSON of unsatisfied checks / ValueError text); present on all 3 rows of the 8 failed instances only. | Failure detail | Yes | Keep |
| `parameters` | Activity parameters as dict string (positions, quantity, NFC flag); identical across the 3 rows of an instance. | Activity parameters | Maybe (positions) | Keep |
| `requested_service_url` | Service request URL incl. resource, start/end positions, business_key; 132 unique; redundant with `org:resource` + `parameters`. | — | No | Candidate for drop |
| `SubProcessID` | UUID on start rows only (191/192; missing for the 401-failure instance `a_34455`). Internal subprocess id. | — | No | Candidate for drop |
| `current_task` | Human-readable task description on start rows only (186/192). | — | No | Candidate for drop |
| `human_workstation_green_button_pressed` | 0/1 flag, sparse (14 instances, `/hw/human_review` only). | — | No (per data semantics: not needed) | Candidate for drop |

## 3. Log Schema (confirmed via `set_log_schema`)

Lifecycle layout, 3 rows per activity instance:

| Field | Value |
|---|---|
| case_col | `case` |
| activity_col | `concept:name` |
| resource_col | `org:resource` |
| variant_col | `process_model_id` |
| instance_col | `identifier:id` |
| lifecycle_col | `lifecycle:transition` |
| enabled_value (request / queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (service end) | `complete` |
| start_col | `time:timestamp` (of the `start` row) |
| end_col | `operation_end_time` (of the `complete` row) |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verified by the tool: 192 instances, 18 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0`, `end_missing = 0`, states 184 success / 8 failure, no warnings. Sample instance: `WF_101_30 / /hbw/unload @ hbw_2`: enabled 0.0 s → start 3.52 s → end 55.77 s (service ≈ 52.25 s vs planned 52 s).

Derived quantities:
- **Service time** = `operation_end_time` (complete row) − `time:timestamp` (start row).
- **Queueing delay** = `time:timestamp` (start row) − `time:timestamp` (scheduled row).
- **Total flow time** = `complete_service_time` (complete row) = service + queueing.

## 4. Observation Window

- Start (t0): 2021-07-06 15:08:27.914751+00:00
- End: 2021-07-06 16:01:31.117000+00:00
- Duration T ≈ 3183.2 s (≈ 53.1 min)
- All 192 instances are fully observed (each has scheduled + start + complete rows); no censored instances. 4 cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) entered the system late (first `scheduled` at 15:41–15:46) and therefore have only 1–4 instances.

## 5. Data Quality Notes

- **Missing values** (all in non-key, row-type-specific columns): `SubProcessID` 385 (start rows only, 1 of 192 missing), `current_task` 390 (start rows only, 6 of 192 missing), `response_status_code` / `complete_service_time` 384 (complete rows only), `unsatisfied_condition_description` 552 (8 failed instances only), `human_workstation_green_button_pressed` 534 (14 instances only). No missing values in any key column.
- **Duplicates**: 0 fully duplicate rows. `case:concept:name` is a full duplicate of `case`; `event_id` is 1:1 with `identifier:id`.
- **Anomalies**:
  - `operation_end_time` has row-dependent semantics (actual end only on complete rows; predicted end on scheduled/start rows) — must be read from the complete row.
  - 8 failed instances (418×7, 401×1); the 401 failure (`a_34455`, `/hbw/unload`, WF_108_18) has near-zero service time (0.016 s) and is missing `SubProcessID`.
  - Retries of failed operations are new instances of the same case (e.g. WF_103_29 has 4 `/vgr/pick_up_and_transport` instances, one failed).
  - Timestamps are timezone-aware UTC with microsecond precision; `planned_operation_time` and `complete_service_time` are timedelta strings requiring parsing.

## 6. Recommended Cleaning (not yet applied — pending confirmation)

- Drop columns: `case:concept:name`, `requested_service_url`, `SubProcessID`, `current_task`, `human_workstation_green_button_pressed`, `complete_service_time` (derivable), optionally `event_id` (redundant with `identifier:id`).
- No row drops needed (no missing key values, no duplicates).

## 7. Remaining Ambiguities

- `operation_end_time` on scheduled/start rows is a predicted end time; its exact computation (planned end vs. re-estimate) is not fully pinned down — irrelevant for simulation since only the complete-row value is used.
- Whether the 4 late-entering cases represent a second production batch or a restart is not stated; they are treated as ordinary cases.
