# Column Mapping Report — Fischertechnik Lab C

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1 137 |
| Columns (raw) | 20 |
| Rows (cleaned) | 1 137 |
| Columns (cleaned) | 11 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:39:24 (~92 min) |
| Success rate | 374 / 379 (98.7 %) |
| Failures | 5 |

The log follows a **lifecycle layout**: each activity instance produces three rows
(`scheduled` → `start` → `complete`), linked by `event_id`.

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | ✅ Yes | Keep — maps to `start_col` |
| `operation_end_time` | Planned end of service (start + planned duration) | End-of-service timestamp | ✅ Yes | Keep — maps to `end_col` |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Lifecycle column | ✅ Yes | Keep — maps to `lifecycle_col` |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | State column | ✅ Yes | Keep — maps to `state_col` |
| `event_id` | Unique activity instance identifier (int, 3 per instance) | Instance column | ✅ Yes | Keep — maps to `instance_col` |
| `case` | Workpiece ID (e.g. `WF_104_18`) | Case column | ✅ Yes | Keep — maps to `case_col` |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | ✅ Yes | Keep — maps to `activity_col` |
| `org:resource` | Resource executing the activity (e.g. `vgr_1`, `hbw_2`) | Resource column | ✅ Yes | Keep — maps to `resource_col` |
| `process_model_id` | Product variant / workflow type (e.g. `WF_103`) | Variant column | ✅ Yes | Keep — maps to `variant_col` |
| `planned_operation_time` | Target processing duration (timedelta string) | Reference duration | ✅ Yes | Keep — for analysis only |
| `complete_service_time` | Full response time: scheduled → complete (queue + service) | Response time metric | ✅ Yes | Keep — for analysis only |
| `identifier:id` | Internal activity identifier (e.g. `a_26595`) | — | ❌ No | **Dropped** |
| `requested_service_url` | HTTP URL of the service request | — | ❌ No | **Dropped** |
| `parameters` | JSON-like string of activity parameters (positions, slots) | — | ❌ No | **Dropped** (context only, not for routing) |
| `case:concept:name` | Duplicate of `case` column | — | ❌ No | **Dropped** |
| `SubProcessID` | UUID sub-process identifier (760 missing) | — | ❌ No | **Dropped** |
| `current_task` | Human-readable task description (765 missing) | — | ❌ No | **Dropped** |
| `response_status_code` | HTTP status code: 200, 401, 418 (758 missing) | — | ❌ No | **Dropped** |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (1086 missing) | — | ❌ No | **Dropped** |
| `unsatisfied_condition_description` | Error descriptions for failed conditions (1122 missing) | — | ❌ No | **Dropped** |

---

## 3. Log Schema

The log uses a **lifecycle layout** with three transitions per activity instance.

| Schema Parameter | Value |
|---|---|
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` |
| `end_col` | `operation_end_time` |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Lifecycle Row Semantics

| Transition | State | `time:timestamp` meaning | `operation_end_time` meaning |
|---|---|---|---|
| `scheduled` | `assigned` | Queue entry / request time | Planned start time (estimated) |
| `start` | `inProgress` | Actual service start | Planned service end (= start + planned duration) |
| `complete` | `success` / `failure` | Actual completion time | Same as `time:timestamp` (or near) |

### Duration Computation

- **Actual service duration**: `operation_end_time − time:timestamp` on **`start` rows only**.
  This gives the real processing time (service time excluding queueing).
- **Planned duration**: `planned_operation_time` column (target/reference).
- **Complete service time** (response time): `complete_service_time` column on `complete` rows.
  This records the full elapsed time from `scheduled` to `complete` (queue + service).

---

## 4. Excluded Columns

9 columns were dropped as non-simulation-relevant:

1. `identifier:id` — redundant internal ID
2. `requested_service_url` — raw HTTP URL, not needed for simulation
3. `parameters` — activity parameters (positions, slots); used for context only, not routing
4. `case:concept:name` — exact duplicate of `case`
5. `SubProcessID` — UUID with 760 missing values, no simulation role
6. `current_task` — human-readable description with 765 missing values
7. `response_status_code` — HTTP status codes with 758 missing values
8. `human_workstation_green_button_pressed` — binary flag with 1086 missing values
9. `unsatisfied_condition_description` — error descriptions with 1122 missing values

---

## 5. Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 9 (see §4) |
| Rows dropped | 0 |
| Duplicates removed | 0 (none found) |
| Missing values in key columns | 0 |
| Output | `eventlog_cleaned.parquet` (1 137 rows × 11 columns) |

No rows were dropped. All 379 activity instances have complete lifecycle triples
(scheduled → start → complete) with no missing values in schema-critical columns.

---

## 6. Data Quality Notes

- **5 failures** (1.3 %) out of 379 activity instances. All failures occur on `complete`
  transitions with `lifecycle:state = "failure"`.
- **`complete_service_time`** is only populated on `complete` rows (758 NaN on
  `scheduled` and `start` rows). This is expected.
- **`planned_operation_time`** is present on all rows and consistent within each
  activity instance (same value across all 3 lifecycle transitions).
- **`operation_end_time`** on `start` rows represents the planned end time
  (start timestamp + planned duration). On `complete` rows it typically equals
  `time:timestamp`. On `scheduled` rows it represents the estimated start time.
- **Timestamps** are ISO 8601 with timezone offset (`+00:00`). Some entries lack
  microsecond precision (e.g., `2021-07-01 19:54:46+00:00` vs
  `2021-07-01 19:54:46.000000+00:00`), requiring `format='mixed'` for parsing.

---

## 7. Remaining Ambiguities

- **`operation_end_time` on `scheduled` rows**: This appears to be an estimated
  start time (when the activity is expected to begin), not the end of the operation.
  The actual planned end of service is best derived from `start` rows as
  `time:timestamp + planned_operation_time`.
- **Failure handling**: 5 failed instances still have `complete` transitions.
  Their `operation_end_time` may not reflect actual service completion.
  Downstream analysis should filter or handle these separately.
