# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|---|---|
| Window start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| Activity instances | 192 |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 95.8% (184/192) |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| **Complete** (reach `/hbw/store`) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| **Right-censored** (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| **Incomplete interior** (early exit) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| **Initial WIP** | 0 | — |

**Key finding:** Only 3/18 cases complete the full routing. Routing estimates for 6 of 9 variants are based on partial cases and should be treated as low confidence. The 12 incomplete-interior cases are genuine early exits (scrap/abandonment), not window truncation.

## 3. Resource Topology

| Resource | Class | Capacity | Activities served |
|---|---|---|---|
| `hbw_1` | hbw | 1 | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `vgr_1` | vgr | 1 | `/vgr/pick_up_and_transport` |
| `vgr_2` | vgr | 1 | `/vgr/pick_up_and_transport` |
| `ov_1` | ov | 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | `/ov/burn` |
| `mm_1` | mm | 1 | `/mm/mill`, `/mm/deburr` |
| `mm_2` | mm | 1 | `/mm/drill`, `/mm/transport_from_to`, `/mm/deburr` |
| `sm_1` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | `/sm/transport`, `/sm/sort` |
| `pm_1` | pm | 1 | `/pm/punch_recesses`, `/pm/punch_gill`, `/pm/punch_ribbing` |
| `dm_2` | dm | 1 | `/dm/lower`, `/dm/cylindrical_drill` |
| `wt_1` | wt | 1 | `/wt/pick_up_and_transport` |
| `wt_2` | wt | 1 | `/wt/pick_up_and_transport` |
| `hw_1` | hw | 1 | `/hw/human_review` |

**Shop floor pattern:** Resources with suffix `_1` and `_2` denote two shop floors. Most variants route through one shop floor for processing (either `_1` or `_2` machines), with `hbw_2` handling initial unloading and `hbw_1` handling final storage.

## 4. Variant Routing

### 4.1 Complete Variants (High Confidence)

**WF_101** (probability: 0.1333, 1 complete / 2 total)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport || /ov/burn → /ov/temper → /mm/mill → /mm/deburr
  → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
  → /hbw/store
```
- Early exit: 50% after `/hw/human_review` (step 12)
- Resources: hbw_2, vgr_2, hbw_2, vgr_1, ov_1, ov_1, mm_1, mm_1, sm_1, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**WF_102** (probability: 0.1333, 1 complete / 2 total)
```
/hbw/unload → /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/drill
  → /sm/transport → /dm/lower → /hbw/store_empty_bucket
  → /vgr/pick_up_and_transport || /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
  → /hbw/store
```
- Early exit: 50% after `/hw/human_review` (step 10)
- Resources: hbw_2, vgr_2, wt_2, mm_2, sm_2, dm_2, hbw_2, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**WF_1106** (probability: 0.1333, 1 complete / 2 total)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
  → /hbw/get_empty_bucket → /mm/transport_from_to → /sm/transport → /dm/cylindrical_drill
  → /vgr/pick_up_and_transport → /hw/human_review
  → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
  → /hbw/store
```
- Early exit: 50% after `/vgr/pick_up_and_transport` (step 9)
- Resources: hbw_2, vgr_2, ov_2, wt_2, hbw_1, mm_2, sm_2, dm_2, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

### 4.2 Incomplete Variants (Low Confidence — No Complete Cases)

| Variant | Probability | Steps | Early Exit | Key Activities |
|---|---|---|---|---|
| **WF_103** | 0.1333 | 14 | 100% (after step 13 or 14) | burn, temper, mill, deburr, punch_recesses |
| **WF_104** | 0.0667 | 15 | 100% (after step 15) | burn, mill, deburr, punch_gill (starts at vgr, no hbw/unload) |
| **WF_105** | 0.1333 | 12 | 100% (after step 9 or 12) | burn, deburr, sort (no mill) |
| **WF_108** | 0.0667 | 13 | 100% (after step 13) | burn, drill, deburr, sort |
| **WF_109** | 0.0667 | 14 | 100% (after step 14) | burn, temper, mill, deburr, punch_ribbing |
| **WF_1107** | 0.1333 | 13 | 100% (after step 3 or 13) | burn, drill, punch_ribbing |

**Common pattern across variants:**
1. Start: `/hbw/unload` (except WF_104 which starts at `/vgr/pick_up_and_transport`)
2. Transport via `/vgr/pick_up_and_transport`
3. Store empty bucket at `/hbw/store_empty_bucket` (most variants)
4. Processing phase: `/ov/burn` (all), optional `/ov/temper`, machining (`/mm/*`), punching (`/pm/*`)
5. Quality check: `/hw/human_review`
6. End: `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` (only complete cases)

## 5. Early Exits

Early exits are cases that stop mid-process well inside the observation window (not truncation).

| Variant | Early Exit Probability | Exit Point(s) | After N Steps |
|---|---|---|---|
| WF_101 | 0.50 | `/hw/human_review` (success) | 12 |
| WF_102 | 0.50 | `/hw/human_review` (success) | 10 |
| WF_103 | 1.00 | `/vgr/pick_up_and_transport` (failure), `/hbw/get_empty_bucket` (success) | 13, 14 |
| WF_104 | 1.00 | `/vgr/pick_up_and_transport` (failure) | 15 |
| WF_105 | 1.00 | `/vgr/pick_up_and_transport` (success), `/hw/human_review` (success) | 9, 12 |
| WF_108 | 1.00 | `/hbw/get_empty_bucket` (success) | 13 |
| WF_109 | 1.00 | `/hbw/get_empty_bucket` (success) | 14 |
| WF_1106 | 0.50 | `/vgr/pick_up_and_transport` (failure) | 9 |
| WF_1107 | 1.00 | `/hbw/get_empty_bucket` (success), `/hbw/store_empty_bucket` (success) | 3, 13 |

**Interpretation:** Early exits occur primarily after `/hw/human_review` (quality gate rejection) or at transport steps. The high early exit rate for incomplete variants (100%) reflects the small sample size and the fact that no case of these variants reached `/hbw/store` in this window.

## 6. Queue Disciplines

### 6.1 hbw (High-Bay Warehouse) — **Activity Priority**

| Rule | Agreement |
|---|---|
| activity_priority | **97.1%** |
| case_age | 82.4% |
| most_progressed | 58.3% |
| FIFO | 55.9% |
| LIFO | 44.1% |

**Priority order (highest → lowest):**
1. `/hbw/store` (final storage — highest priority)
2. `/hbw/store_empty_bucket`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (initial unloading — lowest priority)

**Evidence:** 34 decision points, 15 mixed-activity points. FIFO is clearly rejected. The dominant overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences).

**Modelling:** Use `simpy.PriorityResource` for hbw resources with the above activity priority order.

### 6.2 vgr (Vertical Gantry Robot) — **FIFO**

| Rule | Agreement |
|---|---|
| FIFO | **100%** |
| activity_priority | 100% |

**Evidence:** 10 decision points, 0 mixed-activity points. FIFO is consistent.

### 6.3 Other Resource Classes

No contention observed at `mm`, `ov`, `sm`, `pm`, `dm`, `wt`, `hw` resources (waiting time is 100% extraneous — resource idle while case waits). FIFO is the default assumption for these classes.

## 7. Waiting Time Decomposition

| Resource Class | N Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| **hbw** | 46 | 289.0 | 18.1% | 17.6% | **64.3%** |
| **vgr** | 55 | 26.4 | 45.6% | 0.0% | 54.4% |
| mm | 21 | 6.2 | 0.0% | 0.0% | 100.0% |
| ov | 18 | 6.2 | 0.0% | 0.0% | 100.0% |
| wt | 14 | 5.5 | 0.0% | 0.0% | 100.0% |
| sm | 15 | 2.7 | 0.0% | 0.0% | 100.0% |
| hw | 14 | 3.9 | 0.0% | 0.0% | 100.0% |
| pm | 5 | 3.2 | 0.0% | 0.0% | 100.0% |
| dm | 4 | 4.1 | 0.0% | 0.0% | 100.0% |

**Overall:** Mean wait 79.1s, P90 wait 139.4s. 64.4% of all waiting is extraneous (resource idle while case waits), indicating that hand-off/transport delays dominate over resource contention. The hbw class is the main bottleneck with mean wait of 289s.

## 8. Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 18 |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| WIP at release (mean ± std) | 5.5 ± 2.995 |
| Completion-triggered (within 5s) | 0% |

**Burst pattern:**
- 7 bursts, mean burst size: 2.57 (range: 1–8)
- Burst IAT: mean 1.6s (within-burst spacing)
- Gap IAT: mean 377.5s (between-burst spacing)
- Gap-to-burst ratio: 237.5

**Modelling guidance:** Model arrivals as a two-regime process: gaps between bursts (~377s mean) and burst sizes (~2.6 cases per burst). Do not use the mixed mean IAT of 134s.

## 9. Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 50% (9/18) |
| Overlapping steps per case (all) | 0.722 |
| Overlapping steps per completed case | 1.667 |
| Share of steps overlapping | 6.8% |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 30.1 |

**Modelling:** Two concurrent pairs are material and modelled:
1. `/hbw/store_empty_bucket` || `/ov/burn` — the next processing step is requested while the bucket is still being stored
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport` — transport is scheduled while storage is still in progress

These represent pipelining where the downstream resource is called before the upstream resource releases. Model with concurrent SimPy processes or by requesting the next resource before releasing the current one.

## 10. Failure Handling

| Failure Code | Count | Meaning |
|---|---|---|
| 418 | 7 | Precondition not met |
| 401 | 1 | Not authorised |

Failed activity instances appear as `lifecycle:state = "failure"` on the complete row. Retries appear as new activity instances (new `identifier:id`) of the same case. The simulation should model retries as new activity instances following the same routing.

## 11. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:

- **window**: t₀, horizon, terminal activity (`/hbw/store`), first activity (`/hbw/unload`)
- **resources**: 15 concrete resources across 9 classes, all capacity 1
- **variants**: 9 variants with routing sequences, per-step resources, early exits, and concurrency flags
- **control_policies**: hbw priority queue, vgr FIFO, open bursty release, intra-case concurrency rules
- **initial_state**: 0 WIP at start, 3 right-censored cases excluded from estimation
- **assumptions**: 10 modelling assumptions documenting low-confidence estimates and design decisions
