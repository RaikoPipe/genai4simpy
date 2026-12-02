# Column Mapping Report

## Dataset Summary
- **Source**: Fischertechnik Lab A event log
- **Rows**: 576
- **Columns (original)**: 20
- **Columns (cleaned)**: 14
- **Columns dropped**: 7
- **Rows removed**: 0
- **Duplicates removed**: 0

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|--------|------------------|-----------------|--------------|--------|
| time:timestamp | Event timestamp | Lifecycle transition time | Yes | Keep |
| operation_end_time | Planned operation end time | Reference timestamp | No | Keep (informational) |
| lifecycle:transition | Activity lifecycle state | Lifecycle transition | Yes | Keep |
| lifecycle:state | Activity state (success/failure) | Outcome indicator | Yes | Keep |
| event_id | Unique event identifier | Instance linking key | Yes | Keep |
| process_model_id | Process model / variant identifier | Product variant | Yes | Keep |
| case | Work-piece / case identifier | Case ID | Yes | Keep |
| concept:name | Activity / operation name | Activity name | Yes | Keep |
| org:resource | Executing resource / station | Resource name | Yes | Keep |
| planned_operation_time | Planned start time | Reference timestamp | No | Keep (informational) |
| response_status_code | HTTP/service response code | Outcome indicator | No | Keep (informational) |
| complete_service_time | Actual service completion time | Reference timestamp | No | Keep (informational) |
| parameter_hbw_slot | HBW slot configuration (hbw_1_automatic_pos, hbw_2_automatic_pos) | Product variant parameter | Yes | Extracted from parameters |
| parameter_use_nfc | NFC usage flag (true/false) | Product variant parameter | Yes | Extracted from parameters |

## Excluded Columns (Dropped)
1. `human_workstation_green_button_pressed` - Not relevant for simulation
2. `case:concept:name` - Redundant with `case` column
3. `identifier:id` - Redundant identifier
4. `SubProcessID` - Not needed for simulation
5. `current_task` - Redundant with `concept:name`
6. `unsatisfied_condition_description` - Not relevant for simulation
7. `requested_service_url` - Not relevant for simulation

## Log Schema

### Layout Type: Lifecycle Layout
- **Case Column**: `case`
- **Activity Column**: `concept:name`
- **Resource Column**: `org:resource`
- **Lifecycle Column**: `lifecycle:transition`
- **Instance Column**: `event_id`
- **Start Value**: `start`
- **Enabled Value**: `scheduled`
- **Complete Value**: `complete`
- **State Column**: `lifecycle:state`
- **Success Values**: `["success"]`
- **Failure Values**: `["failure"]`
- **Start Timestamp**: `time:timestamp` (from start row)
- **End Timestamp**: `time:timestamp` (from complete row)
- **Variant Column**: `process_model_id`

### Lifecycle Transitions
Each activity instance spans 3 rows:
1. **scheduled** - Activity enters queue (enabled/request time)
2. **start** - Service begins (start time)
3. **complete** - Service ends (end time, with success/failure state)

### Product Variants
- `process_model_id`: Identifies the process model/variant
- `parameter_hbw_slot`: HBW slot configuration (hbw_1_automatic_pos, hbw_2_automatic_pos, or NaN)
- `parameter_use_nfc`: NFC usage flag (true/false or NaN)

## Cleaning Summary
- Dropped 7 non-simulation-relevant columns
- Parsed `parameters` column (JSON-like strings) and extracted:
  - `parameter_hbw_slot` (96 hbw_2_automatic_pos, 42 hbw_1_automatic_pos, 438 NaN)
  - `parameter_use_nfc` (138 true, 18 false, 420 NaN)
- No rows removed
- No duplicates removed

## Remaining Ambiguities
- `parameter_hbw_slot` and `parameter_use_nfc` are NaN for many rows (438 and 420 respectively). These parameters appear only on certain activity types.
- `operation_end_time`, `planned_operation_time`, `complete_service_time` are kept as informational but not used in the log schema.
- `response_status_code` is kept as informational but not used in the log schema.
