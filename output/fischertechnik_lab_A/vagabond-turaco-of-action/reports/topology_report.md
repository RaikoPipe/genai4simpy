# Topology Report — Fischertechnik Lab A (vagabond-turaco-of-action)

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (`t0`) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (first → terminal) | 3 | WF_101_30, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (early exit) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored | 0 | — |
| Initial WIP | 0 | — |

**Key finding:** Only 3/18 cases reach the terminal activity `/hbw/store`. The 12 incomplete-interior cases are genuine early exits (scrap/abandonment), not window truncation. Right-censored cases are excluded from routing estimation.

## 3. Resources

15 concrete machines across 9 resource classes, each with capacity 1:

| Resource | Class | Shop Floor |
|---|---|---|
| `hbw_1` | hbw | 1 |
| `hbw_2` | hbw | 2 |
| `vgr_1` | vgr | 1 |
| `vgr_2` | vgr | 2 |
| `ov_1` | ov | 1 |
| `ov_2` | ov | 2 |
| `mm_1` | mm | 1 |
| `mm_2` | mm | 2 |
| `sm_1` | sm | 1 |
| `sm_2` | sm | 2 |
| `wt_1` | wt | 1 |
| `wt_2` | wt | 2 |
| `pm_1` | pm | 1 |
| `dm_2` | dm | 2 |
| `hw_1` | hw | 1 |

**Resource class glossary:**
- `hbw` — Hot Bucket Workstation (material handling, bucket operations)
- `vgr` — Vertical Gantry Robot (pick-up and transport)
- `ov` — Oven (burn, temper)
- `mm` — Milling Machine (mill, deburr, drill, transport)
- `sm` — Sorting Machine (sort, transport)
- `wt` — Wheel Transporter (pick-up and transport)
- `pm` — Punch Machine (punch recesses, punch gill, punch ribbing)
- `dm` — Drilling Machine (lower, cylindrical_drill)
- `hw` — Human Workstation (human_review)

## 4. Product Variants and Routing

9 variants observed, uniformly distributed (each ~11.1% of all cases). Only 3 variants have complete cases for definitive routing.

### 4.1 Complete Variants (high confidence)

**WF_101** (probability: 0.1333, 15 steps, early exit p=0.5 after step 12)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport [concurrent] → /ov/burn → /ov/temper
→ /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport
→ /hbw/get_empty_bucket [concurrent] → /vgr/pick_up_and_transport → /hbw/store
```
Resources: hbw_2, vgr_2, hbw_2, vgr_1, ov_1, ov_1, mm_1, mm_1, sm_1, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**WF_102** (probability: 0.1333, 13 steps, early exit p=0.5 after step 10)
```
/hbw/unload → /vgr/pick_up_and_transport → /wt/pick_up_and_transport
→ /mm/drill → /sm/transport → /dm/lower → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport [concurrent] → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket [concurrent]
→ /vgr/pick_up_and_transport → /hbw/store
```
Resources: hbw_2, vgr_2, wt_2, mm_2, sm_2, dm_2, hbw_2, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

**WF_1106** (probability: 0.1333, 14 steps, early exit p=0.5 after step 9)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /hbw/get_empty_bucket → /mm/transport_from_to → /sm/transport
→ /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket [concurrent]
→ /vgr/pick_up_and_transport → /hbw/store
```
Resources: hbw_2, vgr_2, ov_2, wt_2, hbw_1, mm_2, sm_2, dm_2, vgr_1, hw_1, vgr_1, hbw_1, vgr_1, hbw_1

### 4.2 Incomplete Variants (low confidence — longest observed partial sequences)

| Variant | Probability | Steps | Early Exit | Key Activities |
|---|---|---|---|---|
| WF_103 | 0.1333 | 14 | p=1.0 (after 13 or 14) | /ov/burn, /ov/temper, /mm/mill, /mm/deburr, /pm/punch_recesses |
| WF_104 | 0.0667 | 15 | p=1.0 (after 15) | /ov/burn, /mm/mill, /mm/deburr, /pm/punch_gill |
| WF_105 | 0.1333 | 12 | p=1.0 (after 9 or 12) | /ov/burn, /mm/deburr, /sm/sort |
| WF_108 | 0.0667 | 13 | p=1.0 (after 13) | /ov/burn, /mm/drill, /mm/deburr, /sm/sort |
| WF_109 | 0.0667 | 14 | p=1.0 (after 14) | /ov/burn, /ov/temper, /mm/mill, /mm/deburr, /pm/punch_ribbing |
| WF_1107 | 0.1333 | 13 | p=1.0 (after 3 or 13) | /ov/burn, /mm/drill, /pm/punch_ribbing |

**Common pattern:** All variants start with `/hbw/unload` (except WF_104 which starts mid-process), use `/vgr/pick_up_and_transport` for material handling between stations, pass through `/hw/human_review`, and end with `/hbw/store` (complete) or `/hbw/get_empty_bucket` (early exit).

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---|---|---|---|---|
| `hbw` | activity_priority | 97.1% | **Yes** (55.9%) | /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload |
| `vgr` | FIFO | 100% | No | — |
| Other classes | FIFO (default) | — | Insufficient data | — |

**Evidence:** 34 decision points at `hbw` resources. The learned priority order strongly favors completion activities (`/hbw/store`) over intake activities (`/hbw/unload`). Top overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences).

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| `hbw` | 289.0 | 18.1% | 17.6% | **64.3%** |
| `vgr` | 26.4 | 45.6% | 0.0% | 54.4% |
| `mm` | 6.2 | 0.0% | 0.0% | 100% |
| `ov` | 6.2 | 0.0% | 0.0% | 100% |
| `wt` | 5.5 | 0.0% | 0.0% | 100% |
| `sm` | 2.7 | 0.0% | 0.0% | 100% |
| `hw` | 3.9 | 0.0% | 0.0% | 100% |
| `pm` | 3.2 | 0.0% | 0.0% | 100% |
| `dm` | 4.1 | 0.0% | 0.0% | 100% |

**Key finding:** 64% of overall waiting is "extraneous" — the resource is idle while the case waits. This indicates hand-off/transport delays dominate, not resource contention. Only `vgr` shows material contention (45.6%), consistent with it being the shared transport resource. The `hbw` class shows both contention (18.1%) and prioritization (17.6%), consistent with its non-FIFO queue discipline.

### 5.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| Number of bursts | 7 |
| Mean burst size | 2.57 |
| Mean burst IAT | 1.59 s |
| Mean gap IAT | 377.46 s |
| Completion-triggered share | 0% |

**Key finding:** Arrivals come in bursts (7 bursts, mean size 2.57) separated by long gaps (mean 377 s). No completion-triggered release pattern detected. Model as an open arrival stream with burst/gap structure.

### 5.4 Intra-Case Concurrency

50% of cases exhibit overlapping steps (mean 0.72 overlapping steps per case). Top concurrent pairs:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |

**Interpretation:** The next step is requested before the previous one completes, consistent with pipelined operations (e.g., requesting the oven while the bucket is still being stored). Modelled as 3 concurrent pairs in the spec.

## 6. Early Exits

12 of 18 cases (67%) exit before reaching `/hbw/store`. Early exit points:

| Variant | Exit Probability | Exit After (steps) | Exit Activity |
|---|---|---|---|
| WF_101 | 0.5 | 12 | /hw/human_review |
| WF_102 | 0.5 | 10 | /hw/human_review |
| WF_103 | 1.0 | 13, 14 | /vgr/pick_up_and_transport, /hbw/get_empty_bucket |
| WF_104 | 1.0 | 15 | /vgr/pick_up_and_transport |
| WF_105 | 1.0 | 9, 12 | /vgr/pick_up_and_transport, /hw/human_review |
| WF_108 | 1.0 | 13 | /hbw/get_empty_bucket |
| WF_109 | 1.0 | 14 | /hbw/get_empty_bucket |
| WF_1106 | 0.5 | 9 | /vgr/pick_up_and_transport |
| WF_1107 | 1.0 | 3, 13 | /hbw/store_empty_bucket, /hbw/get_empty_bucket |

**Interpretation:** Early exits cluster around `/hw/human_review` (quality gate rejection) and `/hbw/get_empty_bucket` (process termination). These represent scrap/abandonment events, not window truncation.

## 7. Failures and Retries

8 of 192 activity instances (4.2%) failed:
- 7 failures with status 418 (precondition not met)
- 1 failure with status 401 (not authorised)

Retries appear as new activity instances of the same case. Variants with failures: WF_103 (3), WF_104 (1), WF_105 (1), WF_109 (1), WF_1106 (1).

## 8. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:
- **window**: t0, horizon, terminal/first activities
- **resources**: 15 machines, 9 classes, capacity 1 each
- **variants**: 9 variants with routing, resource assignments, early exits, concurrency flags
- **control_policies**: hbw priority queue, vgr FIFO, bursty open release, 3 concurrent pairs
- **initial_state**: 0 WIP, 3 right-censored cases excluded
- **assumptions**: 10 modelling assumptions documented

## 9. Confidence Notes

- **High confidence:** Resource inventory, queue discipline at hbw/vgr, release pattern, concurrency pairs, censoring classification
- **Medium confidence:** Complete variant routings (WF_101, WF_102, WF_1106) — based on 1 complete case each
- **Low confidence:** Incomplete variant routings (WF_103, WF_104, WF_105, WF_108, WF_109, WF_1107) — based on longest observed partial sequences; actual full routing may include additional steps after the observed endpoint
