# Column Mapping Report — Fischertechnik Lab B (Miniature Artificial Pillbug)

## Dataset Summary

| Property | Value |
|---|---|
| Source file | `work_files/eventlog.parquet` |
| Cleaned file | `work_files/eventlog_cleaned.parquet` |
| Rows (raw) | 1 383 |
| Rows (cleaned) | 1 383 |
| Columns (raw) | 20 |
| Columns (cleaned) | 10 |
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time span | ~99 min (t₀ = 2021-06-30 15:24:34 UTC) |
| Success rate | 452 / 461 = 98.0 % |
| Failures | 9 (response_status_code 418 or 401) |

## Log Layout

**Lifecycle layout** — each activity instance produces up to 3 rows:

| lifecycle:transition | lifecycle:state | Meaning |
|---|---|---|
| `scheduled` | `assigned` | Activity request queued at resource (enabled time) |
| `start` | `inProgress` | Service begins on resource |
| `complete` | `success` / `failure` | Service ends; outcome recorded |

Rows for one activity instance are linked by `identifier:id`.

## Column Mapping Table

| Column | Business Meaning | Simulation Role | Sim-Relevant |
|---|---|---|---|
| `case` | Workpiece / order identifier (e.g. `WF_101_13`) | Case ID | ✅ |
| `concept:name` | Activity name (e.g. `/vgr/pick_up_and_transport`) | Activity | ✅ |
| `org:resource` | Executing machine (e.g. `vgr_1`, `hbw_2`) | Resource | ✅ |
| `time:timestamp` | Event timestamp (ISO 8601) | Lifecycle timestamp | ✅ |
| `operation_end_time` | Service completion timestamp | End timestamp | ✅ |
| `lifecycle:transition` | `scheduled` / `start` / `complete` | Lifecycle column | ✅ |
| `identifier:id` | Activity instance identifier (e.g. `a_13068`) | Instance link | ✅ |
| `lifecycle:state` | `assigned` / `inProgress` / `success` / `failure` | Outcome column | ✅ |
| `process_model_id` | Product variant / workflow model (e.g. `WF_101`) | Variant | ✅ |
| `planned_operation_time` | Nominal planned duration (e.g. `0 days 00:00:47`) | Reference duration | ✅ |

## Excluded Columns

| Column | Reason |
|---|---|
| `requested_service_url` | Redundant; encodes activity + resource + parameters already captured |
| `parameters` | Sparse JSON; not needed for simulation |
| `SubProcessID` | UUID sub-process identifier; not used for simulation |
| `current_task` | Human-readable task description; redundant with `concept:name` |
| `human_workstation_green_button_pressed` | Sparse binary flag (only 87 non-null); not simulation-relevant |
| `unsatisfied_condition_description` | Failure detail text; only populated on failures |
| `response_status_code` | HTTP status (200/401/418); outcome already in `lifecycle:state` |
| `complete_service_time` | Derived metric (scheduled→complete); not a raw event attribute |
| `event_id` | Sequential event counter; not a simulation key |
| `case:concept:name` | Duplicate of `case` column |

## Cleaning Summary

- **Columns dropped**: 10 (non-simulation-relevant)
- **Rows dropped**: 0 (no missing values in key columns)
- **Duplicates**: 0

## Remaining Ambiguities

- None identified. The lifecycle layout is clean: 461 instances × 3 transitions = 1 383 rows, with no missing transitions.
