## Log Schema

### Layout
**Lifecycle layout** — one activity instance spans 3 rows (scheduled → start → complete).

### Schema Mapping

| Schema Field | Column | Value |
|-------------|--------|-------|
| `case_col` | `case` | Workpiece ID (e.g., `WF_104_20`) |
| `activity_col` | `concept:name` | Activity name (e.g., `/vgr/pick_up_and_transport`) |
| `resource_col` | `org:resource` | Executing resource (e.g., `vgr_1`, `hbw_2`) |
| `start_col` | `time:timestamp` | Event timestamp (ISO 8601) |
| `end_col` | *(derived)* | `operation_end_time` on the `start` transition row |
| `variant_col` | `process_model_id` | Product variant (e.g., `WF_101`) |
| `lifecycle_col` | `lifecycle:transition` | Transition type |
| `instance_col` | `identifier:id` | Activity instance ID (e.g., `a_33654`) |
| `enabled_value` | — | `scheduled` |
| `start_value` | — | `start` |
| `complete_value` | — | `complete` |
| `state_col` | `lifecycle:state` | Outcome state |
| `success_values` | — | `["success"]` |
| `failure_values` | — | `["failure"]` |

### Duration Computation
- **Actual service duration** = `operation_end_time` − `time:timestamp` where `lifecycle:transition` is `start`.
- Do **not** use `complete_service_time` — it measures the full scheduled-to-complete span which includes queueing delay, not service time.

### Waiting Time
- Observable as `time:timestamp` of `start` row − `time:timestamp` of `scheduled` row (same `identifier:id`).

### Dataset Statistics
- **Instances:** 192 activity instances
- **Cases:** 18 workpieces
- **Activities:** 20 distinct activity types
- **Resources:** 15 distinct resources
- **Variants:** 9 product variants
- **Success rate:** 184/192 (95.8%)
- **Failures:** 8 (response_status_code: 401 auth, 418 precondition)

### Parsed Parameter Columns
The `parameters` column (string-encoded Python dict) contains the following sub-columns:

| Parsed Column | Source Key | Non-null | Role |
|--------------|-----------|----------|------|
| `start_position` | `parameter_start_position` | 342 | Transport origin |
| `end_position` | `parameter_end_position` | 342 | Transport destination |
| `quantity` | `parameter_quantity` | 33 | Batch quantity |
| `workpiece_size` | `parameter_burn_workpiece_size` | 57 | Burn workpiece size |
| `burn_workpiece_thickness` | `parameter_burn_workpiece_thickness` | 39 | Burn workpiece thickness |
| `hbw_slot` | `parameter_hbw_slot` | 138 | High-bay warehouse slot |
| `use_nfc` | `parameter_use_nfc` | 156 | NFC usage flag |
| `sorting_machine_ejection_position` | `parameter_sorting_machine_ejection_position` | 18 | Sorting machine position |
| `temper_intensity` | `parameter_temper_intensity` | 15 | Tempering intensity |
