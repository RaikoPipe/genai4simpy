# Column Mapping Report — Miniature Fluorescent Myna (Fischertechnik Lab C)

## 1. Dataset Summary

| Property | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Cleaned file | `eventlog_cleaned.parquet` |
| Rows (raw) | 1,137 |
| Rows (cleaned) | 1,137 |
| Columns (raw) | 20 |
| Columns (cleaned) | 12 |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Process model variants | 9 |
| Time span | 2021-07-01 18:48:23 → 2021-07-01 20:19:24 UTC (~91 min) |
| Outcomes | 374 success, 5 failure |

The log uses a **lifecycle layout**: each activity instance produces exactly 3 rows with transitions `scheduled` → `start` → `complete`, linked by `event_id` (379 unique values × 3 = 1,137 rows).

---

## 2. Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant | Action |
|---|---|---|---|---|
| `time:timestamp` | Event timestamp (ISO 8601, UTC) | Timestamp for each lifecycle transition | ✅ Yes | **Keep** — primary time column |
| `operation_end_time` | Expected/actual end time per transition | Auxiliary timestamp | ⚠️ Partial | **Keep** — useful for duration analysis (on `start` rows: `operation_end_time` − `time:timestamp` = actual processing duration) |
| `lifecycle:transition` | Lifecycle state: scheduled/start/complete | Lifecycle column | ✅ Yes | **Keep** — defines log schema |
| `lifecycle:state` | Outcome: assigned/inProgress/success/failure | State column | ✅ Yes | **Keep** — success/failure indicator |
| `event_id` | Activity instance identifier (int, 2046–2443) | Instance key linking lifecycle rows | ✅ Yes | **Keep** — links the 3 rows per activity instance |
| `identifier:id` | Alternative activity instance ID (string, e.g. `a_26595`) | Redundant instance key | ❌ No | **Keep** — 1:1 with `event_id`; retained for reference |
| `process_model_id` | Process model / product variant (e.g. `WF_103`) | Variant column | ✅ Yes | **Keep** — 9 distinct variants |
| `case` | Case/workpiece ID (e.g. `WF_104_18`) | Case column | ✅ Yes | **Keep** — 37 distinct cases |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity column | ✅ Yes | **Keep** — 21 distinct activities |
| `org:resource` | Executing resource (e.g. `hbw_2`, `vgr_1`) | Resource column | ✅ Yes | **Keep** — 15 distinct resources |
| `planned_operation_time` | Target duration (string, e.g. `0 days 00:00:46`) | Planned duration | ✅ Yes | **Keep** — target processing time per activity |
| `complete_service_time` | Full response time: scheduled→complete (string, e.g. `0:00:55.856544`) | Actual total service time (queue + processing) | ✅ Yes | **Keep** — only on `complete` rows (379 non-null) |
| `case:concept:name` | Duplicate of `case` column | — | ❌ No | **Drop** — identical to `case` |
| `requested_service_url` | HTTP URL with resource, positions, business_key | Routing metadata | ❌ No | **Drop** — not needed for simulation |
| `parameters` | JSON-like string with position/slot parameters | Contextual routing data | ❌ No | **Drop** — context only per instructions |
| `SubProcessID` | UUID sub-process identifier | Internal tracking | ❌ No | **Drop** — only on `start` rows (377/1137 non-null) |
| `current_task` | Human-readable task description | Documentation | ❌ No | **Drop** — only on `start` rows (372/1137 non-null) |
| `response_status_code` | HTTP status: 200 (success), 418/401 (failure) | Redundant outcome | ❌ No | **Drop** — redundant with `lifecycle:state` |
| `human_workstation_green_button_pressed` | Binary flag for human workstation interaction | Operational detail | ❌ No | **Drop** — sparse (51/1137 non-null) |
| `unsatisfied_condition_description` | Error descriptions for failed conditions | Diagnostic | ❌ No | **Drop** — sparse (15/1137 non-null) |

---

## 3. Log Schema

The log follows a **lifecycle layout** (one activity instance = 3 rows):

| Schema Parameter | Value |
|---|---|
| **Layout** | Lifecycle |
| `case_col` | `case` |
| `activity_col` | `concept:name` |
| `resource_col` | `org:resource` |
| `start_col` | `time:timestamp` |
| `end_col` | *(derived from complete row's `time:timestamp`)* |
| `variant_col` | `process_model_id` |
| `lifecycle_col` | `lifecycle:transition` |
| `instance_col` | `event_id` |
| `enabled_value` | `scheduled` |
| `start_value` | `start` |
| `complete_value` | `complete` |
| `state_col` | `lifecycle:state` |
| `success_values` | `["success"]` |
| `failure_values` | `["failure"]` |

### Lifecycle Transition Details

| Transition | `lifecycle:state` | `time:timestamp` meaning | `operation_end_time` meaning |
|---|---|---|---|
| `scheduled` | `assigned` | Queue entry / request time | Predicted end time |
| `start` | `inProgress` | Service start time | Actual end time (for duration calc) |
| `complete` | `success` or `failure` | Service completion time | Same as `time:timestamp` |

### Duration Computation

Per the provided context:
- **Actual processing duration** = `operation_end_time` − `time:timestamp` on `start` transition rows only
- **Complete service time** (queue + processing) = `complete_service_time` on `complete` rows
- **Planned duration** = `planned_operation_time` (target)

---

## 4. Excluded Columns (8 dropped)

| Column | Reason |
|---|---|
| `case:concept:name` | Exact duplicate of `case` |
| `requested_service_url` | HTTP routing metadata; not needed for simulation |
| `parameters` | Contextual routing data; instructions say "use for context only" |
| `SubProcessID` | Internal UUID; sparse (33% non-null) |
| `current_task` | Human-readable description; sparse (33% non-null) |
| `response_status_code` | Redundant with `lifecycle:state` (200↔success, 418/401↔failure) |
| `human_workstation_green_button_pressed` | Sparse operational detail (4.5% non-null) |
| `unsatisfied_condition_description` | Sparse diagnostic text (1.3% non-null) |

---

## 5. Cleaning Summary

- **Rows removed**: 0 (no duplicates, no missing key values)
- **Columns dropped**: 8 (non-simulation-relevant)
- **Columns retained**: 12
- **Data quality**: No missing values in core columns (`time:timestamp`, `operation_end_time`, `lifecycle:transition`, `lifecycle:state`, `event_id`, `case`, `concept:name`, `org:resource`, `process_model_id`, `planned_operation_time`)
- **Outcome distribution**: 374 success (98.7%), 5 failure (1.3%)

---

## 6. Remaining Ambiguities / Notes

1. **`operation_end_time` on `scheduled` rows**: Contains a predicted end time. On `start` rows it contains the actual end time. On `complete` rows it equals `time:timestamp`. Duration must be computed from `start` rows only per instructions.
2. **`complete_service_time` format**: Mixed formats (`0:00:55.856544` vs `0 days 00:00:46.668945`). Parsing requires handling both.
3. **`planned_operation_time` format**: Always `0 days HH:MM:SS` format — consistent but string-typed.
4. **5 failures**: These are activity instances where `lifecycle:state` = `failure` on the `complete` row. They should be handled in simulation (e.g., rework or scrap logic).
5. **Case naming**: Format `WF_XXX_NN` where `XXX` matches `process_model_id` and `NN` is the instance number within that variant.
6. **Activity naming**: Format `/resource_prefix/activity_name` (e.g., `/vgr/pick_up_and_transport`). The prefix maps to resource type (vgr=vehicle guide robot, hbw=high bay warehouse, etc.).
