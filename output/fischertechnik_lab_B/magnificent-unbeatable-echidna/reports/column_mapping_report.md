# Column Mapping Report — fischertechnik_lab_B / magnificent-unbeatable-echidna

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows | 1383 (461 activity instances × 3 lifecycle rows each) |
| Columns | 20 raw → 13 after cleaning |
| Cases (workpieces/orders) | 38 |
| Activity instances | 461 (452 success, 9 failure) |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants (process models) | 9 |
| Observation window | 2021-06-30 15:24:34.013477+00:00 → 2021-06-30 17:03:37.726000+00:00 (T ≈ 5943.7 s ≈ 99.1 min) |
| Missing values | 6358 cell-level (22.99%), all in non-key columns; no missing values in any schema key column |
| Duplicate rows | 0 |

The log is a **lifecycle layout**: each activity instance appears as exactly three rows linked by `identifier:id`, in the order `scheduled` → `start` → `complete` (verified: all 461 instances follow this exact sequence).

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Timestamp of the lifecycle transition (ISO8601, mixed precision — parse with `format='ISO8601'`) | Event time; service start on `start` rows, queue entry on `scheduled` rows, service end on `complete` rows | Yes | Keep (start_col) |
| `operation_end_time` | End timestamp of the service for the instance (identical value on all 3 rows of an instance) | Service end; service time = `operation_end_time` − `time:timestamp` of the `start` row | Yes | Keep (end_col) |
| `lifecycle:transition` | Lifecycle stage: `scheduled` (461) / `start` (461) / `complete` (461) | Lifecycle column | Yes | Keep (lifecycle_col) |
| `lifecycle:state` | State: `assigned` (scheduled rows), `inProgress` (start rows), `success`/`failure` (complete rows) | Outcome column | Yes | Keep (state_col) |
| `identifier:id` | Activity-instance id (e.g. `a_18089`), 461 unique, links the 3 rows of one instance | Instance key | Yes | Keep (instance_col) |
| `event_id` | Integer id, 1:1 with `identifier:id` (redundant) | — | No | Drop |
| `case` | Workpiece/order id (e.g. `WF_101_18`), 38 unique | Case id | Yes | Keep (case_col) |
| `case:concept:name` | Identical to `case` in every row (verified) | — | No | Drop |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`), 20 unique | Activity | Yes | Keep (activity_col) |
| `process_model_id` | Product variant / workflow model (WF_101 … WF_1107), 9 unique | Variant | Yes | Keep (variant_col) |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`); suffix `_1`/`_2` = shop floor; constant across the 3 rows of an instance | Resource | Yes | Keep (resource_col) |
| `planned_operation_time` | Nominal (planned) duration as timedelta string (e.g. `0 days 00:00:47`), 22 unique values; **not** observed duration | Planned processing time | Yes | Keep |
| `parameters` | Activity parameters as nested dict string (positions, slots, nfc flag); 1 missing | Activity parameters | Yes | Keep |
| `response_status_code` | HTTP status on `complete` rows: 200 (452), 418 precondition not met (7), 401 not authorised (2); null on scheduled/start rows | Failure detail | Yes | Keep |
| `unsatisfied_condition_description` | Detail of the unmet precondition(s) for the 9 failed instances (NFC read mismatch, light-barrier state, HBW missing workpiece, resource not ready); null elsewhere | Failure detail | Yes | Keep |
| `complete_service_time` | Timedelta string spanning scheduled → complete (includes queueing); on 12 instances it is up to 30.8 s **shorter** than the actual scheduled→complete span (data-quality quirk) | Redundant/derived | No | Drop (recompute from timestamps) |
| `SubProcessID` | UUID, only on `start` rows (459/461), near-1:1 with instance | — | No | Drop |
| `current_task` | Free-text task description, only on `start` rows (446/461) | — | No | Drop |
| `requested_service_url` | REST URL of the service call (encodes resource, positions, business_key) | Redundant with `org:resource`/`parameters`/`case` | No | Drop |
| `human_workstation_green_button_pressed` | Sparse 0/1 flag (87 non-null), only on `hw_1` human-review instances; not needed per domain context | — | No | Drop |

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
| enabled_value (queue entry) | `scheduled` |
| start_value (service start) | `start` |
| complete_value (completion) | `complete` |
| state_col | `lifecycle:state` |
| success_values | `["success"]` |
| failure_values | `["failure"]` |

Verification (returned by `set_log_schema`): 461 instances, 38 cases, 20 activities, 15 resources, `enabled_observed_frac = 1.0` (waiting times fully observable), `end_missing = 0`, state counts 452 success / 9 failure, no warnings.

### Window

| Field | Value |
|---|---|
| t0 | 2021-06-30T15:24:34.013477+00:00 |
| T | 5943.712523 s (≈ 99.1 min) |
| t_end | 2021-06-30T17:03:37.726000+00:00 |

## 4. Excluded Columns

`event_id`, `case:concept:name`, `SubProcessID`, `current_task`, `requested_service_url`, `complete_service_time`, `human_workstation_green_button_pressed` (7 columns; see table above for rationale).

## 5. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 7 (listed above) |
| Rows dropped for missing key values | 0 (no missing values in `case`, `concept:name`, `org:resource`, `time:timestamp`, `operation_end_time`, `identifier:id`, `lifecycle:transition`) |
| Duplicate rows removed | 0 (none present) |
| Rows before → after | 1383 → 1383 |

## 6. Semantics & Assumptions (autonomous-mode decisions)

1. **Service time** = `operation_end_time` − `time:timestamp` of the `start` row (verified: non-negative for all 461 instances, 0–218.7 s). `complete_service_time` spans scheduled → complete and includes queueing delay; it was dropped because on 12 instances it is up to 30.8 s shorter than the actual span — the timestamps are authoritative.
2. **`planned_operation_time`** is the nominal planned duration, not observed; it does not match observed service time (max deviation 212.8 s on `start` rows).
3. **Failures**: 9 failed instances — 7 with `response_status_code` 418 (precondition not met) and 2 with 401 (not authorised). `unsatisfied_condition_description` carries the precondition detail. A retry of a failed operation appears as a **new activity instance** of the same case (40 case+activity pairs have >1 instance, e.g. `/vgr/pick_up_and_transport` up to 5 times per case).
4. **Resources**: 15 machines; the `_1`/`_2` suffix denotes the shop floor. `org:resource` is constant across the three rows of an instance.
5. **Variants**: `process_model_id` (9 workflow models) is the product variant; `case` identifies one workpiece/order (38 cases, named `<variant>_<n>`).
6. **Timestamps** are ISO8601 with mixed precision (some without microseconds); parse with `pd.to_datetime(..., format='ISO8601')`.
7. `human_workstation_green_button_pressed` is sparse (87 non-null, `hw_1` only) and not needed for the simulation, per domain context.
8. No rows were dropped: every row is part of a complete `scheduled`/`start`/`complete` triple required by the log schema.

## 7. Remaining Ambiguities

- None blocking. Minor: `SubProcessID` and `current_task` are missing on 2 and 15 `start` rows respectively (dropped columns, no impact). The 12 `complete_service_time` inconsistencies are a source-data quirk; timestamps were used as ground truth.
