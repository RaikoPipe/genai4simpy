# Topology Report — Fischertechnik Lab B

## 1. Dataset Overview

| Metric | Value |
|---|---|
| Activity instances | 461 |
| Cases (workpieces) | 38 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-06-30 15:24:34 → 17:03:18 (~5 944 s) |
| Outcomes | 452 success, 9 failure |

## 2. Censoring Summary

- **Complete cases:** 14 / 38 (36.8%)
- **Right-censored:** 0
- **Left-censored:** 0
- **Incomplete interior (early exits):** 24 cases — these stop mid-process well inside the window and represent real scrap/abandonment, not truncation.
- **Initial WIP at window start:** 0 (no cases in progress)

**Inferred first activity:** `/hbw/unload`
**Inferred terminal activity:** `/hbw/store`

Routing and variant-mix estimates are based on **complete cases only** to avoid truncation bias.

## 3. Resources

15 concrete resources across 9 resource classes. Each resource has capacity 1.

| Resource | Class | Function | Shop Floor |
|---|---|---|---|
| `hbw_1` | hbw | Horizontal Belt Workstation (store/retrieve) | 1 |
| `hbw_2` | hbw | Horizontal Belt Workstation (store/retrieve) | 2 |
| `vgr_1` | vgr | Vertical Gantry Robot (pick & transport) | 1 |
| `vgr_2` | vgr | Vertical Gantry Robot (pick & transport) | 2 |
| `ov_1` | ov | Oven (burn/temper) | 1 |
| `ov_2` | ov | Oven (burn/temper) | 2 |
| `wt_1` | wt | Water Tank (cool transport) | 1 |
| `wt_2` | wt | Water Tank (cool transport) | 2 |
| `mm_1` | mm | Milling Machine (mill/deburr/transport) | 1 |
| `mm_2` | mm | Milling Machine (mill/drill/transport) | 2 |
| `sm_1` | sm | Sorting Machine (sort/transport) | 1 |
| `sm_2` | sm | Sorting Machine (sort/transport) | 2 |
| `dm_2` | dm | Drilling Machine (lower/cylindrical drill) | 2 |
| `pm_1` | pm | Punching Machine (punch gill/recesses/ribbing) | 1 |
| `hw_1` | hw | Human Workstation (review) | 1 |

**Resource sharing pattern:** The lab has two shop floors (`_1` and `_2`). Most resource classes have one instance per floor. The `_2` floor handles initial processing (unload, burn, drill, sort), while `_1` handles finishing (mill, deburr, punch, store). The `vgr` robots bridge both floors. `dm` and `pm` and `hw` have only one instance each.

## 4. Product Variants and Routings

9 variants observed. All start with `/hbw/unload` and (when complete) end with `/hbw/store`.

### Variant Summary

| Variant | Share | Cases | Completed | Early Exit Prob. | Main Seq. Length |
|---|---|---|---|---|---|
| WF_101 | 15.8% | 6 | 2 | 66.7% | 16 steps |
| WF_102 | 13.2% | 5 | 2 | 60.0% | 13 steps |
| WF_103 | 13.2% | 5 | 0 | 100% | 13 steps |
| WF_104 | 13.2% | 5 | 2 | 60.0% | 19 steps |
| WF_105 | 10.5% | 4 | 2 | 50.0% | 14 steps |
| WF_108 | 7.9% | 3 | 2 | 33.3% | 15 steps |
| WF_109 | 10.5% | 4 | 0 | 100% | 13 steps |
| WF_1106 | 10.5% | 4 | 2 | 50.0% | 14 steps |
| WF_1107 | 5.3% | 2 | 2 | 0% | 15 steps |

### Common Routing Pattern

All variants share a common backbone:
1. **Unload** (`hbw_2`) → **Transport** (`vgr_2`) → optional **store empty bucket** (`hbw_2`)
2. **Burn** (`ov_1` or `ov_2`) → optional **temper** (`ov_1`)
3. **Cool transport** (`wt_1` or `wt_2`)
4. **Machining** (mill/drill/deburr on `mm_1`/`mm_2`)
5. **Sorting/transport** (`sm_1`/`sm_2`)
6. Optional **punching** (`pm_1`) or **drilling** (`dm_2`)
7. **Human review** (`hw_1`) — common early exit point
8. **Store empty bucket** (`hbw_1`) → **Transport** (`vgr_1`) → **Store** (`hbw_1`)

### Variant-Specific Activities

| Variant | Unique Activities |
|---|---|
| WF_101 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/sort` |
| WF_102 | `/mm/drill`, `/sm/transport`, `/dm/lower` |
| WF_103 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_recesses` |
| WF_104 | `/mm/mill`, `/sm/sort`, `/mm/deburr`, `/sm/transport`, `/pm/punch_gill` |
| WF_105 | `/mm/deburr`, `/sm/sort` |
| WF_108 | `/mm/drill`, `/mm/deburr`, `/sm/sort` |
| WF_109 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_ribbing` |
| WF_1106 | `/mm/mill`, `/sm/transport`, `/dm/cylindrical_drill` |
| WF_1107 | `/mm/transport_from_to`, `/sm/transport`, `/pm/punch_ribbing` |

### Early Exits

Early exits are very common — 24 of 38 cases (63.2%) never reach `/hbw/store`. The most common early exit point is `/hw/human_review` (cases stop after successful review, likely scrapped or sent elsewhere). Other early exit points include `/ov/burn`, `/sm/sort`, `/dm/cylindrical_drill`, and initial failures at `/hbw/unload` or `/vgr/pick_up_and_transport`.

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Priority** (NOT FIFO) | FIFO agreement: 50% over 66 decisions. Best rule: `case_age` (98.5%). Learned priority order: `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | FIFO agreement: 100% over 21 decisions |
| All others | FIFO (default) | No contention observed (0 decision points) |

**Key finding:** The hbw resources serve multiple activity types and prioritize completing cases (`/hbw/store`) over starting new ones (`/hbw/unload`). This is a deliberate priority policy, not FIFO.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0% | 50.5% |
| All others | ≤6.0 | 0% | 0% | 100% |

- **hbw** is the main bottleneck: mean wait 144.8s, with significant contention (27.5%) and prioritization effects (28.3%).
- **vgr** shows moderate contention (49.5%) but no prioritization — consistent with FIFO.
- All other resources have negligible waiting; delays are extraneous (hand-off/transport time).

### 5.3 Release Control

- **Verdict:** Open (bursty releases)
- **Max WIP:** 9; **Time-averaged WIP:** 5.91
- **Arrival pattern:** Two-regime — bursts of 2.7 cases (mean) spaced ~2.4s apart, separated by gaps of ~395s
- **Completion-triggered:** Only 2.6% of releases within 5s of completion (below chance). Not completion-triggered.
- **14 bursts** observed, sizes ranging from 1 to 9 cases.

### 5.4 Intra-Case Concurrency

68.4% of cases show at least one overlapping step pair. Mean 1.57 overlapping steps per completed case.

**Top concurrent pairs:**

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

These overlaps are physically plausible: while the hbw is storing/retrieving a bucket, the vgr robot can already be preparing the next transport, and the oven can start burning in parallel. The model uses 5 concurrent step pairs.

## 6. Spec Sections Written

The following spec sections have been written from the discovery evidence:

- **`window`**: t0 = 2021-06-30T15:24:34.013477+00:00, horizon = 5943.7s, terminal = `/hbw/store`, first = `/hbw/unload`
- **`resources`**: 15 resources, 9 classes, all capacity 1
- **`variants`**: 9 variants with full routing sequences, resource assignments, early exit probabilities, and concurrent step flags
- **`control_policies`**: hbw priority queue, vgr FIFO, open bursty release, 5 concurrent pairs
- **`initial_state`**: WIP = 0, no excluded cases

No deviations from evidence were found (`check_spec_against_evidence` returned 0 deviations).

## 7. Assumptions

1. All resources have capacity 1 (single-server queues).
2. Resource classes with no contention (dm, hw, mm, ov, pm, sm, wt) default to FIFO discipline.
3. Variants WF_103 and WF_109 have no complete cases; their routings are based on the longest observed partial sequences.
4. Early exits at `/hw/human_review` represent scrap/abandonment decisions, not window truncation.
5. Bursty release pattern is modeled as "open" — the gap/burst structure is noted but not encoded as a controlled release policy.
6. The `_1`/`_2` suffix denotes shop floor location; routing between floors is handled by `vgr` robots.
