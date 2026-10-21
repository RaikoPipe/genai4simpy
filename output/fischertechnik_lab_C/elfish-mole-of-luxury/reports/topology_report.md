# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source | `eventlog.parquet` (cleaned) |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Time window | 2021-07-01 18:48:23 → 20:19:24 UTC |
| Duration | 5,461.5 s (~91 min) |
| Success rate | 374 / 379 (98.7%) |

## 2. Censoring & Window Edges

| Metric | Value |
|---|---|
| Complete cases | 13 / 37 (35.1%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |

**Key finding:** No cases overlap the window boundaries. All 24 incomplete cases are **early exits** (scrap/abandonment) well inside the observation window, not truncation artifacts. Routing and variant-mix estimates use the 13 complete cases only.

## 3. Resource Topology

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Horizontal banding workbench (store side) |
| `hbw_2` | hbw | 1 | Horizontal banding workbench (unload side) |
| `vgr_1` | vgr | 1 | Vertical gantry robot (inbound) |
| `vgr_2` | vgr | 1 | Vertical gantry robot (outbound) |
| `ov_1` | ov | 1 | Oven (line 1) |
| `ov_2` | ov | 1 | Oven (line 2) |
| `mm_1` | mm | 1 | Milling machine (line 1) |
| `mm_2` | mm | 1 | Milling machine (line 2) |
| `sm_1` | sm | 1 | Sorting machine (line 1) |
| `sm_2` | sm | 1 | Sorting machine (line 2) |
| `wt_1` | wt | 1 | Work transport (line 1) |
| `wt_2` | wt | 1 | Work transport (line 2) |
| `dm_2` | dm | 1 | Drilling machine |
| `pm_1` | pm | 1 | Punching machine |
| `hw_1` | hw | 1 | Human workstation |

**Resource-class usage:**
- `hbw` (2 units): highest contention; 98 activity instances, mean wait 177.9 s
- `vgr` (2 units): 104 instances, mean wait 19.4 s, 53% contention
- `mm` (2 units): 41 instances, mean wait 4.8 s
- `ov` (2 units): 40 instances, mean wait 5.0 s
- `sm` (2 units): 32 instances, mean wait 2.5 s
- `wt` (2 units): 29 instances, mean wait 6.5 s
- `dm` (1 unit): 10 instances, mean wait 3.0 s
- `hw` (1 unit): 17 instances, mean wait 3.1 s
- `pm` (1 unit): 8 instances, mean wait 3.2 s

## 4. Variant Routing

### 4.1 Variant Mix (all cases)

| Variant | Cases | Share | Completed | Early-exit prob. |
|---|---|---|---|---|
| WF_1106 | 6 | 16.2% | 1 | 83.3% |
| WF_102 | 5 | 13.5% | 2 | 60.0% |
| WF_103 | 5 | 13.5% | 2 | 60.0% |
| WF_101 | 4 | 10.8% | 2 | 50.0% |
| WF_105 | 4 | 10.8% | 2 | 50.0% |
| WF_1107 | 4 | 10.8% | 1 | 75.0% |
| WF_104 | 3 | 8.1% | 0 | 100% |
| WF_108 | 3 | 8.1% | 1 | 66.7% |
| WF_109 | 3 | 8.1% | 2 | 33.3% |

### 4.2 Main Sequences (from complete cases)

**WF_101** (16 steps, line 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_102** (14 steps, line 2):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_103** (17 steps, line 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_104** (23 steps, mixed lines):
No complete cases. Main sequence is the longest observed partial path. Includes repeated `/ov/burn` and `/sm/sort` cycles.

**WF_105** (14 steps, line 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_108** (15 steps, line 2):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_109** (17 steps, line 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_1106** (14 steps, line 2):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /dm/drill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_1107** (14 steps, line 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /mm/transport_from_to → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

### 4.3 Common Structure

All variants share a common backbone:
1. **Entry**: `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing**: variant-specific machining (burn, temper, mill, deburr, drill, punch, sort, transport)
3. **Exit**: `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

Two production lines are visible:
- **Line 1** (resources `_1`): WF_101, WF_103, WF_105, WF_109, WF_1107
- **Line 2** (resources `_2`): WF_102, WF_108, WF_1106
- **Mixed**: WF_104 uses both lines

### 4.4 Early Exits

| Variant | Early-exit prob. | Exit points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport`, `/mm/drill` |
| WF_103 | 60% | `/hw/human_review`, `/vgr/pick_up_and_transport` |
| WF_104 | 100% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_105 | 50% | `/sm/sort` |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_109 | 33.3% | `/mm/deburr` |
| WF_1106 | 83.3% | `/dm/drill`, `/dm/cylindrical_drill` |
| WF_1107 | 75% | `/hbw/unload`, `/pm/punch_gill`, `/vgr/pick_up_and_transport` |

## 5. Control Logic

### 5.1 Queue Discipline

| Resource class | Best rule | Agreement | FIFO agreement | FIFO rejected? |
|---|---|---|---|---|
| **hbw** | case_age (= activity_priority) | 100% | 50.8% | **Yes** |
| **vgr** | FIFO | 100% | 100% | No |

**hbw priority order:** `/hbw/store_empty_bucket` > `/hbw/unload`

At hbw, `/hbw/store_empty_bucket` overtakes `/hbw/unload` in 122 out of 122 mixed-activity decision points. This means empty buckets are stored before new workpieces are unloaded — a physically sensible priority (clear the workbench first).

### 5.2 Waiting Time Decomposition

| Resource class | Mean wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0% | 47.1% |
| mm | 4.8 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |
| wt | 6.5 | 0% | 0% | 100% |
| dm | 3.0 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |

**Key findings:**
- **hbw**: 26% of waiting is due to prioritization (later-enabled steps overtaking), confirming non-FIFO discipline. 50% is extraneous (resource idle while case waits — hand-off/transport delay).
- **vgr**: 53% contention (resource busy), 47% extraneous. FIFO-consistent.
- All other resources: 100% extraneous waiting — delays are caused by upstream hand-offs, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean ± std) | 5.03 ± 1.91 |
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst IAT (mean) | 1.97 s |
| Gap IAT (mean) | 418.83 s |
| Completion-triggered (within 5s) | 10.8% (lift 3.3× over chance) |

Releases come in bursts of ~3 cases spaced ~2 s apart, with long gaps (~419 s) between bursts. While 10.8% of releases occur within 5 s of a completion (3.3× over chance), the overall pattern is best described as bursty open release rather than completion-triggered.

### 5.4 Intra-Case Concurrency

| Overlapping pair | Count | Mean overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 22.3 |

81.1% of cases exhibit at least one overlapping step pair. The most common overlap is between storing the empty bucket and the next processing step (burn or transport), averaging ~30 s overlap. This means the next step is requested before the previous one fully releases its resource — a pipelining pattern.

**Modelled concurrent pairs:**
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`
4. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`

## 6. Summary of Spec Sections Written

| Section | Status |
|---|---|
| `window` | Written: t0, horizon, terminal/first activities |
| `resources` | Written: 15 resources, 9 classes, capacity 1 each |
| `variants` | Written: 9 variants with probabilities, step sequences, resource assignments, early exits, concurrency flags |
| `control_policies` | Written: hbw priority queue, vgr FIFO, bursty open release, 4 concurrent pairs |
| `initial_state` | Written: 0 WIP at start, no excluded cases |
| `assumptions` | Written: 9 modelling assumptions |

## 7. Deviations from Evidence

None. `check_spec_against_evidence` returned zero deviations. All spec parameters are derived directly from tool evidence.
