# Column Mapping Report — Fischertechnik Manufacturing Event Log

## 1. Dataset Summary

| Attribute | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows (raw) | 1,137 |
| Columns (raw) | 20 |
| Rows (cleaned) | 1,137 |
| Columns (cleaned) | 11 |
| Activity instances | 379 |
| Unique cases | 37 |
| Unique activities | 21 |
| Unique resources | 15 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:25 (~5,462 s ≈ 91 min) |
| Layout | Lifecycle (3 transitions per instance: scheduled → start → complete) |

## 2. Column Mapping Table

| Column | Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time | Yes | **Keep** (start_col) |
| `operation_end_time` | Planned operation end time | Service end timestamp | Yes | **Keep** (end_col) |
| `lifecycle:transition` | Transition type: scheduled/start/complete | Lifecycle state | Yes | **Keep** (lifecycle_col) |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome | Yes | **Keep** (state_col) |
| `identifier:id` | Activity instance ID (e.g., a_26595) | Instance link | Yes | **Keep** (instance_col) |
| `case` | Case ID (e.g., WF_104_18) | Case/workpiece ID | Yes | **Keep** (case_col) |
| `concept:name` | Activity name (e.g., /hbw/unload) | Activity type | Yes | **Keep** (activity_col) |
| `org:resource` | Resource name (e.g., hbw_2, vgr_1) | Resource executor | Yes | **Keep** (resource_col) |
| `process_model_id` | Product variant (e.g., WF_101) | Variant/routing | Yes | **Keep** (variant_col) |
| `planned_operation_time` | Target duration (timedelta string) | Planned processing time | Yes | **Keep** |
| `complete_service_time` | Actual response time (scheduled→complete) | Observed throughput time | Yes | **Keep** |
| `requested_service_url` | HTTP service endpoint | Implementation detail | No | **Drop** |
| `parameters` | Activity parameters (JSON-like) | Context only | No | **Drop** |
| `case:concept:name` | Duplicate of `case` | Redundant | No | **Drop** |
| `SubProcessID` | UUID sub-process identifier | Implementation detail | No | **Drop** |
| `current_task` | Human-readable task description | Redundant with concept:name | No | **Drop** |
| `response_status_code` | HTTP status (200/401/418) | Implementation detail | No | **Drop** |
| `human_workstation_green_button_pressed` | Binary button state | Implementation detail | No | **Drop** |
| `unsatisfied_condition_description` | Error descriptions | Diagnostics only | No | **Drop** |
| `event_id` | Numeric event identifier | Redundant with identifier:id | No | **Drop** |

## 3. Log Schema

```yaml
log_schema:
  layout: lifecycle
  case_col: case
  activity_col: concept:name
  resource_col: org:resource
  start_col: time:timestamp
  end_col: operation_end_time
  variant_col: process_model_id
  lifecycle_col: lifecycle:transition
  instance_col: identifier:id
  enabled_value: scheduled
  start_value: start
  complete_value: complete
  state_col: lifecycle:state
  success_values:
    - success
  failure_values:
    - failure
```

### Schema Interpretation
- **Lifecycle layout**: Each activity instance spans 3 rows (scheduled → start → complete).
- **Instance linking**: `identifier:id` groups the 3 lifecycle rows per activity instance.
- **Waiting time**: Observable as `time:timestamp(start) − time:timestamp(scheduled)`.
- **Processing time**: Computed from `operation_end_time − time:timestamp` on the **start** transition row only.
- **Throughput time**: `complete_service_time` records the full scheduled→complete duration (includes queueing).
- **Outcome**: `lifecycle:state` on the complete row indicates success (374) or failure (5).

## 4. Excluded Columns (9 dropped)

| Column | Reason |
|---|---|
| `requested_service_url` | HTTP endpoint; not needed for simulation |
| `parameters` | Context-only; routing derived from variant + activity |
| `case:concept:name` | Exact duplicate of `case` |
| `SubProcessID` | UUID; no simulation relevance |
| `current_task` | Natural language description; redundant with `concept:name` |
| `response_status_code` | HTTP status codes; implementation artifact |
| `human_workstation_green_button_pressed` | Binary sensor; implementation detail |
| `unsatisfied_condition_description` | Error messages; diagnostics only |
| `event_id` | Numeric ID; redundant with `identifier:id` |

## 5. Cleaning Summary

- **Rows removed**: 0 (no missing values in key columns)
- **Columns removed**: 9 (non-simulation-relevant)
- **Duplicates**: 0 detected
- **Output**: `eventlog_cleaned.parquet` (1,137 rows × 11 columns)

## 6. Data Quality Notes

- **Missing values**: `complete_service_time` (66.7%), `SubProcessID` (66.8%), `current_task` (67.3%), `response_status_code` (66.7%), `human_workstation_green_button_pressed` (95.5%), `unsatisfied_condition_description` (98.9%) — all in dropped columns except `complete_service_time`, which is only populated on complete transitions.
- **Failures**: 5 out of 379 activity instances ended in failure (1.3%).
- **Time consistency**: All timestamps are ISO 8601 with UTC timezone; no parsing issues detected.
- **Lifecycle completeness**: Every activity instance has exactly 3 transitions (scheduled, start, complete).

## 7. Remaining Ambiguities

- **`operation_end_time`**: This column contains timestamps that appear to be *planned* end times (start + planned_operation_time), not actual completion times. For actual processing duration, use `time:timestamp` from the **start** transition row and compute `operation_end_time − time:timestamp(start)`. The `complete_service_time` column provides the full response time (scheduled → complete) on the complete transition row.
- **`planned_operation_time`**: Stored as timedelta strings (e.g., "0 days 00:00:46"); requires parsing to seconds for simulation use.
- **`complete_service_time`**: Stored as mixed-format durations (e.g., "0:00:41.531244" and "0 days 00:00:46.762146"); requires normalization.
