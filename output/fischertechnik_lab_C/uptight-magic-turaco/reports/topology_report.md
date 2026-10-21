# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Metric | Value |
|---|---|
| Source | `eventlog.parquet` |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-01 18:48:23 → 20:19:25 (~5,462 s) |
| Failed instances | 5 (1.3%) |

## 2. Observation Window & Censoring

- **Window start (t₀):** 2021-07-01T18:48:23.227456+00:00
- **Horizon:** 5,461.5 s
- **First activity:** `/hbw/unload`
- **Terminal activity:** `/hbw/store`
- **Right-censored cases:** 0
- **Left-censored cases:** 0
- **Initial WIP at window start:** 0

**Incomplete interior cases:** 24 of 37 cases end inside the window without reaching `/hbw/store`. These are **early exits** (scrap/abandonment), not window truncation. Only **13 cases** are complete. Routing and variant-mix estimates use complete cases only.

## 3. Resources

15 concrete resources across 9 resource classes. All have capacity 1 (single-server queues).

| Resource | Class | Capacity | Shop Floor |
|---|---|---|---|
| `dm_2` | dm (drill mill) | 1 | 2 |
| `hbw_1` | hbw (horizontal band warehouse) | 1 | 1 |
| `hbw_2` | hbw (horizontal band warehouse) | 1 | 2 |
| `hw_1` | hw (human workstation) | 1 | 1 |
| `mm_1` | mm (milling machine) | 1 | 1 |
| `mm_2` | mm (milling machine) | 1 | 2 |
| `ov_1` | ov (oven) | 1 | 1 |
| `ov_2` | ov (oven) | 1 | 2 |
| `pm_1` | pm (punch machine) | 1 | 1 |
| `sm_1` | sm (sorting machine) | 1 | 1 |
| `sm_2` | sm (sorting machine) | 1 | 2 |
| `vgr_1` | vgr (vertical gripper robot) | 1 | 1 |
| `vgr_2` | vgr (vertical gripper robot) | 1 | 2 |
| `wt_1` | wt (wrist transporter) | 1 | 1 |
| `wt_2` | wt (wrist transporter) | 1 | 2 |

**Shop floor pattern:** Initial processing (unload, store_empty_bucket) always uses shop floor 2 resources (`hbw_2`, `vgr_2`, `ov_2`, `mm_2`, `sm_2`, `wt_2`, `dm_2`). Final processing (human review, get_empty_bucket, store) uses shop floor 1 (`hw_1`, `hbw_1`, `vgr_1`).

## 4. Product Variants & Routing

9 variants discovered. Variant mix from **all cases** (for arrival modelling):

| Variant | Share (all) | Share (complete) | Steps | Early Exit Prob. |
|---|---|---|---|---|
| WF_1106 | 16.2% | 7.7% | 14 | 83.3% |
| WF_102 | 13.5% | 15.4% | 14 | 60.0% |
| WF_103 | 13.5% | 15.4% | 17 | 60.0% |
| WF_101 | 10.8% | 15.4% | 16 | 50.0% |
| WF_105 | 10.8% | 15.4% | 14 | 50.0% |
| WF_1107 | 10.8% | 7.7% | 14 | 75.0% |
| WF_104 | 8.1% | — | 23 | 100% |
| WF_108 | 8.1% | 7.7% | 15 | 66.7% |
| WF_109 | 8.1% | 15.4% | 17 | 33.3% |

### Variant Routing Summaries (from complete cases)

**WF_101** (16 steps): unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store

**WF_102** (14 steps): unload → vgr → store_empty_bucket → burn → wt → drill → sm_transport → lower → vgr → human_review → get_empty_bucket → vgr → vgr → store

**WF_103** (17 steps): unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_recesses → vgr → human_review → get_empty_bucket → vgr → vgr → store

**WF_104** (23 steps, no complete cases): longest partial sequence; includes repeated burn/mill/sort cycles. All 3 cases exit early.

**WF_105** (14 steps): unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store

**WF_108** (15 steps): unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store

**WF_109** (17 steps): unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store

**WF_1106** (14 steps): unload → vgr → store_empty_bucket → burn → wt → mm_transport → sm_transport → dm_drill → vgr → human_review → vgr → get_empty_bucket → vgr → store

**WF_1107** (14 steps): unload → vgr → store_empty_bucket → vgr → burn → mm_transport → sm_transport → punch_gill → vgr → human_review → get_empty_bucket → vgr → vgr → store

### Common Routing Pattern

All variants share a common backbone:
1. **Entry phase (shop floor 2):** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing phase:** variant-specific machining (burn, temper, mill, deburr, drill, punch, sort)
3. **Exit phase (shop floor 1):** `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

### Early Exits

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (67%), `/mm/drill` (33%) |
| WF_103 | 60% | `/hw/human_review`, `/vgr/pick_up_and_transport` |
| WF_104 | 100% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_105 | 50% | `/sm/sort` |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_109 | 33.3% | `/mm/deburr` |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/pm/punch_gill`, `/vgr/pick_up_and_transport`, `/hbw/unload` |

## 5. Queue Disciplines

### hbw (Horizontal Band Warehouse) — **PRIORITY**

- **FIFO agreement:** 50.8% (REJECTED)
- **Best rule:** `case_age` (100% agreement), equivalent to `activity_priority`
- **Priority order:** `/hbw/store_empty_bucket` > `/hbw/unload`
- **Evidence:** 122 overtakes where `store_empty_bucket` was chosen over waiting `unload` requests
- **Interpretation:** Storing empty buckets is prioritized over unloading new workpieces. This makes physical sense — clearing the bucket first enables downstream processing.

### vgr (Vertical Gripper Robot) — **FIFO**

- **FIFO agreement:** 100% (15 decision points)
- No overtaking detected.

### Other Resource Classes

No contention detected at dm, hw, mm, ov, pm, sm, wt. All waiting at these resources is extraneous (hand-off/transport delays, not queueing).

## 6. Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0% | 47.1% |
| wt | 6.5 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| mm | 4.8 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |
| dm | 3.0 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |

**Key findings:**
- `hbw/unload` has the highest mean wait (465.1 s) due to priority queuing and extraneous delays
- 52% of overall waiting is extraneous (resource idle while case waits) — hand-off/transport delays dominate
- Only `hbw` and `vgr` show material contention; all other resources are never the bottleneck

## 7. Release Control

- **Verdict:** Open (bursty releases)
- **Max WIP:** 9; **Time-averaged WIP:** 6.07
- **Release pattern:** 12 bursts, mean burst size 3.1
  - Burst IAT: ~2.0 s (within-burst spacing)
  - Gap IAT: ~418.8 s (between-burst spacing)
- **WIP at release:** mean 5.0, median 5.0, range 0–8
- **Completion-triggered:** 10.8% of releases within 5s of completion (3.3× lift over chance), but overall pattern is bursty rather than completion-triggered

## 8. Intra-Case Concurrency

81.1% of cases show at least one overlapping step pair. 10.3% of steps overlap.

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Interpretation:** The next step is requested before the previous one completes. This is physically plausible — e.g., the oven (`/ov/burn`) is pre-heated while the bucket is still being stored. Model these as concurrent processes in SimPy.

## 9. Control Logic Summary

| Aspect | Finding | Evidence |
|---|---|---|
| Queue discipline (hbw) | Priority: store_empty_bucket > unload | case_age 100% vs FIFO 51% |
| Queue discipline (vgr) | FIFO | 100% agreement |
| Queue discipline (others) | No contention | 100% extraneous waiting |
| Release control | Open, bursty (12 bursts, size ~3) | Burst/gap IAT bimodal |
| Intra-case concurrency | 4 overlapping pairs | 81% cases have overlap |
| Early exits | 24/37 cases exit mid-process | Interior completions, not truncation |
| Failure handling | 5 failures (1.3%), retried as new instances | lifecycle:state = "failure" |

## 10. Modelling Assumptions

1. All 15 resources have capacity 1 (single-server queues).
2. hbw uses priority queue: `/hbw/store_empty_bucket` served before `/hbw/unload`.
3. vgr uses FIFO queue discipline.
4. Other resource classes show no contention; waiting is extraneous (hand-off delays).
5. Release pattern is open with bursty arrivals (gap/burst model).
6. 4 intra-case concurrent step pairs are modelled as overlapping processes.
7. Early exits represent real process abandonment, not data truncation.
8. Failed instances are modelled as retries (new activity instances of the same case).
9. Shop floor suffix `_1`/`_2` denotes physical location; routing uses specific instances.
10. WF_104 routing is the longest observed partial sequence (no complete cases).
