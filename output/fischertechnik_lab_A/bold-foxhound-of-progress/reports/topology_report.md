# Topology Report — Fischertechnik Lab A

**Generated from:** Phase 2 — Topology & Control-Logic Discovery  
**Observation window:** 2021-07-06T15:08:27.914751+00:00 → +3183.2 s (~53 min)  
**Dataset:** 576 event rows, 192 activity instances, 18 cases, 15 resources, 9 variants

---

## 1 Resource Inventory

The system comprises **15 machines** across **9 resource classes**, each with capacity 1. Machines are distributed across two shop floors (suffix `_1` and `_2`).

| Resource | Class | Shop Floor | Description |
|----------|-------|------------|-------------|
| `hbw_1` | hbw | 1 | Handling Bucket Workstation |
| `hbw_2` | hbw | 2 | Handling Bucket Workstation |
| `vgr_1` | vgr | 1 | Vertical Gantry Robot |
| `vgr_2` | vgr | 2 | Vertical Gantry Robot |
| `mm_1` | mm | 1 | Milling Machine |
| `mm_2` | mm | 2 | Milling Machine |
| `ov_1` | ov | 1 | Oven (burn/temper) |
| `ov_2` | ov | 2 | Oven (burn/temper) |
| `sm_1` | sm | 1 | Sorting Machine |
| `sm_2` | sm | 2 | Sorting Machine |
| `wt_1` | wt | 1 | Work Transport |
| `wt_2` | wt | 2 | Work Transport |
| `dm_2` | dm | 2 | Drill Machine |
| `pm_1` | pm | 1 | Punch Machine |
| `hw_1` | hw | 1 | Human Workstation |

**Key observations:**
- Shop floor 2 has more resources (dm, mm, ov, sm, wt, vgr, hbw) and handles initial processing.
- Shop floor 1 has fewer resources (mm, sm, pm, vgr, hbw, hw) and handles finishing operations.
- Only one drill machine (`dm_2`) and one punch machine (`pm_1`) and one human workstation (`hw_1`) exist.
- The `hbw` class is the bottleneck: 64.4% of overall waiting time is extraneous at hbw, and it uses a priority queue.

---

## 2 Activity Catalog

**20 distinct activities** are observed, grouped by resource class:

| Activity | Resource Class | Description |
|----------|---------------|-------------|
| `/hbw/unload` | hbw | Unload workpiece from bucket |
| `/hbw/store_empty_bucket` | hbw | Store empty bucket after unload |
| `/hbw/get_empty_bucket` | hbw | Retrieve empty bucket for final storage |
| `/hbw/store` | hbw | Store finished workpiece (terminal activity) |
| `/vgr/pick_up_and_transport` | vgr | Vertical gantry robot transport (used between all stations) |
| `/mm/mill` | mm | Milling operation |
| `/mm/deburr` | mm | Deburring operation |
| `/mm/drill` | mm | Drilling operation |
| `/mm/transport_from_to` | mm | Transport between positions |
| `/ov/burn` | ov | Burn/heat treatment |
| `/ov/temper` | ov | Tempering operation |
| `/sm/sort` | sm | Sorting operation |
| `/sm/transport` | sm | Transport at sorting station |
| `/wt/pick_up_and_transport` | wt | Work transport between stations |
| `/dm/lower` | dm | Lowering operation |
| `/dm/cylindrical_drill` | dm | Cylindrical drilling |
| `/pm/punch_gill` | pm | Punch gill pattern |
| `/pm/punch_recesses` | pm | Punch recesses |
| `/pm/punch_ribbing` | pm | Punch ribbing pattern |
| `/hw/human_review` | hw | Human quality review |

---

## 3 Variant Definitions

**9 product variants** (`process_model_id`) are observed. Each variant follows a distinct routing through the system. The variant mix is approximately uniform (1/9 each) based on 18 released cases.

### 3.1 Complete Variants (observed end-to-end)

Only 3 variants have complete cases (reaching `/hbw/store`):

| Variant | Cases | Completed | Steps | Early Exit Prob. | Early Exit Point |
|---------|-------|-----------|-------|-----------------|-----------------|
| `WF_101` | 2 | 1 | 15 | 50% | After `/hw/human_review` (step 12) |
| `WF_102` | 2 | 1 | 13 | 50% | After `/hw/human_review` (step 10) |
| `WF_1106` | 2 | 1 | 14 | 50% | After `/vgr/pick_up_and_transport` (step 9) |

### 3.2 Incomplete Variants (no complete case observed)

| Variant | Cases | Steps (partial) | Early Exit Prob. | Early Exit Point |
|---------|-------|----------------|-----------------|-----------------|
| `WF_103` | 2 | 14 | 100% | After `/vgr/pick_up_and_transport` (step 13) or `/hbw/get_empty_bucket` (step 14) |
| `WF_104` | 1 | 15 | 100% | After `/vgr/pick_up_and_transport` (step 15) |
| `WF_105` | 2 | 12 | 100% | After `/vgr/pick_up_and_transport` (step 9) or `/hw/human_review` (step 12) |
| `WF_108` | 1 | 13 | 100% | After `/hbw/get_empty_bucket` (step 13) |
| `WF_109` | 1 | 14 | 100% | After `/hbw/get_empty_bucket` (step 14) |
| `WF_1107` | 2 | 13 | 100% | After `/hbw/store_empty_bucket` (step 3) or `/hbw/get_empty_bucket` (step 13) |

### 3.3 Routing Summary by Variant

**WF_101** (complete): unload → vgr → store_empty_bucket → vgr → burn → temper → mill → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store

**WF_102** (complete): unload → vgr → wt → drill → sm_transport → lower → store_empty_bucket → vgr → human_review → vgr → get_empty_bucket → vgr → store

**WF_103** (partial): unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_recesses → vgr → human_review → get_empty_bucket

**WF_104** (partial, no initial unload): vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → wt → deburr → sm_transport → punch_gill → vgr → human_review → get_empty_bucket

**WF_105** (partial): unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → get_empty_bucket → vgr

**WF_108** (partial): unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket

**WF_109** (partial): unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_ribbing → vgr → human_review → get_empty_bucket

**WF_1106** (complete): unload → vgr → burn → wt → get_empty_bucket → mm_transport → sm_transport → cylindrical_drill → vgr → human_review → vgr → get_empty_bucket → vgr → store

**WF_1107** (partial): unload → vgr → store_empty_bucket → vgr → burn → wt → drill → sm_transport → punch_ribbing → vgr → human_review → vgr → get_empty_bucket

### 3.4 Common Routing Patterns

All variants share a common structure:
1. **Entry phase:** `/hbw/unload` at `hbw_2` (except WF_104 which starts mid-process)
2. **Transport to shop floor 2:** `/vgr/pick_up_and_transport` at `vgr_2`
3. **Processing phase:** Variant-specific sequence of machining, heat treatment, sorting, and punching operations
4. **Quality gate:** `/hw/human_review` at `hw_1` (all variants that reach this far)
5. **Exit phase:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` at `hbw_1` (only complete cases)

---

## 4 Routing Logic

### 4.1 Shop Floor Segregation
- **Shop floor 2** (`*_2` resources): Initial processing — unload, burn, drill, mill, sort
- **Shop floor 1** (`*_1` resources): Finishing operations — deburr, punch, human review, final storage
- Transport between floors is handled by `vgr` and `wt` resources

### 4.2 Resource Assignment by Step Position
- First step (`/hbw/unload`): always `hbw_2`
- Second step (`/vgr/pick_up_and_transport`): always `vgr_2`
- Processing steps: distributed across `mm`, `ov`, `sm`, `wt`, `dm`, `pm` on both shop floors
- Final steps (`/hbw/get_empty_bucket`, `/hbw/store`): always `hbw_1`
- Human review: always `hw_1`

### 4.3 Early Exits
12 of 18 cases (67%) exit before reaching `/hbw/store`. Early exits occur at:
- After `/hw/human_review` — case rejected at quality gate (most common)
- After `/vgr/pick_up_and_transport` — transport failure or system error
- After `/hbw/get_empty_bucket` — incomplete exit phase
- After `/hbw/store_empty_bucket` — very early exit (WF_1107)

---

## 5 Queue Disciplines

### 5.1 hbw (Handling Bucket Workstation) — **Activity Priority**
- **FIFO agreement:** 55.9% (rejected)
- **Best rule:** Activity priority at 97.1% agreement
- **Priority order:** `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`
- **Evidence:** 34 decision points, 15 with mixed activities
- **Interpretation:** Completed cases (`/hbw/store`) are prioritized over new entries (`/hbw/unload`), ensuring finished workpieces exit the system first.

### 5.2 vgr (Vertical Gantry Robot) — **FIFO**
- **FIFO agreement:** 100% over 10 decision points
- **Interpretation:** Standard first-in-first-out transport queue.

### 5.3 All Other Resource Classes — **FIFO (default)**
No contention was observed at `mm`, `ov`, `sm`, `wt`, `dm`, `pm`, or `hw` resources. All waiting at these resources is extraneous (resource idle while case waits), indicating hand-off/transport delays rather than queueing.

---

## 6 Waiting Time Decomposition

| Resource Class | N Steps | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------|--------------|-------------|------------|---------------|------------|
| hbw | 46 | 289.0 | 923.6 | 18.1% | 17.6% | 64.3% |
| vgr | 55 | 26.4 | 78.7 | 45.6% | 0.0% | 54.4% |
| mm | 21 | 6.2 | 8.9 | 0.0% | 0.0% | 100.0% |
| ov | 18 | 6.2 | 9.5 | 0.0% | 0.0% | 100.0% |
| wt | 14 | 5.5 | 6.8 | 0.0% | 0.0% | 100.0% |
| sm | 15 | 2.7 | 3.0 | 0.0% | 0.0% | 100.0% |
| hw | 14 | 3.9 | 7.5 | 0.0% | 0.0% | 100.0% |
| dm | 4 | 4.1 | 5.4 | 0.0% | 0.0% | 100.0% |
| pm | 5 | 3.2 | 4.7 | 0.0% | 0.0% | 100.0% |

**Overall:** Mean wait 79.1s, P90 wait 139.4s. 64.4% extraneous, 20.2% contention, 15.4% prioritization.

**Key finding:** The majority of waiting time (64.4%) is extraneous — the resource is idle while the case waits. This indicates that delays are caused by hand-off/transport between stations, not by resource contention. The `hbw` class is the primary bottleneck with mean wait of 289s.

---

## 7 Release Control

**Verdict: Open (bursty releases)**

- **18 releases** observed over the 3183s window
- **Max WIP:** 12, **Time-averaged WIP:** 7.09
- **Release pattern:** 7 bursts with mean size 2.57 cases
  - Burst inter-arrival time: ~1.6s (cases within a burst arrive rapidly)
  - Gap inter-arrival time: ~377.5s (long gaps between bursts)
- **Completion-triggered release:** 0% of releases occur within 30s of a completion (no evidence of completion-triggered release)
- **WIP cap:** No clear WIP cap detected (WIP at release ranges from 0 to 11)

**Interpretation:** Cases are released in bursts (likely batch loading), not continuously. The system does not use a WIP cap or completion-triggered release mechanism.

---

## 8 Intra-Case Concurrency

**50% of cases** exhibit overlapping steps (intra-case parallelism).

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|--------------|-----------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` | `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 1 | 30.1 |
| `/wt/pick_up_and_transport` | `/hbw/get_empty_bucket` | 1 | 4.6 |

**Interpretation:** The next step of a case is often requested before the previous step completes. The most common pattern is `/hbw/store_empty_bucket` overlapping with subsequent processing steps — the bucket is being stored while the workpiece is already being routed to the next station. This is physically plausible: the system initiates the next transport while the current operation is still finishing.

**Modelling implication:** These concurrent pairs must be modelled as parallel processes, not strictly sequential steps.

---

## 9 Censoring Summary

| Category | Count | Cases |
|----------|-------|-------|
| Complete (reached `/hbw/store`) | 3 | WF_101_30, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (early exit) | 12 | All remaining cases |
| Left-censored (started before window) | 0 | — |

**Impact:** Only 3 complete cases are available for routing estimation. Routing for 6 of 9 variants is based on partial (incomplete) sequences. Right-censored cases are excluded from routing estimation.

---

## 10 Control Policies Summary

| Policy | Setting | Evidence |
|--------|---------|----------|
| Queue discipline (hbw) | Activity priority: store > store_empty_bucket > get_empty_bucket > unload | 97.1% agreement, FIFO rejected (55.9%) |
| Queue discipline (vgr) | FIFO | 100% agreement |
| Queue discipline (other) | FIFO (default) | No contention observed |
| Release rule | Open (bursty) | 7 bursts, mean size 2.57, no WIP cap |
| Intra-case concurrency | 3 concurrent pairs | 50% of cases have overlapping steps |
| Early exits | Modelled per variant | 67% of cases exit before completion |

---

## 11 Open Questions and Limitations

1. **Small sample size:** Only 18 cases and 3 complete cases limit the confidence in routing estimates. The uniform variant mix (1/9 each) may not reflect the true long-run distribution.
2. **Incomplete variant routings:** 6 of 9 variants have no complete case. Their routing sequences are based on the longest observed partial path and may miss final steps.
3. **Early exit semantics:** It is unclear whether early exits represent scrap/rejection, system failures, or simply cases that have not yet completed within the observation window. The high early exit rate (67%) warrants investigation.
4. **WF_104 missing initial step:** WF_104 cases lack `/hbw/unload`, suggesting they entered the system mid-process. This may indicate a different entry point or data collection gap.
5. **Extraneous waiting:** 64.4% of waiting time occurs while resources are idle. This suggests the simulation should model transport/hand-off delays explicitly rather than relying on resource contention.
6. **Failure handling:** 8 of 192 activity instances failed (418 precondition, 401 unauthorized). Failed operations are retried. The simulation should model retry logic.
