# Topology Report — Fischertechnik Lab B

## 1. Simulation Window

| Parameter | Value |
|---|---|
| T0 | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5943.7 s (~99 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 38 |
| Complete cases | 14 |
| Incomplete (early exit) | 24 |
| Initial WIP | 0 |

## 2. Resources

15 concrete resources across 9 resource classes, split between two shop floors:

| Resource | Class | Shop Floor | Capacity |
|---|---|---|---|
| `hbw_1` | hbw | 1 | 1 |
| `hbw_2` | hbw | 2 | 1 |
| `vgr_1` | vgr | 1 | 1 |
| `vgr_2` | vgr | 2 | 1 |
| `mm_1` | mm | 1 | 1 |
| `mm_2` | mm | 2 | 1 |
| `ov_1` | ov | 1 | 1 |
| `ov_2` | ov | 2 | 1 |
| `sm_1` | sm | 1 | 1 |
| `sm_2` | sm | 2 | 1 |
| `wt_1` | wt | 1 | 1 |
| `wt_2` | wt | 2 | 1 |
| `pm_1` | pm | 1 | 1 |
| `dm_2` | dm | 2 | 1 |
| `hw_1` | hw | 1 | 1 |

**Resource class glossary:**
- `hbw` = Handling Bucket Workstation
- `vgr` = Vertical Gantry Robot
- `mm` = Machining Module (mill/drill/deburr)
- `ov` = Oven (burn/temper)
- `sm` = Sorting Module (sort/transport)
- `wt` = Water Tank (pick_up_and_transport)
- `pm` = Punching Module (punch_gill/punch_recesses/punch_ribbing)
- `dm` = Drilling Module (lower/cylindrical_drill)
- `hw` = Human Workstation (human_review)

## 3. Product Variants and Routings

9 variants observed. All start with `/hbw/unload` and (when complete) end with `/hbw/store`.

### 3.1 Variant Summary

| Variant | Cases | Share | Completed | Early Exit Prob. | Main Sequence Length |
|---|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% | 16 steps |
| WF_102 | 5 | 13.2% | 2 | 60.0% | 13 steps |
| WF_103 | 5 | 13.2% | 0 | 100% | 13 steps (partial) |
| WF_104 | 5 | 13.2% | 2 | 60.0% | 19 steps |
| WF_105 | 4 | 10.5% | 2 | 50.0% | 14 steps |
| WF_108 | 3 | 7.9% | 2 | 33.3% | 15 steps |
| WF_109 | 4 | 10.5% | 0 | 100% | 13 steps (partial) |
| WF_1106 | 4 | 10.5% | 2 | 50.0% | 14 steps |
| WF_1107 | 2 | 5.3% | 2 | 0% | 15 steps |

### 3.2 Routing Details

**WF_101** (16 steps, 100% main sequence):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → vgr_1:pick_up → ov_1:burn → ov_1:temper
→ wt_1:pick_up → mm_1:mill → mm_1:deburr → sm_1:sort → vgr_1:pick_up → hw_1:human_review
→ hbw_1:get_empty_bucket → vgr_1:pick_up → vgr_1:pick_up → hbw_1:store
```
Early exits: after `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%).

**WF_102** (13 steps main, 14 steps alternate):
```
hbw_2:unload → vgr_2:pick_up → ov_2:burn → wt_2:pick_up → mm_2:drill → sm_2:transport
→ dm_2:lower → vgr_1:pick_up → hw_1:human_review → vgr_1:pick_up → hbw_1:get_empty_bucket
→ vgr_1:pick_up → hbw_1:store
```
Alternate: includes `/hbw/store_empty_bucket` after first vgr transport.
Early exits: after `/hbw/unload` (33%), `/vgr/pick_up_and_transport` failure (33%), `/hw/human_review` (33%).

**WF_103** (13 steps, no complete cases — longest partial):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → vgr_1:pick_up → ov_1:burn → ov_1:temper
→ wt_1:pick_up → mm_1:mill → mm_1:deburr → sm_1:transport → pm_1:punch_recesses
→ vgr_1:pick_up → hw_1:human_review
```
Early exits: after `/ov/burn` (20%), `/hw/human_review` (80%).

**WF_104** (19 steps main, 18 steps alternate):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → ov_2:burn → wt_2:pick_up → mm_2:mill
→ sm_2:sort → vgr_2:pick_up → vgr_1:pick_up → wt_1:pick_up → mm_1:deburr → sm_1:transport
→ pm_1:punch_gill → vgr_1:pick_up → hw_1:human_review → vgr_1:pick_up → hbw_1:get_empty_bucket
→ vgr_1:pick_up → hbw_1:store
```
Alternate: omits `/hbw/store_empty_bucket` after first vgr transport.
Early exits: after `/hbw/unload` (33%), `/ov/burn` (33%), `/hw/human_review` (33%).

**WF_105** (14 steps main, 14 steps alternate):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → vgr_1:pick_up → ov_1:burn
→ wt_1:pick_up → mm_1:deburr → sm_1:sort → vgr_1:pick_up → hw_1:human_review
→ vgr_1:pick_up → hbw_1:get_empty_bucket → vgr_1:pick_up → hbw_1:store
```
Alternate: different vgr transport ordering near the end.
Early exits: after `/sm/sort` (100% of early exits).

**WF_108** (15 steps, 100% main sequence):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → ov_2:burn → wt_2:pick_up → mm_2:drill
→ mm_2:deburr → sm_2:sort → vgr_2:pick_up → vgr_1:pick_up → hw_1:human_review
→ hbw_1:get_empty_bucket → vgr_1:pick_up → vgr_1:pick_up → hbw_1:store
```
Early exits: after `/hw/human_review` (100% of early exits).

**WF_109** (13 steps, no complete cases — longest partial):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → vgr_1:pick_up → ov_1:burn → ov_1:temper
→ wt_1:pick_up → mm_1:mill → mm_1:deburr → sm_1:transport → pm_1:punch_ribbing
→ vgr_1:pick_up → hw_1:human_review
```
Early exits: after `/hw/human_review` (100%).

**WF_1106** (14 steps main, 14 steps alternate):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → ov_2:burn → wt_2:pick_up → mm_2:mill
→ sm_2:transport → dm_2:cylindrical_drill → vgr_1:pick_up → hw_1:human_review
→ hbw_1:get_empty_bucket → vgr_1:pick_up → vgr_1:pick_up → hbw_1:store
```
Alternate: uses `/mm/transport_from_to` instead of `/mm/mill`.
Early exits: after `/dm/cylindrical_drill` (50%), `/hw/human_review` (50%).

**WF_1107** (15 steps main, 15 steps alternate):
```
hbw_2:unload → vgr_2:pick_up → hbw_2:store_empty_bucket → vgr_1:pick_up → ov_1:burn
→ wt_1:pick_up → mm_1:transport_from_to → sm_1:transport → pm_1:punch_ribbing
→ vgr_1:pick_up → hw_1:human_review → hbw_1:get_empty_bucket → vgr_1:pick_up → vgr_1:pick_up → hbw_1:store
```
Alternate: uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`.
No early exits observed.

### 3.3 Routing Patterns

- **Two-zone flow**: All variants start on **shop floor 2** (hbw_2, vgr_2, then processing on mm_2/ov_2/sm_2/wt_2/dm_2) and transition to **shop floor 1** (vgr_1, mm_1, ov_1, sm_1, pm_1, wt_1, hw_1, hbw_1) for finishing.
- **Common prefix**: `/hbw/unload` → `/vgr/pick_up_and_transport` → (optional `/hbw/store_empty_bucket`) → processing.
- **Common suffix**: `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.
- **Processing diversity**: Variants differ in the middle processing steps (burn, temper, mill, drill, deburr, sort, punch variants).

## 4. Censoring Analysis

| Metric | Value |
|---|---|
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Incomplete interior cases | 24 |
| Complete cases | 14 |
| Initial WIP | 0 |

No cases overlap the observation window edges. All 24 incomplete cases end well inside the window without reaching `/hbw/store`. These are classified as **early exits** (scrap/abandonment), not window truncation.

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| `hbw` | **Priority** (activity-based) | FIFO rejected (50% agreement). Best rule: `case_age` (98.5%). Priority order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload`. 66 decision points. |
| `vgr` | **FIFO** | 100% FIFO agreement over 21 decision points. |
| All others | FIFO (default) | No contention observed (0% contention share). |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| `hbw` | 144.8 | 27.5% | 28.3% | 44.2% |
| `vgr` | 23.0 | 49.5% | 0% | 50.5% |
| `mm` | 4.9 | 0% | 0% | 100% |
| `ov` | 5.0 | 0% | 0% | 100% |
| `sm` | 2.3 | 0% | 0% | 100% |
| `wt` | 4.7 | 0% | 0% | 100% |
| `dm` | 2.3 | 0% | 0% | 100% |
| `hw` | 2.9 | 0% | 0% | 100% |
| `pm` | 1.9 | 0% | 0% | 100% |

**Key findings:**
- `hbw` is the main bottleneck: mean wait 144.8s, with significant contention (27.5%) and prioritization (28.3%).
- `vgr` shows moderate contention (49.5%) but also 50.5% extraneous waiting (hand-off delays).
- All other resources have 0% contention — waiting is entirely due to hand-off/transport delays.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 38 |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| Release pattern | 14 bursts, mean burst size 2.7 |
| Mean gap IAT | 394.7 s |
| Mean burst IAT | 2.4 s |
| Completion-triggered share (within 30s) | 23.7% (lift 1.39 over chance) |

Releases come in bursts (2–9 cases per burst) separated by long gaps (mean 395s). No strict WIP cap or completion-triggered release policy detected.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top 5 overlapping activity pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

The next step is requested before the previous one releases its resource. This is physically plausible: the system pre-schedules downstream resources while upstream processing is still running.

## 6. Early Exits

24 of 38 cases (63.2%) exit before reaching `/hbw/store`. Early exits occur after successful completion of a step (not due to failures). The most common early exit point is `/hw/human_review` (quality gate rejection).

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_101 | 66.7% | `/hw/human_review` (75%), `/vgr/pick_up_and_transport` (25%) |
| WF_102 | 60.0% | `/hbw/unload` (33%), `/vgr/pick_up_and_transport` (33%), `/hw/human_review` (33%) |
| WF_103 | 100% | `/ov/burn` (20%), `/hw/human_review` (80%) |
| WF_104 | 60.0% | `/hbw/unload` (33%), `/ov/burn` (33%), `/hw/human_review` (33%) |
| WF_105 | 50.0% | `/sm/sort` (100%) |
| WF_108 | 33.3% | `/hw/human_review` (100%) |
| WF_109 | 100% | `/hw/human_review` (100%) |
| WF_1106 | 50.0% | `/dm/cylindrical_drill` (50%), `/hw/human_review` (50%) |
| WF_1107 | 0% | — |

## 7. Failed Attempts

9 activity instances failed (response_status_code 418 or 401). These are modeled as retries within the same case, not as early exits.

| Status Code | Meaning | Count |
|---|---|---|
| 418 | Precondition not met | 7 |
| 401 | Not authorised | 2 |

## 8. Spec Sections Written

- `window`: T0, horizon, first/terminal activities
- `resources`: 15 resources, 9 classes, capacity 1 each
- `variants`: 9 variants with full routing, resource assignments, early exits, concurrency flags
- `control_policies`: hbw priority queue, vgr FIFO, bursty open release, 5 concurrent pairs
- `initial_state`: 0 WIP at start
- `assumptions`: 13 documented modeling assumptions

## 9. Deviations from Evidence

None. The spec matches all discovery tool findings exactly (verified by `check_spec_against_evidence`).
