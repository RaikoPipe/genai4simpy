# Simulation Specification

## Log Schema

### Time Unit
- **Unit**: Seconds (all timestamps converted to seconds from t0 = 2021-06-30T15:24:34.013477+00:00)

### Layout
- **Type**: Lifecycle layout (one row per lifecycle transition)
- **Transitions per instance**: 3 (scheduled → start → complete)
- **Total rows**: 1383 (461 activity instances × 3 transitions)

### Key Columns

| Column | Role | Description |
|--------|------|-------------|
| case | Case ID | Workpiece identifier (e.g., WF_101_13); 38 unique cases |
| concept:name | Activity | Activity type (e.g., /vgr/pick_up_and_transport); 20 unique activities |
| org:resource | Resource | Executing resource (e.g., vgr_1, hbw_2); 15 unique resources |
| process_model_id | Variant | Workflow/product variant (e.g., WF_101); 9 unique variants |
| identifier:id | Instance ID | Unique activity instance identifier (e.g., a_16876) |
| lifecycle:transition | Lifecycle | Transition type: "scheduled", "start", "complete" |
| lifecycle:state | Outcome | State: "assigned" (scheduled), "inProgress" (start), "success"/"failure" (complete) |
| time:timestamp | Transition Time | ISO 8601 timestamp of each lifecycle transition |
| operation_end_time | End Time | Timestamp when operation completed (on complete transitions) |
| planned_operation_time | Planned Duration | Planned service time per activity (format: "0 days HH:MM:SS") |
| complete_service_time | Response Time | Full time from scheduled to complete (includes queueing) |

### Duration Computation

1. **actual_duration** (service time):
   - Computed from **start-transition** events only
   - Formula: `operation_end_time − time:timestamp` where `lifecycle:transition == 'start'`
   - Represents actual processing/service time at the resource

2. **complete_service_time** (response time):
   - Available on complete transitions only
   - Represents full time from scheduled (queue entry) to complete
   - Includes queueing delay + service time

3. **planned_operation_time** (target duration):
   - Predefined planned duration per activity type
   - Parse format "0 days HH:MM:SS" to seconds
   - 22 unique planned durations across 20 activity types

### Data Cleaning Applied

1. **Dropped columns** (9):
   - `event_id` - replaced by `identifier:id` as instance key
   - `SubProcessID` - internal UUID, not simulation-relevant
   - `current_task` - redundant human-readable description
   - `requested_service_url` - internal HTTP routing info
   - `parameters` - detailed activity parameters not needed for simulation
   - `response_status_code` - HTTP status codes
   - `human_workstation_green_button_pressed` - specific to HW activity
   - `unsatisfied_condition_description` - error details for failures
   - `case:concept:name` - duplicate of case column

2. **Preserved**:
   - All 9 failure entries (lifecycle:state == "failure") - reflects real factory behavior
   - No rows dropped (no missing values in key columns)
   - No duplicate rows found

### Lifecycle Mapping

| Transition | State | Timestamp Source | Notes |
|-----------|-------|-----------------|-------|
| scheduled | assigned | time:timestamp | Queue entry / request time |
| start | inProgress | time:timestamp | Service start time |
| complete | success/failure | operation_end_time | Service end time |

### Outcome Mapping
- **Success**: lifecycle:state == "success" (452 instances)
- **Failure**: lifecycle:state == "failure" (9 instances)

## Window

| Property | Value |
|----------|-------|
| t0 | 2021-06-30T15:24:34.013477+00:00 |
| horizon_s | 5943.712523 |
| terminal_activity | /hbw/store |
| first_activity | /hbw/unload |

## Resources

| Resource | Class | Capacity |
|----------|-------|----------|
| dm_2 | dm | 1 |
| hbw_1 | hbw | 1 |
| hbw_2 | hbw | 1 |
| hw_1 | hw | 1 |
| mm_1 | mm | 1 |
| mm_2 | mm | 1 |
| ov_1 | ov | 1 |
| ov_2 | ov | 1 |
| pm_1 | pm | 1 |
| sm_1 | sm | 1 |
| sm_2 | sm | 1 |
| vgr_1 | vgr | 1 |
| vgr_2 | vgr | 1 |
| wt_1 | wt | 1 |
| wt_2 | wt | 1 |

## Variants

### WF_101 (probability: 0.1579, early_exit_probability: 0.667)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/sort | sm_1 | — |
| 11 | /vgr/pick_up_and_transport | vgr_1 | — |
| 12 | /hw/human_review | hw_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

Early exit points: after step 12 `/hw/human_review` (75%), after step 15 `/vgr/pick_up_and_transport` (25%)

### WF_102 (probability: 0.1316, early_exit_probability: 0.6)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /ov/burn | ov_2 | — |
| 4 | /wt/pick_up_and_transport | wt_2 | — |
| 5 | /mm/drill | mm_2 | — |
| 6 | /sm/transport | sm_2 | — |
| 7 | /dm/lower | dm_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_1 | — |
| 9 | /hw/human_review | hw_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 13 | /hbw/store | hbw_1 | — |

Early exit points: after step 0 `/hbw/unload` (33%), after step 8 `/vgr/pick_up_and_transport` (33%), after step 10 `/hw/human_review` (33%)

### WF_103 (probability: 0.1316, early_exit_probability: 1.0 — no complete cases)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_recesses | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |

Early exit points: after step 5 `/ov/burn` (20%), after step 13 `/hw/human_review` (80%)

### WF_104 (probability: 0.1316, early_exit_probability: 0.6)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | ✅ |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/mill | mm_2 | — |
| 7 | /sm/sort | sm_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /wt/pick_up_and_transport | wt_1 | — |
| 11 | /mm/deburr | mm_1 | — |
| 12 | /sm/transport | sm_1 | — |
| 13 | /pm/punch_gill | pm_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hw/human_review | hw_1 | — |
| 16 | /vgr/pick_up_and_transport | vgr_1 | — |
| 17 | /hbw/get_empty_bucket | hbw_1 | — |
| 18 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 19 | /hbw/store | hbw_1 | — |

Early exit points: after step 0 `/hbw/unload` (33%), after step 4 `/ov/burn` (33%), after step 14 `/hw/human_review` (33%)

### WF_105 (probability: 0.1053, early_exit_probability: 0.5)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/deburr | mm_1 | — |
| 8 | /sm/sort | sm_1 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /vgr/pick_up_and_transport | vgr_1 | — |
| 12 | /hbw/get_empty_bucket | hbw_1 | — |
| 13 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 14 | /hbw/store | hbw_1 | — |

Early exit points: after step 8 `/sm/sort` (100%)

### WF_108 (probability: 0.0789, early_exit_probability: 0.333)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | ✅ |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/drill | mm_2 | — |
| 7 | /mm/deburr | mm_2 | — |
| 8 | /sm/sort | sm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_2 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /hbw/get_empty_bucket | hbw_1 | — |
| 13 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

Early exit points: after step 10 `/hw/human_review` (100%)

### WF_109 (probability: 0.1053, early_exit_probability: 1.0 — no complete cases)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_ribbing | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |

Early exit points: after step 13 `/hw/human_review` (100%)

### WF_1106 (probability: 0.1053, early_exit_probability: 0.5)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | ✅ |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/mill | mm_2 | — |
| 7 | /sm/transport | sm_2 | — |
| 8 | /dm/cylindrical_drill | dm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 13 | /vgr/pick_up_and_transport | vgr_1 | — |
| 14 | /hbw/store | hbw_1 | — |

Early exit points: after step 8 `/dm/cylindrical_drill` (50%), after step 10 `/hw/human_review` (50%)

### WF_1107 (probability: 0.0526, early_exit_probability: 0.0)
| Step | Activity | Resource | Concurrent |
|------|----------|----------|------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/transport_from_to | mm_1 | — |
| 8 | /sm/transport | sm_1 | — |
| 9 | /pm/punch_ribbing | pm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /hbw/get_empty_bucket | hbw_1 | — |
| 13 | /vgr/pick_up_and_transport | vgr_1 | ✅ |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

No early exits (all cases complete).

## Arrivals

### Model: Two-Regime Burst Arrivals

Cases arrive in bursts separated by long idle gaps. The arrival process is modelled as:
1. Sample a **gap** from the inter-burst gap distribution
2. Sample a **burst size** from the categorical distribution
3. Generate that many cases, spaced by **intra-burst IAT** samples
4. Repeat

### Overall IAT Statistics (No Gaps Removed)

| Statistic | Value |
|-----------|-------|
| Total cases | 38 |
| Total IATs | 37 |
| Observation span | 5189.38 s |
| Mean IAT | 140.25 s |
| Std deviation | 280.42 s |
| CV | 1.999 |
| Median IAT | 3.19 s |
| Min IAT | 0.56 s |
| Max IAT | 1336.65 s |

### Intra-Burst IAT (Within-Burst)

| Statistic | Value |
|-----------|-------|
| Sample size (n) | 24 |
| Mean | 2.44 s |
| Std deviation | 2.38 s |
| CV | 0.975 |
| Median | 1.44 s |
| Min | 0.56 s |
| Max | 9.87 s |
| Distribution | empirical_quantiles (21 quantile points) |

### Inter-Burst Gap (Between-Burst)

| Statistic | Value |
|-----------|-------|
| Sample size (n) | 13 |
| Mean | 394.67 s |
| Std deviation | 357.47 s |
| CV | 0.906 |
| Median | 294.14 s |
| Min | 32.27 s |
| Max | 1336.65 s |
| Distribution | empirical_quantiles (21 quantile points) |

### Burst Size Distribution

| Statistic | Value |
|-----------|-------|
| Number of bursts | 14 |
| Mean burst size | 2.71 cases |
| Min | 1 case |
| Max | 9 cases |

| Burst Size | Probability |
|------------|-------------|
| 1 | 0.5714 (8/14) |
| 2 | 0.0714 (1/14) |
| 4 | 0.1429 (2/14) |
| 5 | 0.0714 (1/14) |
| 6 | 0.0714 (1/14) |
| 9 | 0.0714 (1/14) |

### Regime Separation

| Metric | Value |
|--------|-------|
| Detection threshold | 17.85 s |
| Log-space separation | 0.882 |
| Gap-to-burst ratio | 161.5× |

### Notes
- All 38 cases included (including 3 failure-only cases) — all are real system inputs.
- No left-censored cases (initial WIP = 0).
- No zero IATs detected.
- Long gaps between bursts are structural features, not outliers.
- Distribution parameters sourced from `extract_inter_arrival_times` tool.

## Control Policies

### Queue Discipline

| Resource Class | Discipline | Evidence |
|---------------|------------|----------|
| hbw | **priority** (case_age/activity_priority) | FIFO agreement: 50% (rejected); case_age: 98.5%; activity_priority: 97% |
| vgr | FIFO | FIFO agreement: 100% |
| dm, hw, mm, ov, pm, sm, wt | FIFO (default) | No material contention |

### hbw Priority Order
1. `/hbw/store` (highest)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest)

### Release Control
- **Rule**: Open (bursty releases)
- **Max WIP**: 9
- **Time-averaged WIP**: 5.91
- **Burst parameters**: 14 bursts, mean burst size 2.7, burst IAT ~2.4s, gap IAT ~395s

### Intra-Case Concurrency
Three concurrent step pairs (next step starts before previous releases resource):
1. `/hbw/store_empty_bucket` || `/ov/burn` (12 occurrences, mean overlap 34.5s)
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport` (11 occurrences, mean overlap 25.3s)
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport` (6 occurrences, mean overlap 31.4s)

### Initial State
- **WIP at start**: 0
- **Cases in progress**: none
- **Excluded from estimation**: none

### Assumptions
1. All resources have capacity 1 (single-server queues).
2. hbw resource class uses priority queue discipline (case_age/activity_priority) with order: /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload.
3. vgr resource class uses FIFO queue discipline.
4. All other resource classes (dm, hw, mm, ov, pm, sm, wt) have no material contention and default to FIFO.
5. Release pattern is open with bursty arrivals: 14 bursts observed, mean burst size 2.7, burst IAT ~2.4s, gap IAT ~394.7s.
6. Intra-case concurrency exists for 3 step pairs: /hbw/store_empty_bucket || /ov/burn, /hbw/store_empty_bucket || /vgr/pick_up_and_transport, /hbw/get_empty_bucket || /vgr/pick_up_and_transport.
7. Early exits (cases stopping mid-process after human_review or other activities) are modelled as probabilistic termination points, not window truncation.
8. WF_103 and WF_109 have no complete cases; their main sequences are the longest observed partial sequences and are marked with early_exit_probability=1.0.
9. Failure events (9 total across 38 cases) are modelled as part of the routing; cases that fail at /hbw/unload or /vgr/pick_up_and_transport exit immediately.
10. The storage sub-process (get_empty_bucket → store) is conditional/optional and appears only in complete cases.
11. No initial WIP at window start; all 38 cases enter through /hbw/unload.
