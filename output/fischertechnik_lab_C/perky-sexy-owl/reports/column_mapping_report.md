# Column Mapping Report — Fischertechnik Lab Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows | 1,137 |
| Columns | 20 |
| Activity instances | 379 (each spans 3 lifecycle rows) |
| Cases (workpieces/orders) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants (process models) | 9 |
| Observation window | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 UTC (~91 min) |
| Successful completions | 374 (98.7 %) |
| Failed completions | 5 (1.3 %) |

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO-8601 timestamp of each lifecycle event | Event timestamp (scheduled / start / complete) | ✅ Yes | Keep — primary time column |
| `operation_end_time` | Planned/actual end time of the operation (pre-computed) | Derived end-time reference | ⚠️ Optional | Keep — useful for validation |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle transition column | ✅ Yes | Keep — defines log layout |
| `lifecycle:state` | Outcome state: `assigned`, `inProgress`, `success`, `failure` | Outcome/state column | ✅ Yes | Keep — success/failure indicator |
| `event_id` | Integer ID shared across the 3 lifecycle rows of one activity instance | Activity instance identifier (alternative) | ⚠️ Optional | Keep — redundant with `identifier:id` |
| `identifier:id` | String ID (e.g. `a_26595`) shared across 3 lifecycle rows | Activity instance identifier (primary) | ✅ Yes | Keep — links lifecycle rows |
| `process_model_id` | Product variant / workflow type (e.g. `WF_101`…`WF_1107`) | Variant / product type column | ✅ Yes | Keep — distinguishes product variants |
| `case` | Workpiece/order ID (e.g. `WF_101_25`) | Case / entity identifier | ✅ Yes | Keep — identifies workpiece |
| `concept:name` | Activity name with resource prefix (e.g. `/vgr/pick_up_and_transport`) | Activity type column | ✅ Yes | Keep — defines activity type |
| `requested_service_url` | Full HTTP URL of the service request with query params | Raw service request detail | ❌ No | Exclude — redundant detail |
| `org:resource` | Executing machine name (e.g. `vgr_1`, `hbw_2`, `mm_1`) | Resource / machine column | ✅ Yes | Keep — identifies resource |
| `planned_operation_time` | Nominal duration string (e.g. `0 days 00:00:46`) | Planned processing time | ✅ Yes | Keep — nominal duration reference |
| `parameters` | JSON-like string with start/end positions, slot info, NFC flags | Activity parameters | ⚠️ Optional | Keep — useful for routing logic |
| `case:concept:name` | Duplicate of `case` column | Case identifier (duplicate) | ❌ No | Exclude — exact duplicate |
| `SubProcessID` | UUID for sub-process grouping (67 % missing) | Sub-process grouping | ❌ No | Exclude — mostly empty, not needed |
| `current_task` | Human-readable task description (67 % missing) | Task description | ❌ No | Exclude — mostly empty, verbose |
| `response_status_code` | HTTP status: 200 (OK), 418 (precondition), 401 (unauthorized) | Failure detail code | ✅ Yes | Keep — explains failures |
| `complete_service_time` | Total time from scheduled to complete (67 % missing on non-complete rows) | Response time (queue + service) | ✅ Yes | Keep — on complete rows only |
| `human_workstation_green_button_pressed` | Binary flag for human workstation (95 % missing) | Human interaction flag | ⚠️ Optional | Keep — relevant for human review |
| `unsatisfied_condition_description` | Error description for failed activities (99 % missing) | Failure reason detail | ⚠️ Optional | Keep — explains precondition failures |

---

## 3. Log Schema

The event log uses a **lifecycle layout**: each activity instance is represented by up to three rows linked by `identifier:id` (and `event_id`).

| Schema Element | Column | Value |
|---|---|---|
| Case (workpiece) | `case` | — |
| Activity type | `concept:name` | — |
| Resource (machine) | `org:resource` | — |
| Variant (product) | `process_model_id` | — |
| Lifecycle transition | `lifecycle:transition` | `scheduled`, `start`, `complete` |
| Instance identifier | `identifier:id` | Links the 3 rows of one activity instance |
| Event timestamp | `time:timestamp` | ISO-8601 string |
| Outcome state | `lifecycle:state` | `success` / `failure` (on complete row) |
| Success values | — | `["success"]` |
| Failure values | — | `["failure"]` |

### Lifecycle Row Semantics

| Lifecycle Value | Meaning | Timestamp Meaning |
|---|---|---|
| `scheduled` | Activity request placed in queue | Queue entry time (enabled time) |
| `start` | Service execution begins | Service start time |
| `complete` | Service execution ends | Service end time (= `operation_end_time`) |

### Derived Times

- **Waiting time** = `time:timestamp` on `start` row − `time:timestamp` on `scheduled` row
- **Service time** = `time:timestamp` on `complete` row − `time:timestamp` on `start` row
- **Response time** = `complete_service_time` (also = `time:timestamp` on `complete` − `time:timestamp` on `scheduled`)
- **Planned duration** = `planned_operation_time` (nominal, per activity type)

### Failure Handling

- 5 out of 379 activity instances (1.3 %) ended with `lifecycle:state = "failure"`.
- Failure codes: `418` (precondition not met, 3 cases), `401` (not authorised, 2 cases).
- Failures are followed by a **retry** (a new activity instance with a new `identifier:id`).
- `unsatisfied_condition_description` provides the root cause (e.g., NFC tag mismatch, missing workpiece).

---

## 4. Excluded Columns

| Column | Reason |
|---|---|
| `case:concept:name` | Exact duplicate of `case` |
| `requested_service_url` | Redundant — all info available in `concept:name`, `org:resource`, `parameters` |
| `SubProcessID` | 67 % missing; not needed for simulation |
| `current_task` | 67 % missing; verbose human-readable description, not needed for simulation |

---

## 5. Cleaning Summary

No rows were dropped. The dataset is clean:
- No missing values in key columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`).
- No duplicate rows.
- Missing values in `complete_service_time`, `response_status_code`, `SubProcessID`, `current_task`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description` are structural (only populated on `complete` lifecycle rows or for specific activity types).

---

## 6. Remaining Ambiguities

1. **`operation_end_time` vs `time:timestamp` on complete row**: These appear to be identical for complete rows. `operation_end_time` is pre-computed and available on all rows; `time:timestamp` on the complete row is the actual observed end time. Both can be used interchangeably for service end time.
2. **`event_id` vs `identifier:id`**: Both uniquely identify activity instances and share the same 379 unique values. `identifier:id` is used as the primary instance key; `event_id` is kept as a secondary reference.
3. **Activity naming**: `concept:name` includes a resource prefix (e.g., `/vgr/pick_up_and_transport`). The prefix (`/vgr/`, `/hbw/`, etc.) may or may not be part of the logical activity type. For simulation purposes, the full string is treated as the activity type.
