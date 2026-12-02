# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 37 |
| Complete cases | 13 |
| Incomplete (interior) cases | 24 |

## 2. Censoring

- **Right-censored**: 0 cases
- **Left-censored**: 0 cases
- **Initial WIP at window start**: 0
- **Incomplete interior cases**: 24 cases end inside the window without reaching `/hbw/store`. These are **early exits** (scrap/abandonment), not window truncation. Routing and variant-mix estimates use complete cases only.

## 3. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `dm_2` | dm | 1 | Drilling machine (shop floor 2) |
| `hbw_1` | hbw | 1 | Handling robot (shop floor 1) |
| `hbw_2` | hbw | 1 | Handling robot (shop floor 2) |
| `hw_1` | hw | 1 | Human workstation (shop floor 1) |
| `mm_1` | mm | 1 | Milling machine (shop floor 1) |
| `mm_2` | mm | 1 | Milling machine (shop floor 2) |
| `ov_1` | ov | 1 | Oven (shop floor 1) |
| `ov_2` | ov | 1 | Oven (shop floor 2) |
| `pm_1` | pm | 1 | Punch machine (shop floor 1) |
| `sm_1` | sm | 1 | Sorting machine (shop floor 1) |
| `sm_2` | sm | 1 | Sorting machine (shop floor 2) |
| `vgr_1` | vgr | 1 | Vertical gripper robot (shop floor 1) |
| `vgr_2` | vgr | 1 | Vertical gripper robot (shop floor 2) |
| `wt_1` | wt | 1 | Work transport (shop floor 1) |
| `wt_2` | wt | 1 | Work transport (shop floor 2) |

### Shop Floor Pattern

Resources with suffix `_1` belong to shop floor 1, `_2` to shop floor 2. Variants tend to route through one shop floor for processing (e.g., WF_101/WF_103/WF_109 use floor 1 for processing; WF_102/WF_108/WF_1106 use floor 2). All variants start at `hbw_2` (unload) and end at `hbw_1` (store).

## 4. Variants and Routing

9 product variants discovered. Variant mix is based on all 37 released cases.

| Variant | Probability | Cases | Completed | Early Exit Prob. | Main Sequence Length |
|---|---|---|---|---|---|
| WF_101 | 0.108 | 4 | 2 | 0.50 | 16 steps |
| WF_102 | 0.135 | 5 | 2 | 0.60 | 14 steps |
| WF_103 | 0.135 | 5 | 2 | 0.60 | 17 steps |
| WF_104 | 0.081 | 3 | 0 | 1.00 | 23 steps (partial) |
| WF_105 | 0.108 | 4 | 2 | 0.50 | 14 steps |
| WF_108 | 0.081 | 3 | 1 | 0.667 | 15 steps |
| WF_109 | 0.081 | 3 | 2 | 0.333 | 17 steps |
| WF_1106 | 0.162 | 6 | 1 | 0.833 | 14 steps |
| WF_1107 | 0.108 | 4 | 1 | 0.75 | 14 steps |

### Common Routing Structure

All variants share a common pattern:
1. **Start**: `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing**: Variant-specific machining/heat-treatment steps (burn, temper, mill, deburr, drill, punch, sort, transport)
3. **End**: `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

### Variant-Specific Processing Steps

| Variant | Key Processing Activities |
|---|---|
| WF_101 | burn → temper → mill → deburr → sort |
| WF_102 | burn → drill → lower |
| WF_103 | burn → temper → mill → deburr → punch_recesses |
| WF_104 | burn → sort → deburr → punch_gill → burn → mill → sort (longest, no complete cases) |
| WF_105 | burn → deburr → sort |
| WF_108 | burn → drill → deburr → sort |
| WF_109 | burn → temper → mill → deburr → punch_ribbing |
| WF_1106 | burn → transport_from_to → transport → drill |
| WF_1107 | burn → transport_from_to → transport → punch_gill |

### Early Exits

Early exits are very common — 24 of 37 cases (64.9%) stop mid-process. These are real process terminations (scrap, rejection, or abandonment), not data truncation.

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_101 | 50% | After `/hbw/unload` (failure) |
| WF_102 | 60% | After `/vgr/pick_up_and_transport` (67%), after `/mm/drill` (33%) |
| WF_103 | 60% | After `/hw/human_review` (33%), after `/vgr/pick_up_and_transport` (67%) |
| WF_104 | 100% | After `/vgr/pick_up_and_transport` (33%), after `/sm/sort` (67%) |
| WF_105 | 50% | After `/sm/sort` (100%) |
| WF_108 | 66.7% | After `/vgr/pick_up_and_transport` (50%), after `/sm/sort` (50%) |
| WF_109 | 33.3% | After `/mm/deburr` (100%) |
| WF_1106 | 83.3% | After `/dm/drill` (60%), after `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | After `/hbw/unload` (33%), after `/vgr/pick_up_and_transport` (33%), after `/pm/punch_gill` (33%) |

## 5. Queue Disciplines

### hbw (Handling Robots) — **Priority Queue**

- **FIFO agreement**: 50.8% (rejected over 65 decision points)
- **Best rule**: `case_age` (100% agreement), equivalent to `activity_priority`
- **Priority order**: `/hbw/store_empty_bucket` > `/hbw/unload`
- **Overtaking**: 122 instances of `store_empty_bucket` overtaking `unload`
- **Waiting decomposition**: 26.1% prioritization (overtaking), 23.5% contention, 50.5% extraneous

Model with `simpy.PriorityResource` for the `hbw` resource class, giving priority to `/hbw/store_empty_bucket` over `/hbw/unload`.

### vgr (Vertical Gripper Robots) — **FIFO**

- **FIFO agreement**: 100% (15 decision points)
- No overtaking detected
- **Waiting decomposition**: 52.9% contention, 0% prioritization, 47.1% extraneous

Model with standard FIFO queue.

### Other Resource Classes

No contention or overtaking detected at dm, hw, mm, ov, pm, sm, or wt resources. All waiting at these resources is extraneous (hand-off/transport delays).

## 6. Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| hbw | 98 | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 104 | 19.4 | 52.9% | 0% | 47.1% |
| mm | 41 | 4.8 | 0% | 0% | 100% |
| ov | 40 | 5.0 | 0% | 0% | 100% |
| wt | 29 | 6.5 | 0% | 0% | 100% |
| sm | 32 | 2.5 | 0% | 0% | 100% |
| dm | 10 | 3.0 | 0% | 0% | 100% |
| hw | 17 | 3.1 | 0% | 0% | 100% |
| pm | 8 | 3.2 | 0% | 0% | 100% |

**Overall**: mean wait 53.3 s, p90 wait 61.9 s. 52% of all waiting is extraneous (not caused by resource contention).

Key insight: `hbw/unload` has the highest mean wait (465.1 s, p90 832.1 s) due to the priority queue giving precedence to `store_empty_bucket` requests.

## 7. Release Control

- **Verdict**: Open (bursty releases)
- **Max WIP**: 9
- **Time-averaged WIP**: 6.07
- **WIP at release**: mean 5.03, median 5.0, range 0–8
- **Release pattern**: Two-regime (bursts + gaps)
  - **Burst IAT**: mean 1.97 s (within bursts)
  - **Gap IAT**: mean 418.8 s (between bursts)
  - **Burst size**: mean 3.08 (range 1–9)
  - **Number of bursts**: 12
- **Completion-triggered**: 10.8% of releases within 5 s of a completion (3.3× lift over chance), but not dominant enough to classify as completion-triggered

Model as an open arrival stream with bursty pattern: arrivals come in bursts of ~3 cases spaced ~2 s apart, with gaps of ~419 s between bursts.

## 8. Intra-Case Concurrency

81.1% of cases exhibit at least one pair of overlapping steps. Mean 1.05 overlapping steps per case (1.46 for completed cases).

### Overlapping Pairs

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

These overlaps are physically plausible: the next resource is requested while the previous activity is still running (pipelined hand-off). Model these pairs as concurrent steps (`concurrent_with_previous: true`).

## 9. Failure Handling

5 out of 379 activity instances (1.3%) failed:
- 3 failures with status code 418 (precondition not met)
- 2 failures with status code 401 (not authorised)

Failed instances are retried as new activity instances of the same case. Early exits at `/hbw/unload` (failure) are observed in WF_101 and WF_1107.

## 10. Summary of Control Logic

| Aspect | Finding | Evidence |
|---|---|---|
| Queue discipline (hbw) | Priority: store_empty_bucket > unload | FIFO agreement 50.8%, case_age 100% |
| Queue discipline (vgr) | FIFO | FIFO agreement 100% |
| Queue discipline (others) | FIFO (no contention) | 0% prioritization share |
| Release control | Open, bursty (12 bursts, mean size 3.08) | Two-regime IAT, no WIP cap |
| Intra-case concurrency | 4 overlapping pairs | 81.1% cases with overlap |
| Early exits | 64.9% of cases exit mid-process | 24 interior incomplete cases |
| Censoring | None (no edge truncation) | 0 right/left censored |
