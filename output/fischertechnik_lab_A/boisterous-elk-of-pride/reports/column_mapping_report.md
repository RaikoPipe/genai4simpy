# Column Mapping Report — fischertechnik_lab_A / boisterous-elk-of-pride

## 1. Dataset Summary

- **Source file:** `work_files/eventlog.parquet` (cleaned: `work_files/eventlog_cleaned.parquet`)
- **Shape:** 576 rows × 20 columns (576 rows × 15 columns after cleaning)
- **Structure:** lifecycle layout — each activity instance appears as exactly **3 rows** linked by `identifier:id`: `scheduled` → `start` → `complete` (192 instances × 3 = 576 rows; verified: 0 instances with wrong row order).
- **Time span:** 2021-07-06 15:08:27.914 → 15:62:31 (t0 = 2021-07-06T15:08:27.914751+00:00, horizon T ≈ 3183 s ≈ 53 min).
- **Entities:** 18 cases (workpieces/orders), 9 process models (product variants), 20 activities, 15 resources.
- **Outcomes:** 184 success / 8 failure (failures: 7× HTTP 418 "precondition not met", 1× HTTP 401 "not authorised"). Failed operations are retried as new activity instances of the same case (e.g. `/vgr/pick_up_and_transport` occurs 2–5 times per case).
- **Data quality:** 0 fully duplicate rows; no missing values in any key column. Missing values exist only in columns that are populated on specific lifecycle rows (see table).

## 2. Column Mapping

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle event (row time) | Timestamp: request time on `scheduled` row, service start on `start` row, service end on `complete` row | Yes | Keep — `start_col` of log schema |
| `operation_end_time` | End of the operation; on `start` rows = service end, on `complete` rows = completion time | Timestamp: service end | Yes | Keep — `end_col` of log schema |
| `lifecycle:transition` | Lifecycle stage: `scheduled` / `start` / `complete` (192 each) | Lifecycle column | Yes | Keep — `lifecycle_col` |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome/status column | Yes | Keep — `state_col` |
| `event_id` | Integer event id, constant across the 3 rows of one instance (192 unique) | Instance identifier (redundant with `identifier:id`) | No | Keep (harmless, not used by schema) |
| `identifier:id` | Activity-instance id (e.g. `a_31933`), links the 3 lifecycle rows | Instance identifier | Yes | Keep — `instance_col` |
| `process_model_id` | Product variant / workflow model (WF_101…WF_1107, 9 values) | Variant | Yes | Keep — `variant_col` |
| `case` | Workpiece/order id (e.g. `WF_105_22`, 18 values) | Case identifier | Yes | Keep — `case_col` |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`, 20 values) | Activity | Yes | Keep — `activity_col` |
| `requested_service_url` | Full HTTP URL of the service request (encodes resource, parameters, business_key) | Redundant with `org:resource` + `parameters` | No | **Drop** |
| `org:resource` | Executing machine (15 values; suffix `_1`/`_2` = shop floor) | Resource | Yes | Keep — `resource_col` |
| `planned_operation_time` | Nominal (planned) duration, e.g. `0 days 00:00:46` | Planned duration (not observed) | Yes | Keep |
| `parameters` | Activity parameters as nested list (positions, slots, NFC flag) | Activity parameters | Yes | Keep |
| `case:concept:name` | Duplicate of `case` (identical in all 576 rows) | Redundant | No | **Drop** |
| `SubProcessID` | UUID, only on `start` rows (191 of 192; 1 missing) | Internal process id, not needed | No | **Drop** |
| `current_task` | Free-text task description, only on `start` rows (186 of 192) | Redundant with `concept:name` | No | **Drop** |
| `response_status_code` | HTTP status on `complete` rows: 200 (184), 418 (7, precondition not met), 401 (1, not authorised) | Failure detail | Yes | Keep |
| `complete_service_time` | Total elapsed time scheduled → complete (incl. queueing), on `complete` rows | Derived duration (recomputable) | Yes | Keep |
| `human_workstation_green_button_pressed` | Sparse flag (42 rows, hw activities only) | Not needed for simulation | No | **Drop** |
| `unsatisfied_condition_description` | Detail of failed precondition checks, only on failed instances (8 rows) | Failure detail | Yes | Keep |

## 3. Log Schema (confirmed via `set_log_schema`)

Layout: **lifecycle** (one row per lifecycle transition).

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

**Verification (returned by `set_log_schema`):** 192 instances, 18 cases, 20 activities, 15 resources; `enabled_observed_frac = 1.0` (waiting times fully observable); `end_missing = 0`; state counts 184 success / 8 failure; **no warnings**. Sample instances show consistent ordering enabled ≤ start ≤ end.

**Duration semantics (verified numerically):**
- **Service time** = `operation_end_time` − `time:timestamp` on the `start` row (mean ≈ 32 s, max ≈ 246 s).
- **`complete_service_time`** = scheduled → complete, i.e. service time + queueing delay (matches `operation_end_time(complete)` − `time:timestamp(scheduled)` exactly for all 192 instances).
- **`planned_operation_time`** is the nominal planned duration, not the observed one.

## 4. Excluded Columns

Dropped (5): `requested_service_url`, `case:concept:name`, `SubProcessID`, `current_task`, `human_workstation_green_button_pressed` — redundant, internal, or explicitly not needed.

## 5. Cleaning Summary

- Dropped 5 columns (above).
- Dropped 0 rows for missing key values (`case`, `identifier:id`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `lifecycle:transition` all complete).
- Dropped 0 duplicate rows (none present).
- **Result:** 576 rows × 15 columns → `work_files/eventlog_cleaned.parquet`. No rows removed; the log schema is fully intact.

## 6. Decisions Made in Autonomous Mode (no user input)

1. **`identifier:id` chosen as instance_col** over `event_id` (string id, semantically the activity-instance identifier; `event_id` is a redundant numeric twin).
2. **`case` chosen over `case:concept:name`** (identical values; the latter dropped as redundant).
3. **`end_col = operation_end_time`** (not `time:timestamp` of the complete row): on `complete` rows the two differ by up to ~31 s for 31 instances, and `complete_service_time` matches `operation_end_time(complete)` − scheduled time exactly, confirming `operation_end_time` is the true completion instant.
4. **`process_model_id` as variant** per provided context (product variant / workflow model).
5. **Kept** `planned_operation_time`, `response_status_code`, `complete_service_time`, `unsatisfied_condition_description`, `parameters` as simulation-relevant (planned durations, failure detail, derived durations, activity parameters).
6. **Dropped** `human_workstation_green_button_pressed` per context ("sparse and not needed").

## 7. Remaining Ambiguities

- None blocking. Minor notes:
  - `SubProcessID` has 1 missing value on a `start` row and `current_task` 6 — both dropped, so no impact.
  - `operation_end_time` on `scheduled` rows equals the instance's operation end (pre-filled); only the `start`/`complete` rows are used by the schema.
  - The 8 failed instances each have a retry as a new instance of the same case; the schema treats each instance independently, which matches the intended semantics.
