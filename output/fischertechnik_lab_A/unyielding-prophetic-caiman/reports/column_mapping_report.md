# Column Mapping Report — Fischertechnik Manufacturing Event Log

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Rows (raw) | 576 |
| Columns (raw) | 20 |
| Columns (cleaned) | 22 |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-06 15:08:27 → 15:41:51 UTC (~53 min) |
| Success rate | 184/192 (95.8%) |
| Failures | 8 (4.2%) |

The log uses a **lifecycle layout**: each activity instance produces 3 rows (scheduled → start → complete), yielding 576 = 192 × 3 rows.

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle event time (enabled/start/complete) | Yes | Keep |
| `operation_end_time` | Planned operation end time | Service end timestamp | Yes | Keep |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle transition marker | Yes | Keep |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome (success/failure) | Yes | Keep |
| `event_id` | Activity instance ID (integer) | Links lifecycle rows of one instance | Yes | Keep |
| `identifier:id` | Activity instance ID (string, e.g. a_31551) | Links lifecycle rows of one instance | Yes | Keep |
| `process_model_id` | Product variant/workflow (WF_101..WF_1107) | Variant column | Yes | Keep |
| `case` | Workpiece ID (e.g. WF_104_20) | Case/entity ID | Yes | Keep |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport) | Activity type | Yes | Keep |
| `requested_service_url` | REST service URL with resource & params | Reference only | No | Keep (low priority) |
| `org:resource` | Executing resource (e.g. vgr_1, hbw_2) | Resource/machine | Yes | Keep |
| `planned_operation_time` | Planned duration (e.g. 0 days 00:01:42) | Reference duration | Yes (low) | Keep |
| `response_status_code` | HTTP status: 200/401/418 | Failure-type detail | Yes | Keep |
| `complete_service_time` | Full scheduled-to-complete duration | Queueing + service time | No | Keep (reference) |
| `start_position` | Parsed: movement start position | Movement parameter | Yes | Keep (parsed) |
| `end_position` | Parsed: movement end position | Movement parameter | Yes | Keep (parsed) |
| `quantity` | Parsed: batch quantity | Batch parameter | Yes | Keep (parsed) |
| `workpiece_size` | Parsed: burn workpiece size | Processing parameter | Yes | Keep (parsed) |
| `hbw_slot` | Parsed: high-bay warehouse slot | Storage parameter | Yes | Keep (parsed) |
| `use_nfc` | Parsed: NFC usage flag | Control parameter | Yes | Keep (parsed) |
| `temper_intensity` | Parsed: oven temper intensity | Processing parameter | Yes | Keep (parsed) |
| `sorting_machine_ejection_position` | Parsed: SM ejection position | Sorting parameter | Yes | Keep (parsed) |

### Dropped Columns

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (42/576 non-null), out of scope |
| `case:concept:name` | Duplicate of `case` |
| `SubProcessID` | Internal UUID, not simulation relevant |
| `current_task` | Verbose human-readable description, not simulation relevant |
| `unsatisfied_condition_description` | Failure diagnostics, not simulation relevant |
| `parameters` | Raw string replaced by parsed columns |

## 3. Log Schema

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

### Schema Notes

- **Lifecycle transitions**: Each activity instance has exactly 3 rows: `scheduled` (queue entry), `start` (service begins), `complete` (service ends).
- **Waiting time**: Observable as `time:timestamp(start) − time:timestamp(scheduled)`.
- **Service time**: Computed as `operation_end_time − time:timestamp(start)`. Note: `complete_service_time` measures the full scheduled-to-complete span (includes queueing delay) and is NOT the service time.
- **Outcome**: `lifecycle:state` on the `complete` row indicates `success` (184) or `failure` (8).
- **Failure detail**: `response_status_code` provides additional failure classification: 401 (auth error, 1 occurrence), 418 (precondition failed, 7 occurrences).
- **Instance linking**: Both `identifier:id` (string) and `event_id` (integer) uniquely identify activity instances. `identifier:id` is used as the primary instance column.

## 4. Cleaning Summary

- **Rows removed**: 0 (no row/duplicate removal per instructions)
- **Columns dropped**: 6 (irrelevant/sparse/duplicate)
- **Columns added**: 9 (parsed from `parameters` string-dict)
- **Final shape**: 576 rows × 22 columns
- **Output**: `eventlog_cleaned.parquet`

## 5. Remaining Ambiguities

1. **`requested_service_url`**: Contains resource name, start/end positions, and business key embedded in a URL. Currently kept for reference but could be parsed further if needed.
2. **`complete_service_time`**: Measures scheduled-to-complete duration (includes queueing). Not used for service time computation per instructions, but retained for reference.
3. **`burn_workpiece_thickness`**: Not explicitly requested by user but present in parameters. Dropped as it was not in the requested parse list (start_position, end_position, quantity, workpiece_size).
4. **Multiple instance identifiers**: Both `identifier:id` and `event_id` serve the same purpose. `identifier:id` is used as primary; `event_id` is retained.
