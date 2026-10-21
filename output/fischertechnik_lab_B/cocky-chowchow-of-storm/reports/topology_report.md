# Topology Report — Fischertechnik Manufacturing Lab

## 1. Observation Window

| Property | Value |
|---|---|
| Start (t₀) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5,943.7 s (~99 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Total cases | 38 |
| Complete cases | 14 |
| Incomplete (interior) cases | 24 |
| Initial WIP | 0 |

## 2. Censoring Analysis

- **Right-censored**: 0 cases
- **Left-censored**: 0 cases
- **Incomplete interior**: 24 cases (end inside window without reaching `/hbw/store`)
  - These are genuine early exits (scrap/abandonment after quality review), NOT window truncation
  - Primary exit point: `/hw/human_review` (quality gate rejection)
  - Secondary exit points: `/ov/burn`, `/dm/cylindrical_drill`, `/sm/sort`, `/hbw/unload` (failure)

**Key finding**: 24 of 38 cases terminate before `/hbw/store`. This is a quality-driven process where failed workpieces are scrapped after inspection rather than reworked.

## 3. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Bucket handling (store, get_empty_bucket) |
| `hbw_2` | hbw | 1 | Bucket handling (unload, store_empty_bucket) |
| `vgr_1` | vgr | 1 | Vertical gripper (transport, post-processing) |
| `vgr_2` | vgr | 1 | Vertical gripper (initial transport) |
| `ov_1` | ov | 1 | Oven (burn, temper — line 1) |
| `ov_2` | ov | 1 | Oven (burn — line 2) |
| `mm_1` | mm | 1 | Milling machine (mill, deburr, transport — line 1) |
| `mm_2` | mm | 1 | Milling machine (drill, mill — line 2) |
| `sm_1` | sm | 1 | Sorting/transport (sort, transport — line 1) |
| `sm_2` | sm | 1 | Sorting/transport (sort, transport — line 2) |
| `dm_2` | dm | 1 | Drilling machine (lower, cylindrical_drill) |
| `pm_1` | pm | 1 | Punching machine (punch_gill, punch_recesses, punch_ribbing) |
| `wt_1` | wt | 1 | Wheel transporter (line 1) |
| `wt_2` | wt | 1 | Wheel transporter (line 2) |
| `hw_1` | hw | 1 | Human workstation (quality review) |

**Resource classes**: 9 classes (hbw, vgr, ov, mm, sm, dm, pm, wt, hw)
**Total concrete resources**: 15

### Resource Sharing Pattern
- **Line 1** (mm_1, sm_1, ov_1, wt_1, vgr_1, hbw_1): handles post-processing and finishing
- **Line 2** (mm_2, sm_2, ov_2, wt_2, vgr_2, hbw_2, dm_2): handles initial processing
- **Shared**: hw_1 (human review), pm_1 (punching)

## 4. Variant Routing

### 4.1 Variant Mix (from complete cases)

| Variant | Cases | Share | Completed | Early Exit Prob. | Main Steps |
|---|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% | 16 |
| WF_102 | 5 | 13.2% | 2 | 60.0% | 13 |
| WF_103 | 5 | 13.2% | 0 | 100% | 13 |
| WF_104 | 5 | 13.2% | 2 | 60.0% | 19 |
| WF_105 | 4 | 10.5% | 2 | 50.0% | 14 |
| WF_108 | 3 | 7.9% | 2 | 33.3% | 15 |
| WF_109 | 4 | 10.5% | 0 | 100% | 13 |
| WF_1106 | 4 | 10.5% | 2 | 50.0% | 14 |
| WF_1107 | 2 | 5.3% | 2 | 0% | 15 |

### 4.2 Routing Details

#### WF_101 (15.8%) — Mill/Deburr/Sort variant
```
unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
- Early exits: 75% after `/hw/human_review` (step 12), 25% after `/vgr/pick_up_and_transport` (step 15)
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_102 (13.2%) — Drill/Lower variant
```
unload → vgr → burn → wt → drill → transport → lower → vgr → human_review → vgr → get_empty_bucket → vgr → store
```
- Alternative routing (50%): includes `/hbw/store_empty_bucket` after initial vgr transport
- Early exits: 33% at start (failure at unload), 33% after `/hw/human_review`, 33% after `/vgr/pick_up_and_transport` (failure)
- Resources: hbw_2 → vgr_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

#### WF_103 (13.2%) — Punch Recesses variant (NO complete cases)
```
unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → transport → punch_recesses → vgr → human_review
```
- All cases exit early: 80% after `/hw/human_review`, 20% after `/ov/burn`
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1

#### WF_104 (13.2%) — Mill/Deburr/Punch Gill variant
```
unload → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → wt → deburr → transport → punch_gill → vgr → human_review → vgr → get_empty_bucket → vgr → store
```
- Alternative routing (50%): omits `/hbw/store_empty_bucket` after initial vgr
- Early exits: 33% at start (failure), 33% after `/ov/burn`, 33% after `/hw/human_review`
- Resources: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → vgr_2 → vgr_1 → wt_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

#### WF_105 (10.5%) — Deburr/Sort variant
```
unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store
```
- Alternative routing (50%): different vgr sequence before get_empty_bucket
- Early exits: 100% after `/sm/sort` (step 8)
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

#### WF_108 (7.9%) — Drill/Deburr/Sort variant
```
unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
- Early exits: 100% after `/hw/human_review` (step 10)
- Resources: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → mm_2 → sm_2 → vgr_2 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_109 (10.5%) — Punch Ribbing variant (NO complete cases)
```
unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → transport → punch_ribbing → vgr → human_review
```
- All cases exit after `/hw/human_review` (step 13)
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1

#### WF_1106 (10.5%) — Mill/Cylindrical Drill variant
```
unload → vgr → store_empty_bucket → burn → wt → mill → transport → cylindrical_drill → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
- Alternative routing (50%): uses `/mm/transport_from_to` instead of `/mm/mill`
- Early exits: 50% after `/dm/cylindrical_drill`, 50% after `/hw/human_review`
- Resources: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_1107 (5.3%) — Transport/Punch Ribbing variant
```
unload → vgr → store_empty_bucket → vgr → burn → wt → transport_from_to → transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
- Alternative routing (50%): uses `/mm/mill` + `/pm/punch_recesses` instead of `/mm/transport_from_to` + `/pm/punch_ribbing`
- No early exits (both cases complete)
- Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

### 4.3 Common Process Structure

All variants share a common backbone:
1. **Entry**: `/hbw/unload` → `/vgr/pick_up_and_transport`
2. **Optional storage**: `/hbw/store_empty_bucket` (conditional, ~50-100% depending on variant)
3. **Processing**: `/vgr/pick_up_and_transport` → `/ov/burn` → variant-specific machining
4. **Quality gate**: `/hw/human_review` (all variants pass through)
5. **Exit**: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` (only for passing cases)

### 4.4 Failure Handling

- 9 activity instances ended with `lifecycle:state == "failure"`
- Failures observed at: `/hbw/unload`, `/vgr/pick_up_and_transport`
- Failed cases typically do not recover (exit immediately after failure)
- **Modelling decision**: Model failures as early exits with no retry (consistent with observed behavior)

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence | Decision Points |
|---|---|---|---|
| `hbw` | **Priority** (case_age) | FIFO: 50% agreement; case_age: 98.5% | 66 |
| `vgr` | **FIFO** | FIFO: 100% agreement | 21 |
| All others | FIFO (default) | No contention observed | — |

**hbw priority order** (highest → lowest):
1. `/hbw/store` (completed workpiece storage)
2. `/hbw/get_empty_bucket` (bucket retrieval)
3. `/hbw/store_empty_bucket` (empty bucket storage)
4. `/hbw/unload` (new workpiece entry)

**Interpretation**: Completed workpieces are prioritized for storage, followed by bucket operations, then new entries. This prevents bottlenecks at the output stage.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0% | 50.5% |
| All others | < 7 | 0% | 0% | 100% |

**Key findings**:
- `hbw` is the main bottleneck: mean wait 144.8s, with significant contention (27.5%) and prioritization effects (28.3%)
- `vgr` has moderate contention (49.5%) but no prioritization
- All other resources show 100% extraneous waiting (resource idle while case waits) — delays are due to hand-off/transport, not resource contention

### 5.3 Release Control

- **Verdict**: Open (bursty releases)
- **Burst pattern**: 14 bursts, mean burst size 2.7 (range: 1-9)
- **Burst IAT**: mean 2.4s (within-burst spacing)
- **Gap IAT**: mean 394.7s (between-burst spacing)
- **Max WIP**: 9; **Time-averaged WIP**: 5.9
- **Completion-triggered**: Only 2.6% of releases within 5s of completion (no strong completion trigger)

**Modelling decision**: Model as open arrival process with bursty pattern. Use gap/burst parameters rather than a single mean inter-arrival time.

### 5.4 Intra-Case Concurrency

5 overlapping step pairs detected (68.4% of cases have at least one overlap):

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation**: The next step is requested before the previous one completes. This is physically plausible — e.g., while the oven is burning, the next transport is already being scheduled. Model these as concurrent processes in SimPy.

## 6. Early Exit Summary

| Variant | Exit Probability | Primary Exit Point | Secondary Exit Point |
|---|---|---|---|
| WF_101 | 66.7% | /hw/human_review (75%) | /vgr/pick_up_and_transport (25%) |
| WF_102 | 60.0% | /hw/human_review (33%) | /vgr failure, /hbw/unload failure (33% each) |
| WF_103 | 100% | /hw/human_review (80%) | /ov/burn (20%) |
| WF_104 | 60.0% | /hw/human_review (33%) | /ov/burn, /hbw/unload failure (33% each) |
| WF_105 | 50.0% | /sm/sort (100%) | — |
| WF_108 | 33.3% | /hw/human_review (100%) | — |
| WF_109 | 100% | /hw/human_review (100%) | — |
| WF_1106 | 50.0% | /hw/human_review (50%) | /dm/cylindrical_drill (50%) |
| WF_1107 | 0% | — | — |

**Overall**: 63.2% of cases exit early (24/38). The dominant exit mechanism is quality rejection at `/hw/human_review`.

## 7. Modelling Assumptions

1. **Failure/rework**: Modelled as early exits with no retry (consistent with observed behavior where failed cases do not recover).
2. **Early exits**: Cases terminating before `/hbw/store` are genuine scrap/abandonment (not window truncation).
3. **Release pattern**: Open bursty arrivals with gap IAT ~395s and burst IAT ~2.4s.
4. **Queue discipline**: hbw uses priority queue (case_age); all other resources use FIFO.
5. **Concurrency**: 5 overlapping step pairs modelled as concurrent processes.
6. **Resource capacity**: All 15 resources are single-server (capacity = 1).
7. **No initial WIP**: All cases start fresh at window start.
8. **Alternative routings**: Captured as step probability variations within each variant (e.g., store_empty_bucket present in 50-100% of cases depending on variant).

## 8. Evidence Files

- `detect_censoring.json` — Window edge analysis
- `discover_variant_routings.json` — Variant routing and early exit data
- `test_dispatching_rules.json` — Queue discipline testing
- `decompose_waiting_times.json` — Waiting time cause decomposition
- `detect_release_control.json` — Release pattern analysis
- `detect_intra_case_concurrency.json` — Overlapping step pairs
