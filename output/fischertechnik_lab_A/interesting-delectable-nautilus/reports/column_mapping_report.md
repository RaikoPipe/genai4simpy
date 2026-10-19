# Column Mapping Report — Fischertechnik Lab A

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 (no rows removed) |
| Columns (raw) | 20 |
| Columns (cleaned) | 20 (9 original + 9 parsed parameters + 2 retained) |
| Activity instances | 192 (3 lifecycle rows each: scheduled → start → complete) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 (`process_model_id`) |
| Observation window | 2021-07-06 15:08:27.914 UTC → 2021-07-06 16:01:31.117 UTC (53 min 3.2 s) |
| Success rate | 184 / 192 = 95.8% |
| Failure count | 8 |

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Lifecycle event time | Yes | **Retain** — maps to `start_col` in lifecycle schema |
| `operation_end_time` | Predicted/actual operation completion time | Service end timestamp | Yes | **Retain** — maps to `end_col` |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Lifecycle transition marker | Yes | **Retain** — maps to `lifecycle_col` |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | Activity outcome | Yes | **Retain** — maps to `state_col` |
| `identifier:id` | Unique activity instance ID (e.g. `a_34390`) | Instance identifier | Yes | **Retain** — maps to `instance_col` |
| `process_model_id` | Product variant / workflow type (e.g. `WF_101`) | Variant / process model | Yes | **Retain** — maps to `variant_col` |
| `case` | Workpiece ID (e.g. `WF_101_30`) | Case / entity identifier | Yes | **Retain** — maps to `case_col` |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity type | Yes | **Retain** — maps to `activity_col` |
| `org:resource` | Executing resource (e.g. `vgr_1`, `hbw_2`) | Resource identifier | Yes | **Retain** — maps to `resource_col` |
| `planned_operation_time` | Planned duration string (e.g. `0 days 00:00:46`) | Reference duration | Low | **Retain** — kept for reference only |
| `response_status_code` | HTTP status: 200 (OK), 401 (auth), 418 (precondition) | Failure-type detail | Yes | **Retain** — provides failure classification beyond lifecycle:state |
| `start_position` | Parsed from `parameters`: origin position | Routing parameter | Yes | **Retained** (parsed) |
| `end_position` | Parsed from `parameters`: destination position | Routing parameter | Yes | **Retained** (parsed) |
| `quantity` | Parsed from `parameters`: batch quantity | Quantity parameter | Yes | **Retained** (parsed) |
| `workpiece_size` | Parsed from `parameters`: size (e.g. `30`, `regular`, `large`) | Workpiece attribute | Yes | **Retained** (parsed) |
| `workpiece_thickness` | Parsed from `parameters`: thickness (`thin`/`thick`) | Workpiece attribute | Yes | **Retained** (parsed) |
| `hbw_slot` | Parsed from `parameters`: high-bay warehouse slot | Resource parameter | Yes | **Retained** (parsed) |
| `use_nfc` | Parsed from `parameters`: NFC usage flag | Process parameter | Yes | **Retained** (parsed) |
| `temper_intensity` | Parsed from `parameters`: temper intensity setting | Process parameter | Yes | **Retained** (parsed) |
| `sorting_machine_ejection_position` | Parsed from `parameters`: ejection slot (1, 2, 3) | Routing parameter | Yes | **Retained** (parsed) |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows:

| Schema Field | Column | Value |
|---|---|---|
| `case_col` | `case` | — |
| `activity_col` | `concept:name` | — |
| `resource_col` | `org:resource` | — |
| `variant_col` | `process_model_id` | — |
| `lifecycle_col` | `lifecycle:transition` | — |
| `instance_col` | `identifier:id` | — |
| `start_col` | `time:timestamp` | — |
| `end_col` | `operation_end_time` | — |
| `enabled_value` | — | `scheduled` |
| `start_value` | — | `start` |
| `complete_value` | — | `complete` |
| `state_col` | `lifecycle:state` | — |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Lifecycle Flow

```
scheduled  →  start  →  complete
  (t₀)        (t₁)       (t₂)
  queue      service    outcome
  entry      begins     (success/failure)
```

- **Waiting time** = `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row
- **Service time** = `operation_end_time` of `start` row − `time:timestamp` of `start` row
- **Total span** = `operation_end_time` of `complete` row − `time:timestamp` of `scheduled` row

### Observation Window

```
window:
  start: "2021-07-06T15:08:27.914751+00:00"
  end:   "2021-07-06T16:01:31.117000+00:00"
  duration_seconds: 3183.202249
```

## Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | 92.7% missing; sparse binary flag for manual intervention; out of scope for simulation |
| `case:concept:name` | Exact duplicate of `case` column |
| `requested_service_url` | Redundant — URL-encoded version of activity, resource, and parameters already captured in dedicated columns |
| `SubProcessID` | 66.8% missing; UUIDs with no simulation relevance |
| `current_task` | 67.7% missing; natural-language description redundant with `concept:name` |
| `unsatisfied_condition_description` | 95.8% missing; detailed precondition failure diagnostics, not needed for simulation |
| `complete_service_time` | Measures full scheduled-to-complete span (includes queueing delay), not pure service time. Service time is computed from `operation_end_time` − `time:timestamp` of the `start` transition. |
| `event_id` | Redundant with `identifier:id` (same grouping, different format) |
| `parameters` | Original string-dict replaced by 9 parsed columns |

## Cleaning Summary

- **Rows removed**: 0 (no row/duplicate removal per instructions)
- **Columns dropped**: 9 (see Excluded Columns table)
- **Columns added**: 9 (parsed from `parameters` string-dict)
- **Net column count**: 20 → 20
- **Parameter parsing**: Extracted `start_position`, `end_position`, `quantity`, `workpiece_size`, `workpiece_thickness`, `hbw_slot`, `use_nfc`, `temper_intensity`, `sorting_machine_ejection_position` from the `parameters` column
- **Numeric conversions**: `quantity` and `sorting_machine_ejection_position` converted to numeric types

## Remaining Ambiguities

1. **`planned_operation_time`**: Retained for reference but superseded by actual service times. Format is `"0 days HH:MM:SS"` — may need parsing for comparison with actual durations.
2. **`response_status_code`**: Only present on `complete` rows (66.7% missing on scheduled/start rows). Values: 200 (success), 418 (precondition failed), 401 (auth error). Maps to 8 failures in `lifecycle:state`.
3. **`workpiece_size`**: Mixed types — numeric strings (`"30"`, `"40"`, `"50"`, `"60"`) and categorical values (`"regular"`, `"large"`, `"maxi"`, `"middle"`). May need separate handling.
4. **`case` vs `process_model_id`**: `case` encodes both variant and instance (e.g., `WF_101_30` = variant WF_101, instance 30). `process_model_id` is the variant alone. Both retained for clarity.
