# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3 183.2 s (~53 min) |
| Cases observed | 18 |
| Activity instances | 192 |
| Success rate | 184/192 (95.8%) |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (first → terminal) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (early exit) | 12 | All remaining cases |
| Left-censored | 0 | — |
| Initial WIP | 0 | — |

**Inferred first activity:** `/hbw/unload`
**Inferred terminal activity:** `/hbw/store`

Only 3/18 cases reach the terminal activity. Routing estimates for incomplete variants are based on longest observed partial sequences and carry low confidence. The 12 interior-incomplete cases are modelled as early exits (scrap/abandonment), not window truncation.

## 3. Resource Topology

15 physical machines across 9 resource classes, distributed on two shop floors (`_1` / `_2`):

| Resource | Class | Shop Floor | Capacity |
|---|---|---|---|
| hbw_1 | hbw | 1 | 1 |
| hbw_2 | hbw | 2 | 1 |
| vgr_1 | vgr | 1 | 1 |
| vgr_2 | vgr | 2 | 1 |
| ov_1 | ov | 1 | 1 |
| ov_2 | ov | 2 | 1 |
| mm_1 | mm | 1 | 1 |
| mm_2 | mm | 2 | 1 |
| sm_1 | sm | 1 | 1 |
| sm_2 | sm | 2 | 1 |
| wt_1 | wt | 1 | 1 |
| wt_2 | wt | 2 | 1 |
| dm_2 | dm | 2 | 1 |
| pm_1 | pm | 1 | 1 |
| hw_1 | hw | 1 | 1 |

**Resource class notes:**
- `hbw` = handling base/workstation (2 units, one per floor)
- `vgr` = vertical gripper robot (2 units)
- `ov` = oven (2 units)
- `mm` = milling machine (2 units)
- `sm` = sorting machine (2 units)
- `wt` = wheel transport (2 units)
- `dm` = drilling machine (1 unit, floor 2 only)
- `pm` = punching machine (1 unit, floor 1 only)
- `hw` = human workstation (1 unit, floor 1 only)

## 4. Product Variants and Routing

9 variants, each with uniform prior probability (1/9 ≈ 0.111). Only 3 variants have complete cases.

### 4.1 Complete Variants (high confidence)

**WF_101** (p=0.133, 1 complete / 2 total)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport, ov_1/burn
  → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort
  → vgr_1/transport → hw_1/human_review → vgr_1/transport
  → [concurrent] hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```
- Early exit: 50% after step 12 (`/hw/human_review`)

**WF_102** (p=0.133, 1 complete / 2 total)
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill
  → sm_2/transport → dm_2/lower → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport
  → hw_1/human_review → vgr_1/transport
  → [concurrent] hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```
- Early exit: 50% after step 10 (`/hw/human_review`)

**WF_1106** (p=0.133, 1 complete / 2 total)
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport
  → hbw_1/get_empty_bucket → mm_2/transport_from_to → sm_2/transport
  → dm_2/cylindrical_drill → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → [concurrent] hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```
- Early exit: 50% after step 9 (`/vgr/pick_up_and_transport`)

### 4.2 Incomplete Variants (low confidence — longest partial sequences)

| Variant | Steps | Shop Floor | Key Activities | Early Exit |
|---|---|---|---|---|
| WF_103 | 14 | 1 | burn, temper, mill, deburr, punch_recesses | 100% (steps 13-14) |
| WF_104 | 15 | 2→1 | burn, mill, sort, deburr, punch_gill | 100% (step 15) |
| WF_105 | 12 | 1 | burn, deburr, sort | 100% (steps 9, 12) |
| WF_108 | 13 | 2→1 | burn, drill, deburr, sort | 100% (step 13) |
| WF_109 | 14 | 1 | burn, temper, mill, deburr, punch_ribbing | 100% (step 14) |
| WF_1107 | 13 | 1 | burn, drill, punch_ribbing | 100% (steps 3, 13) |

### 4.3 Common Routing Pattern

All variants share a common backbone:
1. **Start:** `hbw_2/unload` (except WF_104 which starts mid-process)
2. **Transport:** `vgr_2/pick_up_and_transport`
3. **Processing:** variant-specific machining (burn, temper, mill, drill, punch, sort)
4. **Review:** `hw_1/human_review`
5. **End:** `hbw_1/get_empty_bucket` → `vgr_1/transport` → `hbw_1/store`

Shop floor 2 handles initial processing; floor 1 handles finishing and storage.

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Rule | Evidence |
|---|---|---|
| **hbw** | **Activity Priority** | 97.1% agreement vs 55.9% FIFO (34 decisions) |
| **vgr** | FIFO | 100% agreement (10 decisions) |
| All others | FIFO (default) | No contention observed |

**hbw priority order** (highest → lowest):
1. `/hbw/store` (final storage — highest priority)
2. `/hbw/store_empty_bucket`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (initial unloading — lowest priority)

This means completed parts being stored are prioritized over new parts being unloaded.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | 45.6% | 0% | 54.4% |
| mm | 6.2 | 0% | 0% | 100% |
| ov | 6.2 | 0% | 0% | 100% |
| wt | 5.5 | 0% | 0% | 100% |
| hw | 3.9 | 0% | 0% | 100% |
| sm | 2.7 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| dm | 4.1 | 0% | 0% | 100% |

**Key finding:** 64% of hbw waiting is "extraneous" — the resource is idle while the case waits. This indicates hand-off/transport delays rather than resource contention. The hbw is the bottleneck in terms of total wait time (mean 289s), but most of that wait is due to cases not being ready, not the machine being busy.

### 5.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| Number of bursts | 7 |
| Mean burst size | 2.57 |
| Burst IAT (within burst) | 1.6 s (mean) |
| Gap IAT (between bursts) | 377.5 s (mean) |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts of 1-8 cases spaced ~1.6s apart, with gaps of ~377s between bursts. No completion-triggered release pattern detected.

### 5.4 Intra-Case Concurrency

50% of cases exhibit overlapping steps (next step starts before previous completes).

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 1 | 30.1 |

Three concurrent pairs are modelled in the spec:
1. `store_empty_bucket` || `ov/burn`
2. `store_empty_bucket` || `vgr/pick_up_and_transport`
3. `vgr/pick_up_and_transport` || `hbw/get_empty_bucket`

## 6. Modelling Assumptions

1. Only 3/18 cases are complete; routing for incomplete variants uses longest observed partial sequences (low confidence).
2. 12 interior-incomplete cases are modelled as early exits (scrap/abandonment), not window truncation.
3. Uniform variant probability (1/9) assumed; complete-case mix is biased by censoring.
4. Resources with same prefix on different floors are distinct machines, not capacity-2 resources.
5. hbw uses PriorityResource with activity-based priority order.
6. All other resources use FIFO queues.
7. Release pattern: open with bursty arrivals (gap/burst model).
8. Intra-case concurrency modelled for 3 overlapping step pairs.
9. No initial WIP at window start.
10. Right-censored cases excluded from routing estimation.

## 7. Spec Sections Written

- `window`: t₀, horizon, terminal/first activities
- `resources`: 15 machines, 9 classes, capacity 1 each
- `variants`: 9 variants with routing, resources, early exits, concurrency
- `control_policies`: hbw priority queue, vgr FIFO, bursty release, concurrency pairs
- `initial_state`: 0 WIP, 3 right-censored cases excluded
- `assumptions`: 11 documented modelling decisions
