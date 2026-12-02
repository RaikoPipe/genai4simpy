# Column Mapping Report — Fischertechnik Lab A

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows | 576 (192 activity instances × 3 lifecycle transitions) |
| Columns (raw) | 20 |
| Columns (cleaned) | 20 (9 dropped, 9 parsed from `parameters`) |
| Time window | 2021-07-06 15:08:27.915 UTC → 2021-07-06 16:01:31.117 UTC (~53 min) |
| Cases | 18 |
| Activity instances | 192 |
| Activities | 20 distinct |
| Resources | 15 distinct |
| Product variants | 9 (`process_model_id`) |
| Outcomes | 184 success, 8 failure |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | **Keep** — primary time column |
| `operation_end_time` | Predicted/actual operation completion time | End-of-service timestamp (on start rows: service end) | Yes | **Keep** — used to compute actual_duration = operation_end_time − time:timestamp (on start rows) |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition indicator | Yes | **Keep** — defines log schema transitions |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome state | Yes | **Keep** — success/failure mapping |
| `event_id` | Activity instance ID (192 unique, 3 rows each) | Instance key linking lifecycle rows | Yes | **Keep** — instance_col in log schema |
| `process_model_id` | Product/workflow type (WF_101…WF_1107) | Variant / product type | Yes | **Keep** — variant_col |
| `case` | Case ID (process_model + batch, e.g. WF_101_30) | Case / work-piece identifier | Yes | **Keep** — case_col |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity type | Yes | **Keep** — activity_col |
| `org:resource` | Resource executing the activity (e.g. vgr_1, hbw_2) | Resource | Yes | **Keep** — resource_col |
| `planned_operation_time` | Planned duration string (e.g. "0 days 00:00:46") | Reference planned duration | Low | **Keep** — reference only |
| `response_status_code` | HTTP status: 200 (OK), 401 (auth), 418 (precondition) | Failure-type detail | Yes | **Keep** — complements lifecycle:state |
| `start_position` | Parsed from parameters: start position for transport | Activity parameter | Yes | **Keep** — parsed from parameters |
| `end_position` | Parsed from parameters: end position for transport | Activity parameter | Yes | **Keep** — parsed from parameters |
| `quantity` | Parsed from parameters: quantity of items | Activity parameter | Yes | **Keep** — parsed from parameters |
| `workpiece_size` | Parsed from parameters: burn workpiece size | Activity parameter | Yes | **Keep** — parsed from parameters |
| `hbw_slot` | Parsed from parameters: high-bay warehouse slot | Activity parameter | Yes | **Keep** — parsed from parameters |
| `use_nfc` | Parsed from parameters: NFC usage flag | Activity parameter | Yes | **Keep** — parsed from parameters |
| `burn_workpiece_thickness` | Parsed from parameters: burn thickness (thin/thick) | Activity parameter | Yes | **Keep** — parsed from parameters |
| `temper_intensity` | Parsed from parameters: temper intensity setting | Activity parameter | Yes | **Keep** — parsed from parameters |
| `sorting_machine_ejection_position` | Parsed from parameters: ejection position (1/2/3) | Activity parameter | Yes | **Keep** — parsed from parameters |

## Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (93% missing, only 42 non-null), out of scope for simulation |
| `requested_service_url` | Redundant — resource, activity, and parameters already captured |
| `SubProcessID` | Mostly missing (67%), UUIDs not useful for simulation |
| `current_task` | Mostly missing (68%), natural language descriptions not actionable |
| `unsatisfied_condition_description` | Mostly missing (96%), detailed error diagnostics not needed for simulation |
| `identifier:id` | Redundant — same 192 unique values as `event_id` |
| `case:concept:name` | Exact duplicate of `case` column |
| `complete_service_time` | Only on complete rows; measures scheduled-to-complete span (includes queueing delay), not pure service time. Actual service duration derived from `operation_end_time − time:timestamp` on start rows instead. |
| `parameters` | Original string-dict; parsed into individual columns above |

## Log Schema

The event log uses a **lifecycle layout** with 3 transitions per activity instance:

| Schema Field | Column | Value |
|---|---|---|
| case_col | `case` | — |
| activity_col | `concept:name` | — |
| resource_col | `org:resource` | — |
| variant_col | `process_model_id` | — |
| lifecycle_col | `lifecycle:transition` | — |
| instance_col | `event_id` | — |
| start_col | `time:timestamp` | — |
| end_col | *(derived)* | `operation_end_time` on start rows |
| enabled_value | — | `scheduled` |
| start_value | — | `start` |
| complete_value | — | `complete` |
| state_col | `lifecycle:state` | — |
| success_values | — | `["success"]` |
| failure_values | — | `["failure"]` |

### Lifecycle Transitions

Each activity instance (identified by `event_id`) has exactly 3 rows:

1. **scheduled** — Activity enters the queue/request state. `time:timestamp` = request time. `lifecycle:state` = "assigned".
2. **start** — Service begins. `time:timestamp` = service start. `lifecycle:state` = "inProgress". `operation_end_time` = service end time.
3. **complete** — Activity finishes. `time:timestamp` ≈ `operation_end_time`. `lifecycle:state` = "success" or "failure".

### Duration Computation

- **Actual service duration**: `operation_end_time − time:timestamp` on **start** rows only.
  - Mean: ~32s, Median: ~33s, Range: 0.02s–245.7s
- **Waiting time** (queue time): `time:timestamp` on start row − `time:timestamp` on scheduled row.
- **complete_service_time** was NOT used — it measures the full scheduled-to-complete span including queueing delay.

### Outcome Mapping

- `lifecycle:state` = "success" → 184 instances (95.8%)
- `lifecycle:state` = "failure" → 8 instances (4.2%)
- `response_status_code` provides additional failure detail:
  - 200: Success (184)
  - 418: Precondition failed (7)
  - 401: Authentication error (1)

## Cleaning Summary

- **Rows**: 576 → 576 (no row removal)
- **Duplicates**: 0 (none found)
- **Columns dropped**: 9 (see Excluded Columns table)
- **Columns parsed**: `parameters` string-dict → 9 individual columns
- **Net column count**: 20 → 20

## Remaining Ambiguities

1. **`operation_end_time` on scheduled rows** — contains a predicted end time (differs from actual). Only the value on **start** rows is used for actual duration computation.
2. **`planned_operation_time`** — kept for reference but not used in simulation; actual durations supersede planned values.
3. **`case` vs `process_model_id`** — `case` encodes both variant and batch (e.g., "WF_101_30"), while `process_model_id` is just the variant ("WF_101"). Both are retained as they serve different purposes (case grouping vs variant routing).
4. **One duplicate `operation_end_time`** — event_id 2645 has the same `operation_end_time` on both start and complete rows (the last event in the log). This is valid: the service ended exactly when the complete event was recorded.
