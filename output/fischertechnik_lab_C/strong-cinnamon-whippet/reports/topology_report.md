# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t0) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| End | 2021-07-01T20:19:24.734000+00:00 |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Censoring Analysis

| Metric | Value |
|---|---|
| Total cases | 37 |
| Complete cases | 13 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete interior (stopped mid-process) | 24 |
| Initial WIP at window start | 0 |

**Key finding:** No edge censoring. All 37 cases start within the window. However, 24 cases end inside the window without reaching `/hbw/store`. These are classified as **early exits** (real scrap/abandonment), not window truncation. Only the 13 complete cases are used for routing estimation.

## 3. Resource Inventory

### 3.1 Resource Classes and Capacity Pools

| Resource Class | Concrete Resources | Capacity | Notes |
|---|---|---|---|
| **hbw** (High Bay Warehouse) | hbw_1, hbw_2 | 1 each | Priority queue (see §5) |
| **vgr** (Vertical Gantry Robot) | vgr_1, vgr_2 | 1 each | FIFO queue |
| **ov** (Oven) | ov_1, ov_2 | 1 each | No contention |
| **mm** (Milling Machine) | mm_1, mm_2 | 1 each | No contention |
| **wt** (Workpiece Transporter) | wt_1, wt_2 | 1 each | No contention |
| **sm** (Sorting Machine) | sm_1, sm_2 | 1 each | No contention |
| **hw** (Human Workstation) | hw_1 | 1 | Shared across tracks |
| **pm** (Punching Machine) | pm_1 | 1 | Track 1 only |
| **dm** (Drilling Machine) | dm_2 | 1 | Track 2 only |

### 3.2 Two-Track Architecture

The system operates on two parallel production tracks:

- **Track 1:** ov_1, mm_1, wt_1, sm_1, vgr_1, hbw_1 (plus pm_1, hw_1)
- **Track 2:** ov_2, mm_2, wt_2, sm_2, vgr_2, hbw_2 (plus dm_2)

Resources pm_1 and dm_2 are single-instance and track-specific. hw_1 is shared across both tracks.

## 4. Product Variants and Routing

### 4.1 Variant Mix (All Cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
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

### 4.2 Variant Routing Sequences (Complete Cases)

#### WF_101 (16 steps, Track 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/sort → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1
- Early exit: 50% fail at `/hbw/unload` (failure state)

#### WF_102 (14 steps, Track 2)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport → mm/drill
→ sm/transport → dm/lower → vgr/transport → hw/human_review → hbw/get_empty_bucket
→ vgr/transport → vgr/transport → hbw/store
```
- Resources: hbw_2 → vgr_2(60%)/vgr_1(40%) → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1
- Early exit: 60% (at vgr/transport or mm/drill)

#### WF_103 (17 steps, Track 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/transport → pm/punch_recesses → vgr/transport
→ hw/human_review → hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- Resources: Track 1 resources + pm_1
- Early exit: 60% (at hw/human_review or vgr/transport)

#### WF_104 (23 steps, Track 2 → Track 1 rework loop)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport → sm/sort
→ vgr/transport → vgr/transport → wt/transport → mm/deburr → sm/transport → pm/punch_gill
→ vgr/transport → hw/human_review → vgr/transport → hbw/store_empty_bucket → ov/burn
→ wt/transport → mm/mill → sm/sort → vgr/transport → vgr/transport → vgr/transport
```
- **Rework loop:** After hw/human_review, loops back through hbw/store_empty_bucket → ov/burn → wt/transport → mm/mill → sm/sort
- No complete cases; routing from longest partial sequence
- Early exit: 100% (all cases incomplete)

#### WF_105 (14 steps, Track 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → wt/transport
→ mm/deburr → sm/sort → vgr/transport → hw/human_review → vgr/transport
→ hbw/get_empty_bucket → vgr/transport → hbw/store
```
- Resources: Track 1 resources
- Early exit: 50% (at sm/sort)

#### WF_108 (15 steps, Track 2)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport → mm/drill
→ mm/deburr → sm/sort → vgr/transport → vgr/transport → hw/human_review → vgr/transport
→ hbw/get_empty_bucket → vgr/transport → hbw/store
```
- Resources: Track 2 resources → hw_1 → Track 1 for final storage
- Early exit: 66.7% (at vgr/transport or sm/sort)

#### WF_109 (17 steps, Track 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing → vgr/transport
→ hw/human_review → hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- Resources: Track 1 resources + pm_1
- Early exit: 33.3% (at mm/deburr)

#### WF_1106 (14 steps, Track 2)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport
→ mm/transport_from_to → sm/transport → dm/drill → vgr/transport → hw/human_review
→ vgr/transport → hbw/get_empty_bucket → vgr/transport → hbw/store
```
- Resources: Track 2 resources → hw_1 → Track 1 for final storage
- Early exit: 83.3% (at dm/drill or dm/cylindrical_drill)

#### WF_1107 (14 steps, Track 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn
→ mm/transport_from_to → sm/transport → pm/punch_gill → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- Resources: Track 1 resources + pm_1
- Early exit: 75% (at pm/punch_gill, vgr/transport, or hbw/unload)

### 4.3 Common Routing Pattern

All variants share a common backbone:
1. **Entry:** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing:** Track-specific machining (burn, temper, mill, deburr, drill, punch)
3. **Review:** `/hw/human_review` (shared bottleneck)
4. **Exit:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

WF_104 is the exception with a rework loop after human review.

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence | Decision Points |
|---|---|---|---|
| **hbw** | **Priority** (case_age) | FIFO: 50.8%, case_age: 100% | 65 |
| **vgr** | **FIFO** | FIFO: 100% | 15 |
| All others | N/A (no contention) | 0% contention waiting | — |

**hbw priority order:** `/hbw/store_empty_bucket` > `/hbw/unload`

The hbw resource class shows clear non-FIFO behavior: `store_empty_bucket` activities consistently overtake `unload` activities in the queue (122 overtakes observed). This is best explained by a case_age rule (oldest case first), which is equivalent to activity priority in this system since `store_empty_bucket` tends to be enabled earlier.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 24.2% | 26.9% | 48.9% |
| vgr | 19.4 | 58.2% | 0.0% | 41.8% |
| All others | 2.5–6.5 | 0.0% | 0.0% | 100% |

**Overall:** Mean wait 53.3s, P90 61.9s. 50.1% extraneous (hand-off/transport delays), 26.7% contention, 23.2% prioritization.

Only hbw and vgr show material waiting. All other resources have 100% extraneous waiting (resource idle while case waits), indicating delays are caused by upstream hand-off or transport, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| Mean WIP at release | 5.05 |
| Burst size (mean) | 3.1 |
| Burst IAT (mean) | 2.0 s |
| Gap IAT (mean) | 418.8 s |
| Number of bursts | 12 |

Releases come in bursts of ~3 cases spaced ~2s apart, with gaps of ~419s between bursts. No WIP cap or completion-triggered release detected. Model as an open arrival process with burst/gap structure.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 23.8 |

81.1% of cases show at least one overlapping step pair. The dominant pattern is `/hbw/store_empty_bucket` overlapping with subsequent activities, meaning the next step is requested before the store_empty_bucket completes. Model these as concurrent processes.

## 6. Early Exits (Scrap/Abandonment)

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_104 | 100% | vgr/transport, sm/sort (rework loop cases) |
| WF_1106 | 83.3% | dm/drill, dm/cylindrical_drill |
| WF_1107 | 75.0% | pm/punch_gill, vgr/transport, hbw/unload |
| WF_108 | 66.7% | vgr/transport, sm/sort |
| WF_102 | 60.0% | vgr/transport, mm/drill |
| WF_103 | 60.0% | hw/human_review, vgr/transport |
| WF_101 | 50.0% | hbw/unload (failure) |
| WF_105 | 50.0% | sm/sort |
| WF_109 | 33.3% | mm/deburr |

Early exits represent real process failures or scrap decisions, not observation window truncation. They occur at various process stages and should be modelled as probabilistic exit points.

## 7. Summary of Simulation Model

### Resources
- 15 concrete resources across 9 resource classes
- Two parallel production tracks (Track 1 and Track 2)
- Shared resources: hw_1 (human workstation)
- Track-specific singletons: pm_1 (Track 1), dm_2 (Track 2)

### Variants
- 9 product variants with distinct routing through Track 1 or Track 2
- All variants share common entry/exit pattern via hbw and vgr
- WF_104 has a rework loop (quality reprocessing)
- High early exit rates (33-100%) across all variants

### Control Policies
- **hbw:** Priority queue (store_empty_bucket > unload)
- **vgr:** FIFO queue
- **Release:** Open bursty arrivals (burst size ~3, gap ~419s)
- **Concurrency:** store_empty_bucket overlaps with subsequent steps

### Key Modelling Decisions
1. Only 13 complete cases used for routing estimation (24 incomplete cases excluded)
2. Early exits modelled as probabilistic scrap points, not window truncation
3. hbw requires PriorityResource (not standard Resource) due to non-FIFO queue discipline
4. Intra-case concurrency must be modelled for store_empty_bucket → burn/transport pairs
5. Bursty arrival pattern must use gap/burst decomposition, not simple Poisson process
