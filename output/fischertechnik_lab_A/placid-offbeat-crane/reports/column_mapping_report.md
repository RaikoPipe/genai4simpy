# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 9 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (4.2%) |
| Time span | 2021-07-06 15:08:27 → 15:61:51 (~53 min) |

The log uses a **lifecycle layout**: each activity instance produces up to 3 rows
(`scheduled`, `start`, `complete`) linked by `identifier:id`.

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Workpiece / order ID (e.g. `WF_103_29`) | Case identifier | Yes | **Retained** |
| `concept:name` | Activity name (e.g. `/mm/mill`, `/vgr/pick_up_and_transport`) | Activity identifier | Yes | **Retained** |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource identifier | Yes | **Retained** |
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | **Retained** (start_col) |
| `operation_end_time` | Service completion timestamp | End of service time | Yes | **Retained** (end_col) |
| `lifecycle:transition` | Transition: `scheduled` / `start` / `complete` | Lifecycle column | Yes | **Retained** |
| `lifecycle:state` | State: `assigned` / `inProgress` / `success` / `failure` | Outcome column | Yes | **Retained** |
| `identifier:id` | Activity instance ID (e.g. `a_31551`) | Instance link column | Yes | **Retained** |
| `process_model_id` | Product variant / workflow model (e.g. `WF_103`) | Variant column | Yes | **Retained** |
| `event_id` | Event-level integer ID (3 per instance) | — | No | Dropped |
| `SubProcessID` | UUID sub-process identifier (sparse) | — | No | Dropped |
| `current_task` | Human-readable task description (sparse) | — | No | Dropped |
| `parameters` | JSON-like activity parameters | — | No | Dropped |
| `requested_service_url` | Full HTTP service URL with query params | — | No | Dropped |
| `human_workstation_green_button_pressed` | Binary button press indicator (very sparse) | — | No | Dropped |
| `unsatisfied_condition_description` | Failure precondition details (sparse) | — | No | Dropped |
| `response_status_code` | HTTP status: 200, 418, 401 (sparse) | — | No | Dropped |
| `complete_service_time` | Scheduled→complete duration string (sparse) | Derived metric | No | Dropped |
| `planned_operation_time` | Nominal planned duration string | Reference only | No | Dropped |
| `case:concept:name` | Duplicate of `case` column | — | No | Dropped |

---

## Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: "concept:name"
  resource_col: "org:resource"
  variant_col: process_model_id
  lifecycle_col: "lifecycle:transition"
  instance_col: "identifier:id"
  start_col: "time:timestamp"
  end_col: operation_end_time
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: "lifecycle:state"
  success_values:
    - success
  failure_values:
    - failure
```

### Schema Interpretation

- **Lifecycle transitions**: Each activity instance has three rows:
  - `scheduled` → request queued at resource (enables waiting-time observation)
  - `start` → service begins (`time:timestamp` on this row is service start)
  - `complete` → service ends (`operation_end_time` is service end)
- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row)
- **Waiting time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)
- **Outcome**: `lifecycle:state` on the `complete` row is `success` (184) or `failure` (8)
- **Failures**: 8 failures observed; retries appear as new activity instances of the same case

---

## Cleaning Summary

| Operation | Detail |
|---|---|
| Columns dropped | 11 (non-simulation-relevant) |
| Rows dropped | 0 |
| Duplicates removed | 0 (none present) |
| Cleaned file | `eventlog_cleaned.parquet` (576 rows × 9 columns) |

---

## Remaining Ambiguities

- **`planned_operation_time`** was dropped as a column but may be useful for comparing
  planned vs actual service times in downstream analysis. It is preserved in the raw file.
- **`response_status_code`** (418 = precondition not met, 401 = not authorised) provides
  failure classification. It is available in the raw file if failure-mode analysis is needed.
- **`parameters`** contains position and configuration details that could inform resource
  routing logic but are not needed for the core event log schema.
