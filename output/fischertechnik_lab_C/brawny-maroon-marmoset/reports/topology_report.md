# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Attribute | Value |
|---|---|
| Source | `eventlog.parquet` (cleaned) |
| Observation window | 2021-07-01 18:48:23 → 20:19:25 UTC (~91 min, 5,462 s) |
| Activity instances | 379 (3 lifecycle rows each: scheduled → start → complete) |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Failed instances | 5 / 379 (1.3%) |

---

## 2. Censoring & Data Quality

| Metric | Value |
|---|---|
| Complete cases (reached `/hbw/store`) | 13 / 37 (35.1%) |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete interior (stopped mid-process) | 24 cases |
| Initial WIP at window start | 0 |

**Key finding:** 24 cases end inside the window without reaching the terminal activity `/hbw/store`. These are **not** window truncation — they represent real early exits (scrap, abandonment, or process failures). Routing and variant-mix estimates use only the 13 complete cases.

---

## 3. Resources

### 3.1 Resource Inventory

| Resource | Class | Shop Floor | Capacity | Role |
|---|---|---|---|---|
| `hbw_1` | hbw | Floor 1 | 1 | Horizontal band saw (finishing) |
| `hbw_2` | hbw | Floor 2 | 1 | Horizontal band saw (initial processing) |
| `vgr_1` | vgr | Floor 1 | 1 | Vertical gantry robot (finishing transport) |
| `vgr_2` | vgr | Floor 2 | 1 | Vertical gantry robot (initial transport) |
| `mm_1` | mm | Floor 1 | 1 | Milling machine (finishing) |
| `mm_2` | mm | Floor 2 | 1 | Milling machine (initial processing) |
| `ov_1` | ov | Floor 1 | 1 | Oven (finishing) |
| `ov_2` | ov | Floor 2 | 1 | Oven (initial processing) |
| `sm_1` | sm | Floor 1 | 1 | Sorting machine (finishing) |
| `sm_2` | sm | Floor 2 | 1 | Sorting machine (initial processing) |
| `wt_1` | wt | Floor 1 | 1 | Water treatment (finishing) |
| `wt_2` | wt | Floor 2 | 1 | Water treatment (initial processing) |
| `dm_2` | dm | Floor 2 | 1 | Drill machine (initial processing) |
| `pm_1` | pm | Floor 1 | 1 | Punch machine (finishing) |
| `hw_1` | hw | Floor 1 | 1 | Human workstation (finishing) |

### 3.2 Shop Floor Structure

The system has **two distinct shop floors**:

- **Floor 2** (`*_2`): Initial processing — unloading, first transport, burn, initial machining
- **Floor 1** (`*_1`): Finishing — milling, deburring, sorting, human review, final storage

**`vgr` (vertical gantry robot)** is the only resource class that bridges both floors, with `vgr_2` handling initial transport and `vgr_1` handling finishing transport.

**`hbw`** has instances on both floors: `hbw_2` for initial unloading/storing, `hbw_1` for final bucket handling and storage.

---

## 4. Product Variants & Routing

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

### 4.2 Routing Sequences (Complete Cases Only)

All variants share a common pattern:
1. **Initial phase (Floor 2):** `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing phase:** Variant-specific machining/heat treatment steps
3. **Finishing phase (Floor 1):** `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

#### WF_101 (16 steps, 2 complete)
```
unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_102 (14 steps, 2 complete)
```
unload → vgr → store_empty_bucket → burn → wt → drill → sm_transport → lower → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
Resources: hbw_2 → vgr_2(60%)/vgr_1(40%) → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_103 (17 steps, 2 complete)
```
unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_recesses → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_104 (23 steps, 0 complete — partial sequence only)
Longest observed partial sequence; no complete cases. Contains repeated processing cycles (burn → wt → mill → sort → vgr → vgr).

#### WF_105 (14 steps, 2 complete)
```
unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

#### WF_108 (15 steps, 1 complete)
```
unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → mm_2 → sm_2 → vgr_2 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

#### WF_109 (17 steps, 2 complete)
```
unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sm_transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → wt_1 → mm_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

#### WF_1106 (14 steps, 1 complete)
```
unload → vgr → store_empty_bucket → burn → wt → mm_transport → sm_transport → dm_drill → vgr → human_review → vgr → get_empty_bucket → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

#### WF_1107 (14 steps, 1 complete)
```
unload → vgr → store_empty_bucket → vgr → burn → mm_transport → sm_transport → punch_gill → vgr → human_review → get_empty_bucket → vgr → vgr → store
```
Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → hbw_1 → vgr_1 → vgr_1 → hbw_1

### 4.3 Early Exits

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (67%), `/mm/drill` (33%) |
| WF_103 | 60% | `/hw/human_review` (33%), `/vgr/pick_up_and_transport` (33%) |
| WF_104 | 100% | `/vgr/pick_up_and_transport` (33%), `/sm/sort` (33%), `/vgr` failure (33%) |
| WF_105 | 50% | `/sm/sort` (100%) |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport` (50%), `/sm/sort` (50%) |
| WF_109 | 33.3% | `/mm/deburr` (100%) |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/pm/punch_gill` (33%), `/vgr` failure (33%), `/hbw/unload` (33%) |

---

## 5. Control Policies

### 5.1 Queue Discipline

| Resource Class | Rule | Evidence |
|---|---|---|
| **hbw** | **Priority** (not FIFO) | FIFO agreement: 50.8% over 65 decisions. Best rule: `case_age` (100%). Priority order: `/hbw/store_empty_bucket` > `/hbw/unload`. 122 overtakes of unload by store_empty_bucket. |
| **vgr** | **FIFO** | FIFO agreement: 100% over 15 decisions. |
| All others | FIFO (default) | No contention observed (0 decision points). |

**Implementation:** Model `hbw` as `simpy.PriorityResource` with activity priority `['/hbw/store_empty_bucket', '/hbw/unload']`.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0% | 47.1% |
| mm | 4.8 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| wt | 6.5 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |
| dm | 3.0 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |

**Key findings:**
- `hbw` is the main bottleneck: mean wait 178 s, with 26% caused by prioritization (non-FIFO overtaking) and 50% extraneous (resource idle while case waits — hand-off/transport delays).
- `vgr` has moderate contention (53%) but no prioritization.
- All other resources show 100% extraneous waiting — delays are caused by upstream hand-offs, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean) | 5.03 |
| Burst size (mean) | 3.08 (range: 1–9) |
| Burst IAT (mean) | 1.97 s |
| Gap IAT (mean) | 418.8 s |
| Number of bursts | 12 |

Cases arrive in **bursts of ~3** separated by **long gaps (~419 s)**. This is not completion-triggered release (only 10.8% within 5 s of completion, vs 3.2% chance). Model as a two-regime arrival process: gap process between bursts, then burst_size arrivals spaced by burst_iat.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Overlapping steps per case | 1.05 (all), 1.46 (completed) |
| Share of steps overlapping | 10.3% |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Interpretation:** The next step is requested (scheduled) before the previous step completes — a pipelining pattern. The system initiates downstream activities while upstream resources are still busy. Model these as concurrent steps in the simulation.

---

## 6. Failure Handling

- 5 out of 379 activity instances failed (1.3%)
- Failure codes: `418` (precondition not met, 3 cases), `401` (not authorised, 2 cases)
- Retries appear as new activity executions of the same case (new `identifier:id`)
- Early exits at `/hbw/unload` (failure) for WF_101 suggest some cases fail at the very first step

---

## 7. Summary of Modelling Decisions

| Aspect | Decision | Evidence |
|---|---|---|
| Terminal activity | `/hbw/store` | Inferred by detect_censoring |
| First activity | `/hbw/unload` | Inferred by detect_censoring |
| Queue discipline (hbw) | Priority: store_empty_bucket > unload | case_age 100% vs FIFO 51% |
| Queue discipline (vgr) | FIFO | 100% FIFO agreement |
| Release rule | Open (bursty) | Burst/gap two-regime, not completion-triggered |
| Concurrency | 4 concurrent pairs | Overlap in 81% of cases |
| Early exits | Modelled per variant | 24 interior incomplete cases |
| Initial WIP | 0 | No left-censored cases |
