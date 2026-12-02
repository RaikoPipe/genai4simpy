# Column Mapping Report — Fischertechnik Lab A

## Dataset Summary

| Metric | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 576 |
| Rows (cleaned) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 19 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Process model variants | 9 |
| Time span | 2021-07-06 15:08:27 → 15:41:51 UTC (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (response codes: 418 × 7, 401 × 1) |

## Log Schema

The event log uses a **lifecycle layout** where each activity instance spans 3 rows (scheduled → start → complete), linked by `event_id`.

| Schema Field | Column | Value |
|---|---|---|
| Case (workpiece) | `case` | — |
| Activity | `concept:name` | — |
| Resource | `org:resource` | — |
| Variant (process model) | `process_model_id` | — |
| Lifecycle transition | `lifecycle:transition` | — |
| Instance ID | `event_id` | — |
| Enabled (queue entry) | `lifecycle:transition` = `"scheduled"` | — |
| Service start | `lifecycle:transition` = `"start"` | — |
| Service end | `lifecycle:transition` = `"complete"` | — |
| Timestamp column | `time:timestamp` | ISO 8601 strings |
| Outcome | `lifecycle:state` | `"success"` / `"failure"` |

**Duration computation:** Actual service duration = `time:timestamp` of the `start` row subtracted from `operation_end_time` (which is the `time:timestamp` of the `complete` row). Do **not** use `complete_service_time` — it measures the full scheduled-to-complete span including queueing delay.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for all lifecycle transitions | Yes | Keep |
| `operation_end_time` | Timestamp of operation completion (redundant with complete row's `time:timestamp`) | Reference / validation | Yes (low priority) | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled / start / complete | Lifecycle column | Yes | Keep |
| `lifecycle:state` | Outcome: assigned / inProgress / success / failure | Outcome column | Yes | Keep |
| `event_id` | Activity instance identifier (192 unique, each appears 3×) | Instance linking column | Yes | Keep |
| `identifier:id` | Activity-level unique ID (e.g. `a_32311`) | Alternative instance ID | No | Keep (reference) |
| `process_model_id` | Process model / product variant (WF_101…WF_1107) | Variant column | Yes | Keep |
| `case` | Workpiece ID (e.g. `WF_101_30`) | Case column | Yes | Keep |
| `concept:name` | Activity name with resource prefix (e.g. `/vgr/pick_up_and_transport`) | Activity column | Yes | Keep |
| `requested_service_url` | REST API URL with activity params embedded | Raw request data | No | Keep (reference) |
| `org:resource` | Executing resource name (e.g. `vgr_1`, `hbw_2`) | Resource column | Yes | Keep |
| `planned_operation_time` | Planned duration (e.g. `0 days 00:00:46`) | Reference duration | Yes (low priority) | Keep |
| `parameters` | String-dict of activity parameters (positions, quantities, sizes) | Parameter source | Yes | Keep (parse into separate columns) |
| `case:concept:name` | Duplicate of `case` column | Redundant case ID | No | Keep (reference) |
| `SubProcessID` | UUID sub-process identifier (385 missing) | Sub-process grouping | No | Keep (reference) |
| `current_task` | Human-readable task description (390 missing) | Descriptive text | No | Keep (reference) |
| `response_status_code` | HTTP status: 200 (success), 418 (precondition), 401 (auth) | Failure-type detail | Yes | Keep |
| `complete_service_time` | Full scheduled-to-complete duration (384 missing) | Queue+service duration | No | Keep (reference, not for service time) |
| `human_workstation_green_button_pressed` | Binary flag for manual button press (534 missing) | Manual intervention | No | **Dropped** |
| `unsatisfied_condition_description` | Precondition failure details for 8 failed instances | Failure diagnostics | No | Keep (reference) |

## Parameters Column — Parsing Plan

The `parameters` column contains Python string-dict representations. Parse into separate columns:

| Extracted Column | Source Key Pattern | Example Values |
|---|---|---|
| `start_position` | `parameter_start_position` | `hw_1_pos`, `hbw_2_pos`, `mm_1_initial_pos` |
| `end_position` | `parameter_end_position` | `hbw_1_waiting_platform_pos`, `dm_2_sink_pos` |
| `quantity` | `parameter_quantity` | `4`, `6`, `8`, `10` |
| `workpiece_size` | `parameter_burn_workpiece_size` | `30`, `40`, `50`, `60`, `regular`, `large`, `middle`, `maxi` |

Additional parameter keys observed (not extracted as top-level columns):
- `parameter_hbw_slot`, `parameter_use_nfc` — HBW-specific
- `parameter_temper_intensity` — oven-specific
- `parameter_burn_workpiece_thickness` — burn-specific (`thin`/`thick`)
- `parameter_sorting_machine_ejection_position` — sorter-specific (1, 2, 3)

## Excluded Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (534/576 missing), out of scope for automated simulation |

## Cleaning Summary

- **Rows removed:** 0 (no duplicate or missing-key removal per instructions)
- **Columns dropped:** 1 (`human_workstation_green_button_pressed`)
- **Columns retained:** 19
- **Output:** `eventlog_cleaned.parquet`

## Remaining Ambiguities

1. **`operation_end_time` vs complete row `time:timestamp`:** Both represent the completion timestamp. Per context, actual service duration = `operation_end_time` − `time:timestamp` of the `start` row. These should be equivalent to the complete row's `time:timestamp` but `operation_end_time` is the authoritative end time per the provided context.
2. **`requested_service_url`** contains overlapping information with `parameters` and `concept:name`. It is retained for reference but not parsed into the simulation model.
3. **`complete_service_time`** is retained for reference only. It measures the full scheduled-to-complete span (including queueing), not pure service time.
