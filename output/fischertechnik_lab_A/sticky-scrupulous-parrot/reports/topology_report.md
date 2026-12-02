# Topology Report — Fischertechnik Lab A

## 1. Simulation Window

| Parameter | Value |
|---|---|
| Start (t0) | 2021-07-06 15:08:27.914 UTC |
| Horizon | 3183.2 s (~53 min) |
| End | 2021-07-06 16:01:31.117 UTC |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Resource Topology

15 concrete resources across 9 resource classes, organized in two shop floors:

| Resource | Class | Capacity | Shop Floor | Role |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | 1 | Bucket warehouse (finishing) |
| `hbw_2` | hbw | 1 | 2 | Bucket warehouse (initial) |
| `vgr_1` | vgr | 1 | 1 | Vertical gripper robot (finishing) |
| `vgr_2` | vgr | 1 | 2 | Vertical gripper robot (initial) |
| `ov_1` | ov | 1 | 1 | Oven (burn/temper) |
| `ov_2` | ov | 1 | 2 | Oven (burn) |
| `mm_1` | mm | 1 | 1 | Milling machine (mill/deburr) |
| `mm_2` | mm | 1 | 2 | Milling machine (drill/transport) |
| `sm_1` | sm | 1 | 1 | Sorting/transport machine |
| `sm_2` | sm | 1 | 2 | Sorting/transport machine |
| `wt_1` | wt | 1 | 1 | Water treatment |
| `wt_2` | wt | 1 | 2 | Water treatment |
| `pm_1` | pm | 1 | 1 | Punching machine |
| `dm_2` | dm | 1 | 2 | Drilling machine |
| `hw_1` | hw | 1 | 1 | Human workstation |

**Key structural finding:** Shop floor 2 (`_2`) handles initial processing (unload, first transport, burn, drill), while shop floor 1 (`_1`) handles finishing operations (get bucket, store, human review). The punching machine (`pm_1`) and human workstation (`hw_1`) exist only on shop floor 1.

## 3. Variant Routing

9 product variants (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107), each with probability ~1/9.

### Complete Variants (3 of 9 — verified end-to-end)

| Variant | Steps | Key Activities | Early Exit |
|---|---|---|---|
| **WF_101** | 15 | unload → transport → store_bucket → burn → temper → mill → deburr → sort → human_review → get_bucket → store | 50% after human_review (step 12) |
| **WF_102** | 13 | unload → transport → wt → drill → transport → lower → store_bucket → human_review → get_bucket → store | 50% after human_review (step 10) |
| **WF_1106** | 14 | unload → transport → burn → wt → get_bucket → transport → transport → cyl_drill → human_review → get_bucket → store | 50% after transport (step 9) |

### Partial Variants (6 of 9 — no complete case observed)

| Variant | Steps Observed | Last Activity | Early Exit |
|---|---|---|---|
| **WF_103** | 14 | `/hbw/get_empty_bucket` | 100% (after step 13 or 14) |
| **WF_104** | 15 | `/hbw/get_empty_bucket` | 100% (after step 15) |
| **WF_105** | 12 | `/vgr/pick_up_and_transport` | 100% (after step 9 or 12) |
| **WF_108** | 13 | `/hbw/get_empty_bucket` | 100% (after step 13) |
| **WF_109** | 14 | `/hbw/get_empty_bucket` | 100% (after step 14) |
| **WF_1107** | 13 | `/hbw/get_empty_bucket` | 100% (after step 3 or 13) |

**Common pattern:** All variants start with `/hbw/unload` (except WF_104 which starts mid-process), pass through processing on shop floor 2, transition to shop floor 1 for finishing, and end at `/hbw/store` (complete) or `/hbw/get_empty_bucket` (incomplete).

### Shared Activities Across Variants

| Activity | Variants Using It | Resource(s) |
|---|---|---|
| `/hbw/unload` | 8/9 | hbw_2 |
| `/vgr/pick_up_and_transport` | 9/9 | vgr_1, vgr_2 |
| `/hbw/store_empty_bucket` | 7/9 | hbw_2 |
| `/ov/burn` | 8/9 | ov_1, ov_2 |
| `/hw/human_review` | 8/9 | hw_1 |
| `/hbw/get_empty_bucket` | 8/9 | hbw_1 |
| `/hbw/store` | 3/9 (complete only) | hbw_1 |

## 4. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (early exit) | 12 | All remaining cases |
| Left-censored | 0 | — |

**Impact:** Only 3/18 cases reached the terminal activity `/hbw/store`. Routing for 6 variants is based on partial sequences and may be incomplete. The 12 interior-incomplete cases are modelled as early exits (scrap/abandonment), not window truncation.

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---|---|---|---|---|
| **hbw** | activity_priority | 97.1% | **Yes** (55.9%) | `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO | 100% | No | — |
| Other classes | FIFO (default) | — | No | — |

**Finding:** HBW resources serve finishing activities (`/hbw/store`) before initial activities (`/hbw/unload`), creating a priority queue. This explains 17.6% of hbw waiting time as prioritization (overtaking).

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | 45.6% | 0% | 54.4% |
| mm | 6.2 | 0% | 0% | 100% |
| ov | 6.2 | 0% | 0% | 100% |
| wt | 5.5 | 0% | 0% | 100% |
| sm | 2.7 | 0% | 0% | 100% |
| hw | 3.9 | 0% | 0% | 100% |
| dm | 4.1 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |

**Key finding:** 64% of hbw waiting is "extraneous" — the resource is idle while the case waits. This indicates hand-off/transport delays (vgr transport time between resources) rather than resource contention. Only vgr shows material contention (45.6%).

### 5.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 18 |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| Burst count | 7 |
| Mean burst size | 2.57 |
| Mean gap IAT | 377.5 s |
| Mean burst IAT | 1.6 s |
| Completion-triggered | 0% (no lift over chance) |

**Finding:** Cases arrive in bursts (mean 2.6 cases per burst) separated by long gaps (mean 377 s). No evidence of completion-triggered release or WIP cap control.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 26.5 |

50% of cases show at least one overlapping step pair. The system requests the next resource before the current activity completes (pipelined hand-offs). Modelled as 3 concurrent pairs in the simulation.

## 6. Failure Handling

8 of 192 activity instances (4.2%) failed:
- 7 × HTTP 418 (precondition not met)
- 1 × HTTP 401 (not authorised)

Failed operations are retried as new activity instances of the same case. No variant is exclusively associated with failures.

## 7. Modelling Assumptions

1. Only 3/18 cases are complete; routing for 6 variants is based on partial sequences and may be biased.
2. 12 interior-incomplete cases are modelled as early exits (scrap/abandonment), not window truncation.
3. Variant mix is uniform (1/9 each) based on all 18 cases.
4. HBW uses activity_priority queue; all other resources use FIFO.
5. Release pattern is open with bursty arrivals (7 bursts, mean size 2.57).
6. Intra-case concurrency modelled for 3 overlapping pairs.
7. 64% of hbw waiting is extraneous (hand-off/transport delays).
8. Resources are organized in two shop floors; floor 2 handles initial processing, floor 1 handles finishing.
9. Failures are modelled as retries via new activity instances.
