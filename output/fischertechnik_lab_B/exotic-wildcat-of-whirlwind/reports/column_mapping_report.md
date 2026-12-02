# Column Mapping Report — Fischertechnik Lab B (Exotic Wildcat of Whirlwind)

## 1. Dataset Summary

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,383 |
| Rows (cleaned) | 1,383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 12 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time window | 2021-06-30 15:24:34 → 2021-06-30 17:03:18 (≈ 98 min) |
| Success rate | 452 / 461 = 98.05 % |
| Failures | 9 (response_status_code 418: 7, 401: 2) |

The log uses a **lifecycle layout**: each activity instance produces up to 3 rows
(`scheduled` → `start` → `complete`), linked by `identifier:id`.

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Workpiece / order identifier (e.g. `WF_101_13`) | Case ID | ✅ | Keep |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | ✅ | Keep |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | ✅ | Keep |
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Lifecycle timestamp | ✅ | Keep |
| `operation_end_time` | Timestamp when service operation ended | Service end time | ✅ | Keep |
| `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` | Lifecycle column | ✅ | Keep |
| `lifecycle:state` | State: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome column | ✅ | Keep |
| `identifier:id` | Unique activity instance ID (e.g. `a_13068`) | Instance link | ✅ | Keep |
| `process_model_id` | Product variant / workflow model (e.g. `WF_101`) | Variant | ✅ | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:47`) | Reference duration | ✅ | Keep |
| `complete_service_time` | Wall-clock time from scheduled → complete (includes queueing) | Derived metric | ✅ | Keep |
| `response_status_code` | HTTP status on complete row: 200=OK, 418=precondition, 401=unauthorized | Failure code | ✅ | Keep |
| `human_workstation_green_button_pressed` | Sparse binary flag for manual button press | — | ❌ | Dropped |
| `SubProcessID` | UUID sub-process identifier | — | ❌ | Dropped |
| `current_task` | Human-readable task description | — | ❌ | Dropped |
| `parameters` | JSON-like operation parameters (positions, quantities) | — | ❌ | Dropped |
| `requested_service_url` | REST API URL for the service request | — | ❌ | Dropped |
| `case:concept:name` | Duplicate of `case` column | — | ❌ | Dropped |
| `event_id` | Duplicate of `identifier:id` (integer form) | — | ❌ | Dropped |
| `unsatisfied_condition_description` | Error details for failed preconditions | — | ❌ | Dropped |

---

## 3. Log Schema

| Parameter | Value |
|---|---|
| Layout | Lifecycle |
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` (on `start` row) |
| `end_col` | `operation_end_time` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `identifier:id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

**Service time** = `operation_end_time` − `time:timestamp` (on the `start` row).
**Waiting time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row).
**Complete service time** = `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row); includes queueing delay.

---

## 4. Excluded Columns

8 columns were removed as non-simulation-relevant:

1. `human_workstation_green_button_pressed` — sparse binary, not needed for simulation
2. `SubProcessID` — internal UUID, no simulation role
3. `current_task` — verbose description, redundant with `concept:name`
4. `parameters` — operation-level JSON params, not needed for discrete-event simulation
5. `requested_service_url` — REST endpoint URL, not needed
6. `case:concept:name` — exact duplicate of `case`
7. `event_id` — integer duplicate of `identifier:id`
8. `unsatisfied_condition_description` — error details, not needed for simulation

---

## 5. Cleaning Summary

- **Rows removed**: 0 (no duplicates, no missing key values)
- **Columns dropped**: 8 (see above)
- **Columns retained**: 12
- **No rows dropped** — all 1,383 rows contain valid lifecycle data

---

## 6. Remaining Ambiguities

- **`planned_operation_time`** is stored as a string (e.g. `"0 days 00:00:47"`). It must be parsed to a timedelta for simulation use.
- **`complete_service_time`** has mixed formats (`"0:00:38.937423"` vs `"0 days 00:00:21.375683"`). Parsing requires handling both.
- **`response_status_code`** is only populated on `complete` rows (missing on `scheduled`/`start`). This is expected.
- **Retries**: Failed operations may be retried as new activity instances of the same case. The log does not explicitly link retries; they appear as separate `identifier:id` entries.
