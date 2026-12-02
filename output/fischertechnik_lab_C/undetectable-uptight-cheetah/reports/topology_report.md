# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Metric | Value |
|---|---|
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Activities | 21 |
| Resources | 15 |
| Product variants | 9 |
| Time span | 2021-07-01 18:48:23 → 20:19:24 (~5,462 s) |
| Success rate | 374 / 379 (98.7 %) |
| Complete cases | 13 / 37 (35.1 %) |

## 2. Observation Window

| Parameter | Value |
|---|---|
| Window start (t0) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Initial WIP | 0 |

## 3. Censoring Analysis

No cases overlap the observation window edges. All 37 cases start within the window.

**24 incomplete interior cases** end without reaching `/hbw/store`:
- **2 cases** (WF_101_26, WF_101_28): fail at `/hbw/unload` (failure state) — real scrap at entry
- **22 cases**: end at various intermediate activities with success states — legitimate early exits (scrap/abandonment at quality gates or process completion for simpler variants)

These early exits are modeled as real process terminations, not missing data.

## 4. Resources

### 4.1 Resource Inventory

| Resource | Class | Capacity | Track | Role |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | Shop-floor 1 | Get empty bucket, store finished parts |
| `hbw_2` | hbw | 1 | Shop-floor 2 | Unload raw material, store empty bucket |
| `vgr_1` | vgr | 1 | Track 1 | Pick up and transport (shop-floor 1 side) |
| `vgr_2` | vgr | 1 | Track 2 | Pick up and transport (shop-floor 2 side) |
| `ov_1` | ov | 1 | Track 1 | Burn, temper |
| `ov_2` | ov | 1 | Track 2 | Burn |
| `mm_1` | mm | 1 | Track 1 | Mill, deburr, transport_from_to |
| `mm_2` | mm | 1 | Track 2 | Mill, deburr, drill, transport_from_to |
| `wt_1` | wt | 1 | Track 1 | Pick up and transport |
| `wt_2` | wt | 1 | Track 2 | Pick up and transport |
| `sm_1` | sm | 1 | Track 1 | Sort, transport |
| `sm_2` | sm | 1 | Track 2 | Sort, transport |
| `hw_1` | hw | 1 | Shared | Human review (shop-floor 1) |
| `pm_1` | pm | 1 | Shared | Punch (gill, ribbing, recesses; shop-floor 1) |
| `dm_2` | dm | 1 | Track 2 | Drill, lower, cylindrical_drill (shop-floor 2) |

### 4.2 Two-Track Architecture

The system has two parallel production tracks:
- **Track 1**: `ov_1` / `mm_1` / `wt_1` / `sm_1` (shop-floor 1)
- **Track 2**: `ov_2` / `mm_2` / `wt_2` / `sm_2` (shop-floor 2)

**Shared resources**: `hw_1` (human review) and `pm_1` (punching) are shop-floor 1 only. `dm_2` is shop-floor 2 only.

**Exchange point**: Workpieces move between tracks via `vgr` robots. `vgr_2` serves Track 2 operations; `vgr_1` serves Track 1 and the post-processing path to human review and storage.

## 5. Variant Routing

### 5.1 Variant Mix (All Cases)

| Variant | Cases | Share | Completed | Early Exit Rate |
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

### 5.2 Routing Sequences (Complete Cases)

**WF_101** (16 steps, Track 1):
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_102** (14 steps, Track 2):
`unload → vgr → store_empty_bucket → burn → wt → drill → sm_transport → dm_lower → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_103** (17 steps, Track 1):
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_recesses → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_104** (23 steps, Track 2 → rework loop):
`unload → vgr → store_empty_bucket → burn → wt → sort → vgr → vgr → wt → deburr → sm_transport → punch_gill → vgr → human_review → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr`
*Note: No complete cases. Models a quality rework loop where failed human review triggers reprocessing.*

**WF_105** (14 steps, Track 1):
`unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store`

**WF_108** (15 steps, Track 2):
`unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store`

**WF_109** (17 steps, Track 1):
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_1106** (14 steps, Track 2):
`unload → vgr → store_empty_bucket → burn → wt → mm_transport → sm_transport → dm_drill → vgr → human_review → vgr → get_empty_bucket → vgr → store`
*Note: Conditional routing — incomplete cases show variability in mm preprocessing (deburr/drill/mill/transport_from_to) and dm drilling (drill vs cylindrical_drill).*

**WF_1107** (14 steps, Track 1):
`unload → vgr → store_empty_bucket → vgr → burn → mm_transport → sm_transport → punch_gill → vgr → human_review → get_empty_bucket → vgr → vgr → store`

### 5.3 Early Exit Points

| Variant | Early Exit Probability | Exit Points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (67%), `/mm/drill` (33%) |
| WF_103 | 60% | `/hw/human_review` (33%), `/vgr/pick_up_and_transport` (33%) |
| WF_104 | 100% | `/vgr/pick_up_and_transport` (33%), `/sm/sort` (33%), rework loop (33%) |
| WF_105 | 50% | `/sm/sort` (100%) |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport` (50%), `/sm/sort` (50%) |
| WF_109 | 33.3% | `/mm/deburr` (100%) |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/pm/punch_gill` (33%), `/vgr/pick_up_and_transport` (33%), `/hbw/unload` (33%) |

## 6. Control Logic

### 6.1 Queue Discipline

| Resource Class | Discipline | Evidence |
|---|---|---|
| `hbw` | **Priority** | FIFO agreement: 50.8% (rejected). Best rule: `case_age` (100%). Priority order: `/hbw/store_empty_bucket` > `/hbw/unload` |
| `vgr` | **FIFO** | FIFO agreement: 100% over 15 decisions |
| All others | FIFO (default) | No contention observed (0% contention share) |

**hbw priority explanation**: `store_empty_bucket` operations (122 overtakes) consistently jump ahead of `unload` operations. This reflects the physical constraint that empty buckets must be stored before new raw material can be unloaded.

### 6.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| `hbw` | 177.9 | 23.5% | 26.1% | 50.5% |
| `vgr` | 19.4 | 52.9% | 0% | 47.1% |
| `ov` | 5.0 | 0% | 0% | 100% |
| `mm` | 4.8 | 0% | 0% | 100% |
| `wt` | 6.5 | 0% | 0% | 100% |
| `sm` | 2.5 | 0% | 0% | 100% |
| `dm` | 3.0 | 0% | 0% | 100% |
| `hw` | 3.1 | 0% | 0% | 100% |
| `pm` | 3.2 | 0% | 0% | 100% |

**Key findings**:
- `hbw` is the main bottleneck: 177.9s mean wait, with 26% caused by prioritization (non-FIFO overtaking) and 50% extraneous (resource idle while case waits — hand-off/transport delays)
- `vgr` has moderate contention (53%) but is FIFO-consistent
- All other resources show 100% extraneous waiting — delays are caused by upstream hand-offs, not resource contention

### 6.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean) | 5.03 |
| Number of bursts | 12 |
| Mean burst size | 3.1 |
| Burst IAT (mean) | 2.0 s |
| Gap IAT (mean) | 418.8 s |

Releases come in bursts of ~3 cases spaced ~2s apart, with ~419s gaps between bursts. Not completion-triggered (only 10.8% within 5s of completion, though lift is 3.3× chance).

### 6.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 22.3 |

**81.1% of cases** have at least one overlapping step pair. The dominant pattern: `store_empty_bucket` overlaps with the next processing step (`burn` or `vgr`), meaning the next resource is requested while the hbw is still storing the empty bucket.

**Modeling decision**: `/hbw/store_empty_bucket` is modeled as concurrent with `/ov/burn` and `/vgr/pick_up_and_transport`.

## 7. Key Modeling Decisions

1. **WF_104 rework loop**: Treated as a quality rework loop where failed human review triggers reprocessing through burn/mill/sort. No complete cases observed; routing based on longest partial trace.

2. **WF_1106 conditional routing**: Single process model with conditional routing. Incomplete cases show variability in mm preprocessing and dm drilling steps. Early exits at dm steps represent legitimate completion for simpler variants.

3. **Early exits as real terminations**: Cases ending at intermediate activities with success states are modeled as real process terminations (scrap/abandonment), not missing data.

4. **hbw priority queue**: Implemented as `simpy.PriorityResource` with `/hbw/store_empty_bucket` prioritized over `/hbw/unload`.

5. **Bursty arrivals**: Modeled as gap process (~419s between bursts) with burst sizes (~3.1 per burst) and intra-burst spacing (~2s).

6. **Two-track architecture**: Track 1 (ov_1/mm_1/wt_1/sm_1) and Track 2 (ov_2/mm_2/wt_2/sm_2) are separate capacity pools. pm_1 and hw_1 are shared shop-floor-1 resources; dm_2 is shop-floor-2 only.

## 8. Evidence Files

- `detect_censoring.json`
- `discover_variant_routings.json`
- `test_dispatching_rules.json`
- `decompose_waiting_times.json`
- `detect_release_control.json`
- `detect_intra_case_concurrency.json`
