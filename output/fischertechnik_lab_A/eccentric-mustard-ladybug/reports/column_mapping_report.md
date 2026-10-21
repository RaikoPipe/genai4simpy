# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 13 |
| Activity instances | 192 |
| Unique cases (workpieces) | 18 |
| Unique activities | 20 |
| Unique resources | 15 |
| Unique product variants | 9 |
| Success outcomes | 184 |
| Failure outcomes | 8 |
| Observation window | 2021-07-06 15:08:27.914 UTC → 2021-07-06 16:01:51.117 UTC (~53.4 min) |

The log uses a **lifecycle layout**: each activity instance produces up to 3 rows
(`scheduled`, `start`, `complete`) linked by `identifier:id`.

---

## Column Mapping Table

| Column | Semantic Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO-8601 timestamp of each lifecycle event | Event timestamp (start_col) | Yes | Keep |
| `operation_end_time` | ISO-8601 timestamp when service ends (on `complete` row) | Service end timestamp (end_col) | Yes | Keep |
| `lifecycle:transition` | Lifecycle phase: `scheduled`, `start`, `complete` | Lifecycle transition column | Yes | Keep |
| `lifecycle:state` | State on each row: `assigned` (scheduled), `inProgress` (start), `success`/`failure` (complete) | Outcome/state column | Yes | Keep |
| `event_id` | Numeric event identifier (1 per activity instance, shared across 3 rows) | Event-level ID | No | Retained (not dropped) |
| `identifier:id` | Unique activity instance ID (e.g. `a_31909`), links the 3 lifecycle rows | Instance column | Yes | Keep |
| `process_model_id` | Product variant / workflow model (e.g. `WF_101`, `WF_103`) | Variant column | Yes | Keep |
| `case` | Workpiece/order identifier (e.g. `WF_101_30`) | Case column | Yes | Keep |
| `concept:name` | Activity name with resource prefix (e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `org:resource` | Executing machine/resource (e.g. `vgr_1`, `hbw_2`) | Resource column | Yes | Keep |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:46`) | Reference duration | Yes | Keep |
| `response_status_code` | HTTP status on `complete` rows: 200 (OK), 418 (precondition), 401 (unauthorized) | Failure detail | Yes | Keep |
| `complete_service_time` | Wall-clock time from `scheduled` to `complete` (includes queueing) | Derived metric | No | Retained (not dropped) |
| `requested_service_url` | Full HTTP request URL with query params | Raw API detail | No | **Dropped** |
| `parameters` | JSON-like string of activity parameters | Raw API detail | No | **Dropped** |
| `case:concept:name` | Duplicate of `case` column | Redundant | No | **Dropped** |
| `SubProcessID` | UUID subprocess identifier (mostly missing) | Internal tracking | No | **Dropped** |
| `current_task` | Human-readable task description (mostly missing) | Descriptive text | No | **Dropped** |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (98.6% missing) | Sparse sensor data | No | **Dropped** |
| `unsatisfied_condition_description` | Error details on failed operations (97.6% missing) | Failure diagnostics | No | **Dropped** |

---

## Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: "time:timestamp"        # timestamp on the 'start' row → service start
  end_col: operation_end_time        # explicit service-end timestamp
  variant_col: process_model_id
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  enabled_value: "scheduled"         # queue-entry / request time
  start_value: "start"               # service begins
  complete_value: "complete"         # service ends
  state_col: "lifecycle:state"
  success_values: ["success"]
  failure_values: ["failure"]
```

**Interpretation notes:**
- **Waiting time** = `time:timestamp` on `scheduled` row → `time:timestamp` on `start` row.
- **Service time** = `operation_end_time` − `time:timestamp` on `start` row.
- **Complete service time** = `time:timestamp` on `complete` row − `time:timestamp` on `scheduled` row (includes queueing).
- **Planned operation time** is the nominal target duration, not the observed service time.
- Failed operations (`lifecycle:state` = `failure`) may be retried as a new activity instance of the same case.
- `response_status_code` on failures: 418 = precondition not met, 401 = not authorised.

---

## Excluded Columns

| Column | Reason |
|---|---|
| `requested_service_url` | Raw HTTP URL; all info already in structured columns |
| `parameters` | JSON-like parameter string; not needed for simulation |
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | Internal UUID; 67% missing; no simulation role |
| `current_task` | Human-readable description; 68% missing |
| `human_workstation_green_button_pressed` | Sparse sensor data (98.6% missing); not simulation-relevant |
| `unsatisfied_condition_description` | Failure diagnostics; 97.6% missing; not needed for simulation |

---

## Cleaning Summary

- **Columns dropped:** 7 (see Excluded Columns above)
- **Rows removed:** 0 (no missing values in key columns, no duplicates)
- **Cleaned dataset:** 576 rows × 13 columns saved to `eventlog_cleaned.parquet`

---

## Remaining Ambiguities

1. **Activity naming:** `concept:name` includes a resource prefix (e.g., `/vgr/pick_up_and_transport`). The activity type could be normalised by stripping the prefix (e.g., `pick_up_and_transport`), but the current naming is retained as-is since different resource types may perform semantically distinct operations.
2. **Resource suffixes:** Resources like `vgr_1` vs `vgr_2` denote different shop-floor instances. These are treated as distinct resources in the simulation.
3. **`complete_service_time`** is retained but not used as a primary metric; it can be recomputed from timestamps.
