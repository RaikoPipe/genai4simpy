# Column Mapping Report

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Shape | 576 rows × 20 columns |
| Layout | Lifecycle (3 transitions per activity instance) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Activities | 20 |
| Resources | 15 |
| Process model variants | 9 |
| Success rate | 184/192 (95.8%) |
| Failure rate | 8/192 (4.2%) |
| Duplicate rows | 0 |
| Time span | 2021-07-06 15:08:27 → 16:00:49 UTC (~53.7 min) |

---

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601) | Timestamp for each lifecycle transition | Yes | **KEEP** — primary time column |
| `operation_end_time` | Predicted/actual end time of operation | End-of-service timestamp (on start rows) | Yes | **KEEP** — used to compute actual_duration |
| `lifecycle:transition` | Lifecycle phase: scheduled/start/complete | Lifecycle transition indicator | Yes | **KEEP** — schema backbone |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | Activity outcome state | Yes | **KEEP** — success/failure classification |
| `event_id` | Activity instance ID (integer, 192 unique) | Links 3 lifecycle rows per instance | Yes | **KEEP** — instance_col |
| `identifier:id` | Activity instance UUID (e.g. a_31551) | Alternative instance identifier | No | **DROP** — redundant with event_id |
| `process_model_id` | Workflow variant (WF_101–WF_1107, 9 unique) | Product/process variant | Yes | **KEEP** — variant_col |
| `case` | Workpiece ID (e.g. WF_104_20, 18 unique) | Case/workpiece identifier | Yes | **KEEP** — case_col |
| `concept:name` | Activity name (e.g. /vgr/pick_up_and_transport, 20 unique) | Activity type | Yes | **KEEP** — activity_col |
| `requested_service_url` | REST API URL with query params | Raw service request detail | No | **DROP** — redundant with other columns |
| `org:resource` | Resource name (e.g. vgr_1, hbw_2, 15 unique) | Executing resource | Yes | **KEEP** — resource_col |
| `planned_operation_time` | Planned duration (e.g. "0 days 00:00:46") | Reference planned duration | Low | **KEEP** — reference only |
| `parameters` | String-dict of operation parameters | Operation-specific parameters | Yes | **TRANSFORM** — parse into separate columns |
| `case:concept:name` | Duplicate of `case` column | Redundant case identifier | No | **DROP** — identical to `case` |
| `SubProcessID` | UUID subprocess identifier (385 missing) | Subprocess grouping | No | **DROP** — sparse, not simulation-relevant |
| `current_task` | Human-readable task description (390 missing) | Descriptive task label | No | **DROP** — sparse, redundant with concept:name |
| `response_status_code` | HTTP status: 200 (success), 418 (precondition), 401 (auth) | Failure-type detail | Yes | **KEEP** — provides failure-type detail beyond lifecycle:state |
| `complete_service_time` | Full scheduled-to-complete span (includes queueing) | NOT pure service time | No | **DROP** — includes queueing delay, not service time |
| `human_workstation_green_button_pressed` | Binary: green button pressed (534 missing, 92.7% sparse) | Human interaction flag | No | **DROP** — sparse, out of scope |
| `unsatisfied_condition_description` | JSON of failed precondition checks (552 missing) | Failure diagnostics | No | **DROP** — sparse, diagnostic only |

---

## Parameters Column — Parsing Specification

The `parameters` column contains a Python dict string with a `children` list of key-value tuples. Parse into separate columns:

| Extracted Column | Source Key Pattern | Example Values |
|---|---|---|
| `start_position` | `parameter_start_position` | `mm_1_initial_pos`, `ov_1_pos`, `hbw_2_pos` |
| `end_position` | `parameter_end_position` | `sm_1_lb_1_pos`, `mm_1_initial_pos`, `ov_2_pos` |
| `quantity` | `parameter_quantity` | `4`, `6`, `8`, `10` |
| `workpiece_size` | `parameter_burn_workpiece_size` | `30`, `40`, `50`, `60`, `regular`, `large`, `maxi`, `middle` |

Additional parameter keys found (not extracted as primary columns):
- `parameter_hbw_slot` — warehouse slot identifier
- `parameter_use_nfc` — NFC usage flag (true/false)
- `parameter_burn_workpiece_thickness` — thickness (thin/thick)
- `parameter_temper_intensity` — oven temper setting
- `parameter_sorting_machine_ejection_position` — ejection position (1.0, 2.0, 3.0)

Parsing approach:
1. Parse the string as a Python dict using `ast.literal_eval`
2. Iterate over `children` list
3. Map known parameter keys to column names
4. Fill with NaN when parameter not present for that activity

---

## Actual Duration Computation

**Formula:** `actual_duration = operation_end_time − time:timestamp` (from **start** transition rows only)

**Why start rows only:**
- Each activity instance has 3 lifecycle rows: scheduled → start → complete
- The `start` row's `time:timestamp` marks when service actually begins
- The `start` row's `operation_end_time` marks when service actually ends
- This gives the pure service time (processing time)

**Why NOT `complete_service_time`:**
- `complete_service_time` measures the full span from `scheduled` to `complete`
- This includes **queueing delay** (time between scheduled and start)
- Example: event_id 2449 has actual_duration=38.55s but complete_service_time=190.70s
- The 152s difference is queueing/waiting time, not service time
- Using `complete_service_time` would severely overestimate processing times

**Validation:**
- Actual duration mean: 31.9s, median: 33.1s, max: 245.7s
- Complete service time mean: 114.7s, median: 44.0s, max: 1286.9s
- The large skew in complete_service_time confirms queueing contamination

---

## Why `response_status_code` Should Be Kept

- Present only on `complete` transition rows (192 non-null out of 576)
- Values: 200 (184 rows, success), 418 (7 rows, precondition failed), 401 (1 row, auth error)
- Provides **failure-type detail** beyond the binary `lifecycle:state` (success/failure)
- Distinguishes between precondition failures (418) and authentication failures (401)
- Useful for simulation analysis of failure modes

---

## Why `human_workstation_green_button_pressed` Should Be Dropped

- 92.7% missing (534/576 rows are NaN)
- Only 42 non-null values (36 = 1.0, 6 = 0.0)
- Only relevant to human workstation activities
- Out of scope for discrete-event simulation of resource utilization
- Sparse binary flag adds no simulation value

---

## Why `planned_operation_time` Should Be Retained

- Present on all 576 rows (no missing values)
- 24 unique planned durations ranging from 5s to 3m42s
- Provides a **reference benchmark** against actual durations
- Useful for comparing planned vs actual performance
- Low priority for simulation but valuable for analysis
- Retained as-is (string format: "0 days HH:MM:SS")

---

## Cleaning Summary

### Columns to DROP (8):
1. `identifier:id` — redundant with `event_id`
2. `case:concept:name` — identical to `case`
3. `requested_service_url` — redundant with other columns
4. `SubProcessID` — sparse (385 missing), not simulation-relevant
5. `current_task` — sparse (390 missing), redundant with `concept:name`
6. `complete_service_time` — includes queueing delay, not pure service time
7. `human_workstation_green_button_pressed` — 92.7% sparse, out of scope
8. `unsatisfied_condition_description` — 95.8% sparse, diagnostic only

### Columns to KEEP (10):
- `time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`
- `event_id`, `process_model_id`, `case`, `concept:name`, `org:resource`
- `planned_operation_time`, `response_status_code`, `parameters`

### Columns to TRANSFORM (1):
- `parameters` → parse into `start_position`, `end_position`, `quantity`, `workpiece_size`

### Row Operations:
- **No row removal** — all 576 rows retained
- **No duplicate removal** — 0 duplicate rows exist

---

## Remaining Ambiguities

1. **`operation_end_time` on scheduled rows**: The `operation_end_time` on `scheduled` rows appears to be a predicted/estimated end time. Only the `start` row's `operation_end_time` reflects the actual service end. This is handled by computing actual_duration from start rows only.

2. **`operation_end_time` on complete rows**: On `complete` rows, `operation_end_time` equals `time:timestamp` (the completion timestamp). This is consistent but redundant.

3. **Parameters parsing**: Some parameter keys are activity-specific (e.g., `parameter_burn_workpiece_size` only on burn activities). Extracted columns will have NaN for activities that don't use them.
