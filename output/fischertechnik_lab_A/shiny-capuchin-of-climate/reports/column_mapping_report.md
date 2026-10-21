# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows | 576 |
| Columns | 20 |
| Activity Instances | 192 (3 lifecycle rows each) |
| Cases (workpieces/orders) | 18 |
| Activities | 20 |
| Resources | 15 |
| Product Variants | 9 |
| Time Span | 2021-07-06 15:08:27 → 16:01:31 UTC (~53 min) |
| Success Rate | 184/192 (95.8%) |
| Failures | 8 (7× HTTP 418, 1× HTTP 401) |

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `case` | Workpiece / order identifier (e.g. `WF_103_29`) | Case ID | ✅ | **Keep** – primary case identifier |
| `case:concept:name` | Duplicate of `case` | — | ❌ | **Drop** – redundant |
| `concept:name` | Activity / operation name (e.g. `/vgr/pick_up_and_transport`) | Activity | ✅ | **Keep** – activity identifier |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | ✅ | **Keep** – resource identifier |
| `process_model_id` | Product variant / process model (e.g. `WF_103`) | Variant | ✅ | **Keep** – variant identifier |
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp | ✅ | **Keep** – primary time column |
| `operation_end_time` | Operation completion timestamp | End time | ✅ | **Keep** – service end on 'start' row |
| `lifecycle:transition` | Lifecycle state: `scheduled`, `start`, `complete` | Lifecycle | ✅ | **Keep** – lifecycle column |
| `lifecycle:state` | Outcome: `assigned`, `inProgress`, `success`, `failure` | State | ✅ | **Keep** – outcome column |
| `identifier:id` | Activity instance ID (e.g. `a_31551`) | Instance ID | ✅ | **Keep** – links lifecycle rows |
| `event_id` | Event-level ID (3 per instance) | — | ❌ | **Drop** – not needed for simulation |
| `planned_operation_time` | Nominal duration (e.g. `0 days 00:00:46`) | Reference | ⚠️ | **Keep** – for comparison only |
| `complete_service_time` | Wall-clock time scheduled→complete | Derived metric | ⚠️ | **Keep** – diagnostic only |
| `response_status_code` | HTTP status: 200 (OK), 418 (precondition), 401 (unauth) | Failure indicator | ✅ | **Keep** – failure diagnosis |
| `requested_service_url` | REST API URL with resource & params | — | ❌ | **Drop** – not needed |
| `parameters` | JSON-like activity parameters | — | ❌ | **Drop** – not needed |
| `SubProcessID` | UUID sub-process identifier | — | ❌ | **Drop** – not needed |
| `current_task` | Human-readable task description | — | ❌ | **Drop** – not needed |
| `human_workstation_green_button_pressed` | Sparse binary flag (42 non-null) | — | ❌ | **Drop** – sparse, not needed |
| `unsatisfied_condition_description` | Precondition failure details | — | ❌ | **Drop** – diagnostic only |

---

## Log Schema

**Layout:** Lifecycle (one activity instance = up to 3 rows)

| Schema Field | Column | Value |
|---|---|---|
| Case ID | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant | `process_model_id` | — |
| Lifecycle column | `lifecycle:transition` | — |
| Instance column | `identifier:id` | — |
| Enabled (queue entry) | — | `scheduled` |
| Service start | — | `start` |
| Service complete | — | `complete` |
| Start timestamp | `time:timestamp` | on `start` row |
| End timestamp | `operation_end_time` | on `start` row |
| State column | `lifecycle:state` | — |
| Success values | — | `success` |
| Failure values | — | `failure` |

### Time Calculations

- **Service time** = `operation_end_time` − `time:timestamp` (on the `start` row)
- **Queue time** = `time:timestamp` (on `start` row) − `time:timestamp` (on `scheduled` row)
- **Complete service time** = `time:timestamp` (on `complete` row) − `time:timestamp` (on `scheduled` row) — includes queueing delay

### Failure Semantics

- `lifecycle:state` = `failure` on the `complete` row indicates a failed activity instance
- `response_status_code` = 418 → precondition not met (7 occurrences)
- `response_status_code` = 401 → not authorised (1 occurrence)
- Retries appear as new activity instances (new `identifier:id`) for the same `case` + `concept:name`

---

## Cleaning Summary

### Columns to Drop (non-simulation-relevant)
- `case:concept:name` (duplicate of `case`)
- `event_id` (event-level, not instance-level)
- `requested_service_url` (API URL, not needed)
- `parameters` (activity parameters, not needed)
- `SubProcessID` (UUID, not needed)
- `current_task` (human-readable description, not needed)
- `human_workstation_green_button_pressed` (sparse, not needed)
- `unsatisfied_condition_description` (diagnostic, not needed)

### Duplicates
- No duplicate rows detected.

### Missing Values
- No missing values in key columns (`case`, `concept:name`, `org:resource`, `time:timestamp`, `identifier:id`, `lifecycle:transition`).
- Missing values in `complete_service_time`, `response_status_code`, `SubProcessID`, `current_task`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description` are expected (only populated on `complete` rows or sparse).

---

## Remaining Ambiguities

1. **`operation_end_time` on `scheduled` rows**: Contains a timestamp distinct from `time:timestamp`. Its semantic meaning on `scheduled` rows is unclear; it may represent a planned end time. Only the `start` row value is used for service time calculation.
2. **`operation_end_time` on `complete` rows**: Not identical to `time:timestamp` on all rows; may represent a slightly different clock source. The `start` row value is authoritative for service time.
3. **Resource suffixes**: `_1` and `_2` suffixes (e.g., `vgr_1`, `vgr_2`) denote shop floor instances. Activities may be resource-specific (e.g., `vgr_1` handles more transport than `vgr_2`).
