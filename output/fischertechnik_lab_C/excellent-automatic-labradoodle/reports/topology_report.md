# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-07-01T18:48:23.227456+00:00 |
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
| Incomplete interior (stop mid-process) | 24 |
| Initial WIP at window start | 0 |

**Key finding:** 24 cases end inside the window without reaching `/hbw/store`. These are **not** window truncation — they represent real early exits (scrap, abandonment, or rework loops). Routing estimation uses only the 13 complete cases.

## 3. Resources

### 3.1 Resource Inventory (15 resources, 9 classes)

| Resource | Class | Capacity | Track | Instances |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | Shared | 27 |
| `hbw_2` | hbw | 1 | Shared | 71 |
| `vgr_1` | vgr | 1 | Shared | 68 |
| `vgr_2` | vgr | 1 | Shared | 36 |
| `ov_1` | ov | 1 | Track 1 | 22 |
| `ov_2` | ov | 1 | Track 2 | 18 |
| `mm_1` | mm | 1 | Track 1 | 22 |
| `mm_2` | mm | 1 | Track 2 | 19 |
| `wt_1` | wt | 1 | Track 1 | 14 |
| `wt_2` | wt | 1 | Track 2 | 15 |
| `sm_1` | sm | 1 | Track 1 | 15 |
| `sm_2` | sm | 1 | Track 2 | 17 |
| `hw_1` | hw | 1 | Shared | 17 |
| `pm_1` | pm | 1 | Shared | 8 |
| `dm_2` | dm | 1 | Track 2 | 10 |

### 3.2 Track Structure

- **Track 1:** `ov_1`, `mm_1`, `wt_1`, `sm_1`
- **Track 2:** `ov_2`, `mm_2`, `wt_2`, `sm_2`
- **Shared resources:** `hbw_1`, `hbw_2`, `vgr_1`, `vgr_2`, `hw_1`, `pm_1`
- **Track 2 only:** `dm_2`

Variants route to Track 1 or Track 2 based on their processing needs. Track 1 handles burn→temper→mill→deburr variants; Track 2 handles burn→drill→lower or burn→transport→dm variants.

## 4. Product Variants and Routing

### 4.1 Variant Mix (from all 37 cases)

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

### 4.2 Variant Routing Summary

#### Track 1 Variants (ov_1, mm_1, wt_1, sm_1)

**WF_101** (10.8%, 2 complete):
```
unload → vgr → store_empty_bucket → vgr → burn(ov_1) → temper(ov_1) → wt_1 → mill(mm_1) → deburr(mm_1) → sort(sm_1) → vgr → review(hw_1) → get_empty_bucket → vgr → vgr → store
```
- Early exit: 50% fail at `/hbw/unload` (failure state)

**WF_103** (13.5%, 2 complete):
```
unload → vgr → store_empty_bucket → vgr → burn(ov_1) → temper(ov_1) → wt_1 → mill(mm_1) → deburr(mm_1) → transport(sm_1) → [punch_recesses(pm_1)] → vgr → review → get_empty_bucket → vgr → vgr → store
```
- Optional step: `/pm/punch_recesses` (present in 50% of complete cases)
- Early exit: 60% (at human_review, vgr transport)

**WF_105** (10.8%, 2 complete):
```
unload → vgr → store_empty_bucket → vgr → burn(ov_1) → wt_1 → deburr(mm_1) → sort(sm_1) → vgr → review → vgr → get_empty_bucket → vgr → store
```
- Early exit: 50% at `/sm/sort`

**WF_109** (8.1%, 2 complete):
```
unload → vgr → store_empty_bucket → vgr → burn(ov_1) → temper(ov_1) → wt_1 → mill(mm_1) → deburr(mm_1) → transport(sm_1) → punch_ribbing(pm_1) → vgr → review → get_empty_bucket → vgr → vgr → store
```
- Early exit: 33% at `/mm/deburr`

#### Track 2 Variants (ov_2, mm_2, wt_2, sm_2)

**WF_102** (13.5%, 2 complete):
```
unload → vgr → store_empty_bucket → burn(ov_2) → wt_2 → drill(mm_2) → transport(sm_2) → lower(dm_2) → vgr → review → get_empty_bucket → vgr → vgr → store
```
- Early exit: 60% (at vgr transport, mm/drill)

**WF_108** (8.1%, 1 complete):
```
unload → vgr → store_empty_bucket → burn(ov_2) → wt_2 → drill(mm_2) → deburr(mm_2) → sort(sm_2) → vgr → vgr → review → vgr → get_empty_bucket → vgr → store
```
- Early exit: 66.7% (at vgr transport, sm/sort)

**WF_1106** (16.2%, 1 complete):
```
unload → vgr → store_empty_bucket → burn(ov_2) → wt_2 → transport_from_to(mm_2) → transport(sm_2) → drill(dm_2) → vgr → review → vgr → get_empty_bucket → vgr → store
```
- Early exit: 83.3% (at dm/drill or dm/cylindrical_drill)
- Conditional routing: dm/drill vs dm/cylindrical_drill

**WF_1107** (10.8%, 1 complete):
```
unload → vgr → store_empty_bucket → vgr → burn(ov_1) → transport_from_to(mm_1) → transport(sm_1) → punch_gill(pm_1) → vgr → review → get_empty_bucket → vgr → vgr → store
```
- Early exit: 75% (at pm/punch_gill, vgr transport, hbw/unload)

#### Rework Variant

**WF_104** (8.1%, 0 complete):
- No complete cases. Longest observed path (23 steps) shows a rework loop:
  after human_review failure, the case loops back through store_empty_bucket → burn → wt → mm → sm → vgr → review.
- Early exit: 100% (all cases stop mid-process at various points)

### 4.3 Common Process Phases

All variants share a common structure:
1. **Input phase:** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing phase:** Track-specific machining (burn, temper, mill, deburr, drill, sort, punch)
3. **Quality phase:** `/hw/human_review`
4. **Output phase:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Rule | Evidence |
|---|---|---|
| **hbw** | **Priority** (case_age) | FIFO agreement: 37.9% (rejected). Best rule: case_age at 98.9%. Priority order: store_empty_bucket > store > get_empty_bucket > unload |
| **vgr** | FIFO | FIFO agreement: 68% (not rejected). 25 decision points. |
| **mm** | FIFO | FIFO agreement: 100%. 3 decision points. |
| Other classes | FIFO (default) | No contention observed (0% contention share) |

**Key finding:** `hbw` resources use a priority queue where later-arriving steps (store_empty_bucket, store, get_empty_bucket) preempt new unload requests. This explains 27% of hbw waiting time as prioritization (overtaking).

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 24.2% | 26.9% | 48.9% |
| vgr | 19.4 | 58.2% | 0.0% | 41.8% |
| wt | 6.5 | 0.0% | 0.0% | 100% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| mm | 4.8 | 0.0% | 0.0% | 100% |
| sm | 2.5 | 0.0% | 0.0% | 100% |
| dm | 3.0 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| hw | 3.1 | 0.0% | 0.0% | 100% |

**Key findings:**
- `hbw` is the main bottleneck: mean wait 177.9s, with significant contention (24%) and prioritization (27%)
- `vgr` has moderate contention (58%) but short waits (19.4s mean)
- All other resources show 100% extraneous waiting (resource idle while case waits) — delays are due to hand-off/transport, not resource contention

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| Mean WIP at release | 5.05 |
| Burst count | 12 |
| Mean burst size | 3.1 |
| Mean burst IAT | 1.97 s |
| Mean gap IAT | 418.8 s |

Releases come in bursts of ~3 cases spaced ~2 s apart, with gaps of ~419 s between bursts. Not completion-triggered (only 8.1% within 5s of completion, chance-corrected lift 2.5x but small absolute share).

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Overlapping steps per case | 1.05 (all), 1.46 (complete) |
| Share of steps overlapping | 10.3% |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 23.8 |

**Interpretation:** The next step is requested before the previous one completes. Most prominent: after storing the empty bucket at hbw, the burn process and/or vgr transport are already scheduled while hbw is still busy. Model these as concurrent steps.

## 6. Early Exits

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_104 | 100% | vgr transport (failure), vgr transport (success), sm/sort |
| WF_1106 | 83.3% | dm/drill (success), dm/cylindrical_drill (success) |
| WF_1107 | 75% | pm/punch_gill, vgr transport (failure), hbw/unload |
| WF_108 | 66.7% | vgr transport, sm/sort |
| WF_102 | 60% | vgr transport, mm/drill |
| WF_103 | 60% | hw/human_review, vgr transport (failure), vgr transport |
| WF_101 | 50% | hbw/unload (failure) |
| WF_105 | 50% | sm/sort |
| WF_109 | 33.3% | mm/deburr |

## 7. Summary of Spec Sections Written

- **resources:** 15 resources across 9 classes, all capacity 1
- **variants:** 9 variants with routing, resource assignments, early exits, and concurrency flags
- **control_policies:** hbw priority queue, vgr/mm FIFO, bursty open release, 4 concurrent step pairs
- **initial_state:** WIP=0, no excluded cases
- **assumptions:** 8 modelling assumptions documented

## 8. Deviations from Evidence

None. All spec sections are consistent with discovery tool evidence (verified by `check_spec_against_evidence`).
