# Log Schema Specification

## Layout Type
**Lifecycle layout** — one row per lifecycle transition; each activity instance spans exactly 3 rows (`scheduled` → `start` → `complete`).

## Schema Fields

| Field | Column | Notes |
|---|---|---|
| `case_col` | `case` | Workpiece/case ID (e.g., `WF_101_30`) |
| `activity_col` | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing resource (e.g., `vgr_1`, `hbw_2`) |
| `variant_col` | `process_model_id` | Product variant (e.g., `WF_101`) |
| `start_col` | `time:timestamp` | Event timestamp (ISO 8601 with timezone) |
| `end_col` | `operation_end_time` | Operation completion timestamp |
| `lifecycle_col` | `lifecycle:transition` | Transition type: `scheduled`, `start`, `complete` |
| `instance_col` | `identifier:id` | Links the 3 lifecycle rows of one activity instance (e.g., `a_32104`) |
| `enabled_value` | `scheduled` | Queue entry / request row |
| `start_value` | `start` | Service start row |
| `complete_value` | `complete` | Completion row |
| `state_col` | `lifecycle:state` | Outcome: `success` or `failure` (on complete rows) |
| `success_values` | `["success"]` | — |
| `failure_values` | `["failure"]` | — |

## Duration Computation

**Actual service duration** is computed from `start`-transition rows only:
```
actual_duration = operation_end_time − time:timestamp  (where lifecycle:transition == 'start')
```

**Do NOT use** `complete_service_time` for service duration. It measures the full scheduled-to-complete span, which includes queueing delay.

## Waiting Time

Waiting time is observable because `enabled_value` (`scheduled`) is mapped:
```
waiting_time = time:timestamp(start) − time:timestamp(scheduled)
```

## Dataset Statistics

| Metric | Value |
|---|---|
| Total rows | 576 |
| Activity instances | 192 |
| Transitions per instance | 3 |
| Cases | 18 |
| Activities | 20 |
| Resources | 15 |
| Variants | 9 |
| Success outcomes | 184 |
| Failure outcomes | 8 |
| Time span | ~3183 seconds |

## Additional Columns Retained

| Column | Purpose |
|---|---|
| `response_status_code` | HTTP status on complete rows (200=OK, 401=auth, 418=precondition); provides failure-type detail beyond `lifecycle:state` |
| `planned_operation_time` | Planned duration for reference (low priority) |
| `complete_service_time` | Full scheduled-to-complete span for reference (not service time) |
| `start_position`, `end_position` | Parsed from `parameters`; transport origin/destination |
| `quantity` | Parsed from `parameters`; batch quantity |
| `burn_workpiece_size`, `burn_workpiece_thickness` | Parsed from `parameters`; workpiece dimensions |
| `hbw_slot`, `use_nfc` | Parsed from `parameters`; warehouse slot and NFC flag |
| `temper_intensity` | Parsed from `parameters`; tempering intensity |
| `sorting_machine_ejection_position` | Parsed from `parameters`; ejection position |

## Columns Dropped

| Column | Reason |
|---|---|
| `human_workstation_green_button_pressed` | Sparse (42/576 non-null), out of scope |
| `parameters` | Dropped after parsing into individual columns |
