# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t0) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Censoring Summary

| Metric | Value |
|---|---|
| Total cases | 37 |
| Complete cases | 13 |
| Right-censored (window end) | 0 |
| Left-censored (window start) | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Key finding:** No edge censoring detected. All 24 incomplete cases are interior early exits (real scrap/abandonment), not window truncation. Routing and variant-mix estimates use complete cases only.

## 3. Resources

### 3.1 Resource Inventory

| Resource | Class | Capacity | Track | Notes |
|---|---|---|---|---|
| hbw_1 | hbw | 1 | Track 1 | Handling base unit (shop-floor 1) |
| hbw_2 | hbw | 1 | Track 2 | Handling base unit (shop-floor 2) |
| ov_1 | ov | 1 | Track 1 | Oven (burn/temper) |
| ov_2 | ov | 1 | Track 2 | Oven (burn/temper) |
| mm_1 | mm | 1 | Track 1 | Milling machine (shop-floor 1) |
| mm_2 | mm | 1 | Track 2 | Milling machine (shop-floor 2) |
| wt_1 | wt | 1 | Track 1 | Workpiece transporter |
| wt_2 | wt | 1 | Track 2 | Workpiece transporter |
| sm_1 | sm | 1 | Track 1 | Sorting machine |
| sm_2 | sm | 1 | Track 2 | Sorting machine |
| vgr_1 | vgr | 1 | Track 1 | Vertical gripper robot |
| vgr_2 | vgr | 1 | Track 2 | Vertical gripper robot |
| pm_1 | pm | 1 | Track 1 | Punching machine (Track 1 only) |
| hw_1 | hw | 1 | Track 1 | Human workstation (Track 1 only) |
| dm_2 | dm | 1 | Track 2 | Drilling machine (Track 2 only) |

### 3.2 Parallel Track Architecture

Two production lines operate in parallel:

- **Track 1:** ov_1, mm_1, wt_1, sm_1, hbw_1, vgr_1, pm_1, hw_1
- **Track 2:** ov_2, mm_2, wt_2, sm_2, hbw_2, vgr_2, dm_2

**Exceptions:**
- `pm` (punching machine) and `hw` (human workstation) exist only on Track 1
- `dm` (drilling machine) exists only on Track 2
- All resources are single-instance (capacity = 1)

### 3.3 Resource Utilization (Waiting Time Decomposition)

| Resource Class | Steps | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|---|
| hbw | 98 | 177.9 | 643.4 | 23.5% | 26.1% | 50.5% |
| vgr | 104 | 19.4 | 58.4 | 52.9% | 0.0% | 47.1% |
| mm | 41 | 4.8 | 5.3 | 0.0% | 0.0% | 100.0% |
| ov | 40 | 5.0 | 5.8 | 0.0% | 0.0% | 100.0% |
| sm | 32 | 2.5 | 3.3 | 0.0% | 0.0% | 100.0% |
| wt | 29 | 6.5 | 8.4 | 0.0% | 0.0% | 100.0% |
| hw | 17 | 3.1 | 4.9 | 0.0% | 0.0% | 100.0% |
| dm | 10 | 3.0 | 4.5 | 0.0% | 0.0% | 100.0% |
| pm | 8 | 3.2 | 5.3 | 0.0% | 0.0% | 100.0% |

**Key finding:** `hbw` is the primary bottleneck with 177.9s mean wait and significant prioritization (26.1%). `vgr` shows 52.9% contention. All other resources have 0% contention — their waiting is entirely extraneous (hand-off/transport delays).

## 4. Variants (Process Models)

### 4.1 Variant Mix

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_1106 | 6 | 16.2% | 1 | 83.3% |
| WF_102 | 5 | 13.5% | 2 | 60.0% |
| WF_103 | 5 | 13.5% | 2 | 60.0% |
| WF_101 | 4 | 10.8% | 2 | 50.0% |
| WF_105 | 4 | 10.8% | 2 | 50.0% |
| WF_1107 | 4 | 10.8% | 1 | 75.0% |
| WF_104 | 3 | 8.1% | 0 | 100.0% |
| WF_108 | 3 | 8.1% | 1 | 66.7% |
| WF_109 | 3 | 8.1% | 2 | 33.3% |

### 4.2 Variant Routing Summary

#### WF_101 (10.8%) — Mill/Deburr + Sort
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → ov/temper
→ wt → mm/mill → mm/deburr → sm/sort → vgr → hw/human_review
→ hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- Track: Starts Track 2, transfers to Track 1 after store_empty_bucket
- Early exit: 50% fail at `/hbw/unload` (failure state)

#### WF_102 (13.5%) — Drill + Lower
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt → mm/drill
→ sm/transport → dm/lower → vgr → hw/human_review
→ hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- Track: Track 2 throughout (uses dm_2)
- Early exit: 60% (at vgr transport or mm/drill)

#### WF_103 (13.5%) — Mill/Deburr + Punch Recesses
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → ov/temper
→ wt → mm/mill → mm/deburr → sm/transport → pm/punch_recesses
→ vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- Track: Starts Track 2, transfers to Track 1 (uses pm_1)
- Conditional: `/pm/punch_recesses` present in 50% of complete cases
- Early exit: 60%

#### WF_104 (8.1%) — Rework Loop (No Complete Cases)
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt → sm/sort
→ vgr → vgr → wt → mm/deburr → sm/transport → pm/punch_gill
→ vgr → hw/human_review → vgr → hbw/store_empty_bucket → ov/burn
→ wt → mm/mill → sm/sort → vgr → vgr → vgr
```
- **Rework loop:** After human review, loops back through store_empty_bucket → burn → mill → sort
- Track: Uses both tracks (Track 2 for initial processing, Track 1 for rework)
- No complete cases; sequence from longest partial trace

#### WF_105 (10.8%) — Deburr + Sort (No Temper)
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → wt
→ mm/deburr → sm/sort → vgr → hw/human_review
→ vgr → hbw/get_empty_bucket → vgr → hbw/store
```
- Track: Starts Track 2, transfers to Track 1
- Early exit: 50% at `/sm/sort`

#### WF_108 (8.1%) — Drill/Deburr + Sort
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt → mm/drill
→ mm/deburr → sm/sort → vgr → vgr → hw/human_review
→ vgr → hbw/get_empty_bucket → vgr → hbw/store
```
- Track: Track 2 throughout, transfers to Track 1 for review
- Early exit: 66.7%

#### WF_109 (8.1%) — Mill/Deburr + Punch Ribbing
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → ov/temper
→ wt → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing
→ vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- Track: Starts Track 2, transfers to Track 1 (uses pm_1)
- Early exit: 33.3% at `/mm/deburr`

#### WF_1106 (16.2%) — Conditional Drill (Single Model)
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt
→ mm/transport_from_to → sm/transport → dm/drill
→ vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store
```
- Track: Track 2 throughout (uses dm_2)
- **Conditional routing:** `dm/drill` vs `dm/cylindrical_drill` (single process model)
- Early exit: 83.3% (at dm/drill or dm/cylindrical_drill)

#### WF_1107 (10.8%) — Punch Gill
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn
→ mm/transport_from_to → sm/transport → pm/punch_gill
→ vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- Track: Starts Track 2, transfers to Track 1 (uses pm_1)
- Early exit: 75.0%

### 4.3 Common Process Pattern

All variants share a common structure:
1. **Phase 1 (Track 2):** Unload → transport → store empty bucket → burn
2. **Phase 2 (Track 1 or 2):** Processing (mill/drill/deburr/sort/punch)
3. **Phase 3 (Track 1):** Human review → get empty bucket → store

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| hbw | **Priority** (activity-based) | FIFO agreement: 37.9% (rejected). Best: case_age at 98.9% |
| vgr | FIFO | FIFO agreement: 68.0% (not rejected) |
| mm | FIFO | FIFO agreement: 100.0% (3 decision points) |

**hbw Priority Order:**
1. `/hbw/store_empty_bucket` (highest priority)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest priority)

**Interpretation:** Later-stage activities (storing finished workpieces) preempt new unloads. This is consistent with a case_age policy where older cases (further along) get priority.

### 5.2 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Mean WIP at release | 5.03 |
| Burst mean size | 3.08 |
| Gap IAT (between bursts) | 418.8 s |
| Burst IAT (within burst) | 2.0 s |
| Number of bursts | 12 |

**Interpretation:** Arrivals come in bursts of ~3 cases spaced ~2s apart, with ~419s gaps between bursts. Not completion-triggered (only 10.8% within 5s of completion, though lift is 3.3x over chance). Model as open arrivals with burst structure.

### 5.3 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Overlapping steps per completed case | 1.46 |
| Share of steps overlapping | 10.3% |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Interpretation:** The next step is requested before the previous one completes. Most prominent: `store_empty_bucket` overlaps with `burn` (35.5s) and `vgr` transport (28.8s). Model these as concurrent processes in SimPy.

## 6. Early Exits

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_104 | 100.0% | vgr (failure), vgr (success), sm/sort |
| WF_1106 | 83.3% | dm/drill, dm/cylindrical_drill |
| WF_1107 | 75.0% | pm/punch_gill, vgr (failure), hbw/unload |
| WF_108 | 66.7% | vgr, sm/sort |
| WF_102 | 60.0% | vgr, mm/drill |
| WF_103 | 60.0% | hw/human_review, vgr (failure), vgr |
| WF_101 | 50.0% | hbw/unload (failure) |
| WF_105 | 50.0% | sm/sort |
| WF_109 | 33.3% | mm/deburr |

**Note:** Early exits are real scrap/abandonment events (not window truncation), confirmed by lifecycle:state analysis.

## 7. Key Modelling Decisions

1. **WF_104 rework loop:** Treated as quality rework (failed human review → reprocessing). No complete cases; routing from longest partial trace.
2. **WF_1106 conditional routing:** Single process model with `dm/drill` vs `dm/cylindrical_drill` branching.
3. **Two parallel tracks:** Track 1 and Track 2 are separate capacity pools, linked only for workpiece exchange.
4. **hbw priority queue:** Implemented as `simpy.PriorityResource` with activity-based priority order.
5. **Bursty arrivals:** Modelled as open arrivals with burst/gap structure (not Poisson).
6. **Intra-case concurrency:** `store_empty_bucket` → `burn` and `store_empty_bucket` → `vgr` modelled as concurrent.

## 8. Evidence Sources

| Finding | Tool | Evidence File |
|---|---|---|
| Censoring | `detect_censoring` | evidence/detect_censoring.json |
| Variant routings | `discover_variant_routings` | evidence/discover_variant_routings.json |
| Queue disciplines | `test_dispatching_rules` | evidence/test_dispatching_rules.json |
| Waiting causes | `decompose_waiting_times` | evidence/decompose_waiting_times.json |
| Release control | `detect_release_control` | evidence/detect_release_control.json |
| Concurrency | `detect_intra_case_concurrency` | evidence/detect_intra_case_concurrency.json |
