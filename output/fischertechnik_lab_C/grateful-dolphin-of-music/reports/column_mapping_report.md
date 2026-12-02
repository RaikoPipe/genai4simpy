# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 1 137 |
| Rows (cleaned) | 1 137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 11 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 UTC (~91 min) |
| Success rate | 374 / 379 (98.7 %) |

The log uses a **lifecycle layout**: each activity instance produces exactly three rows with transitions `scheduled` → `start` → `complete`, linked by `event_id`.

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | ISO-8601 event timestamp | Lifecycle event time (enabled / start / complete) | Yes | **Keep** |
| `operation_end_time` | Predicted operation end (start + planned) | Derived end-of-service proxy | Yes | **Keep** |
| `lifecycle:transition` | `scheduled` / `start` / `complete` | Lifecycle column | Yes | **Keep** |
| `lifecycle:state` | `assigned` / `inProgress` / `success` / `failure` | Outcome column | Yes | **Keep** |
| `event_id` | Activity instance identifier (379 unique, 3 rows each) | Instance column linking lifecycle rows | Yes | **Keep** |
| `case` | Workpiece ID (e.g. `WF_103_24`) | Case column | Yes | **Keep** |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | **Keep** |
| `org:resource` | Resource name (e.g. `vgr_1`, `hbw_2`) | Resource column | Yes | **Keep** |
| `process_model_id` | Product variant / workflow (e.g. `WF_103`) | Variant column | Yes | **Keep** |
| `planned_operation_time` | Target processing duration (timedelta string) | Target duration reference | Yes | **Keep** |
| `complete_service_time` | Full response time: scheduled → complete (timedelta) | Actual response-time reference | Yes | **Keep** |
| `requested_service_url` | HTTP service request URL with query params | Implementation detail | No | **Drop** |
| `parameters` | JSON-like routing params (start/end positions) | Context only, not for routing | No | **Drop** |
| `case:concept:name` | Duplicate of `case` | Redundant | No | **Drop** |
| `SubProcessID` | UUID sub-process identifier (missing on 2 start rows) | Internal tracking | No | **Drop** |
| `current_task` | Human-readable task description (missing on 7 start rows) | Descriptive only | No | **Drop** |
| `response_status_code` | HTTP status (200 / 401 / 418; missing on scheduled+start) | Redundant with lifecycle:state | No | **Drop** |
| `human_workstation_green_button_pressed` | Binary flag for HW green button (51 non-null) | Edge-case detail | No | **Drop** |
| `unsatisfied_condition_description` | Error description for 5 failures | Diagnostic only | No | **Drop** |
| `identifier:id` | Internal activity ID (1:1 with event_id) | Redundant | No | **Drop** |

---

## Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: event_id
  enabled_value: "scheduled"
  start_value: "start"
  complete_value: "complete"
  start_col: time:timestamp        # timestamp of the lifecycle event
  end_col: null                    # end derived from complete row's time:timestamp
  state_col: lifecycle:state
  success_values: ["success"]
  failure_values: ["failure"]
```

**Interpretation notes:**
- **Service start** = `time:timestamp` on the `start` row.
- **Service end** = `time:timestamp` on the `complete` row (because `end_col` is null, the schema reads the complete row's `time:timestamp`).
- **Waiting time** = `time:timestamp(start)` − `time:timestamp(scheduled)`.
- **Actual processing duration** = `operation_end_time` − `time:timestamp(start)` (computed from the start row only, per context instructions).
- **Complete service time** = `complete_service_time` on the complete row (full response time including queueing).
- **Target duration** = `planned_operation_time` (timedelta string, e.g. `0 days 00:00:46`).

---

## Observation Window

```yaml
window:
  start: "2021-07-01T18:48:23.227456+00:00"
  end: "2021-07-01T20:19:24.734000+00:00"
  duration_seconds: 5461.51
```

---

## Cleaning Summary

- **Rows removed:** 0 (no missing values in key columns; no duplicates).
- **Columns dropped (9):** `requested_service_url`, `parameters`, `SubProcessID`, `current_task`, `response_status_code`, `human_workstation_green_button_pressed`, `unsatisfied_condition_description`, `case:concept:name`, `identifier:id`.
- **Rationale:** Dropped columns are either redundant (`case:concept:name`, `identifier:id`), implementation details (`requested_service_url`, `parameters`), or diagnostic-only (`unsatisfied_condition_description`, `response_status_code`, `human_workstation_green_button_pressed`, `SubProcessID`, `current_task`).

---

## Remaining Ambiguities

1. **`operation_end_time`** varies across the three lifecycle rows for the same `event_id` in ~377 of 379 instances. Per context instructions, actual duration is computed from the **start row only** (`operation_end_time` − `time:timestamp` where lifecycle is `start`). The values on scheduled/complete rows are ignored for duration computation.
2. **5 failures** (1.3 %) have `lifecycle:state = failure` on the complete row. These are retained in the cleaned log; downstream simulation may choose to handle or exclude them.
3. **`complete_service_time`** is only populated on complete rows (missing on scheduled/start). It represents the full response time from scheduled to complete, including queueing delay.
