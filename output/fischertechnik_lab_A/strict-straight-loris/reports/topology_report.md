# Topology Report — Fischertechnik Lab A

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Shape | 576 rows × 19 columns |
| Activity instances | 192 (3 lifecycle transitions each) |
| Cases | 18 |
| Variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Activities | 20 distinct |
| Resources | 15 distinct |
| Time window | 2021-07-06 15:08:27 → 16:01:31 (~3183 s) |
| Outcomes | 184 success, 8 failure (418/401) |

## 2. Censoring Analysis

| Category | Cases | Count |
|---|---|---|
| Complete (reached `/hbw/store`) | WF_101_30, WF_102_31, WF_1106_22 | 3 |
| Right-censored (cut by window end) | WF_104_21, WF_108_18, WF_109_16 | 3 |
| Incomplete interior (truncated mid-process) | 12 cases | 12 |

**Key decision**: Per context directive, the warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr transport` → `hbw_1/store`) is canonical for every variant. Observed absences of these terminal steps are attributed to **time-window truncation**, not real process abandonments. Thus **no early exits** are modeled.

**Excluded from routing inference**: WF_104_21, WF_108_18, WF_109_16, WF_1107_17 (4 cases per context directive).

## 3. Resource Topology

| Resource | Class | Role | Capacity |
|---|---|---|---|
| `hbw_1` | hbw | Warehouse 1 (return storage) | 1 |
| `hbw_2` | hbw | Warehouse 2 (source storage) | 1 |
| `vgr_1` | vgr | VGR 1 (main transport) | 1 |
| `vgr_2` | vgr | VGR 2 (first transport from hbw_2) | 1 |
| `ov_1` | ov | Laser cutter / oven (line 1) | 1 |
| `ov_2` | ov | Laser cutter / oven (line 2) | 1 |
| `mm_1` | mm | Milling machine (line 1) | 1 |
| `mm_2` | mm | Milling machine (line 2) | 1 |
| `sm_1` | sm | Sorting machine (line 1) | 1 |
| `sm_2` | sm | Sorting machine (line 2) | 1 |
| `wt_1` | wt | Work transport (line 1) | 1 |
| `wt_2` | wt | Work transport (line 2) | 1 |
| `pm_1` | pm | Punch machine | 1 |
| `dm_2` | dm | Drill machine | 1 |
| `hw_1` | hw | Human workstation | 1 |

**Resource classes**: 9 classes (hbw, vgr, ov, mm, sm, wt, pm, dm, hw).

**VGR role assignment**: `vgr_2` performs the first transport from `hbw_2`; `vgr_1` performs all subsequent transports (with cross-line handoff exceptions for WF_104, WF_108).

## 4. Variant Routing

### 4.1 Line 1 Variants (ov_1, mm_1, sm_1)

| Variant | Probability | Steps | Key Activities |
|---|---|---|---|
| **WF_101** | 0.1333 | 15 | burn → temper → mill → deburr → sort → review → return |
| **WF_103** | 0.1333 | 18 | burn → temper → mill → deburr → transport → punch_recesses → review → return |
| **WF_105** | 0.1333 | 14 | burn → deburr → sort → review → return |
| **WF_109** | 0.0667 | 18 | burn → temper → mill → deburr → transport → punch_ribbing → review → return |
| **WF_1107** | 0.1333 | 16 | burn → drill → transport → punch_ribbing → review → return |

### 4.2 Line 2 Variants (ov_2, mm_2, sm_2)

| Variant | Probability | Steps | Key Activities |
|---|---|---|---|
| **WF_102** | 0.1333 | 13 | drill → transport → lower → review → return |
| **WF_108** | 0.0667 | 16 | burn → drill → deburr → sort → review → return |
| **WF_1106** | 0.1333 | 14 | burn → transport → cylindrical_drill → review → return |

### 4.3 Cross-Line Variant

| Variant | Probability | Steps | Key Activities |
|---|---|---|---|
| **WF_104** | 0.0667 | 20 | Stage 1 (line 2): burn → mill → sort → Stage 2 (line 1): deburr → transport → punch_gill → review → return |

### 4.4 Common Structure

All variants share:
- **Start**: `/hbw/unload` @ hbw_2 → `/vgr/pick_up_and_transport` @ vgr_2 → `/hbw/store_empty_bucket` @ hbw_2
- **Processing**: Variant-specific machining sequence (line 1 or line 2 or cross-line)
- **Review**: `/hw/human_review` @ hw_1 (universal)
- **Return**: `/vgr/pick_up_and_transport` @ vgr_1 → `/hbw/get_empty_bucket` @ hbw_1 → `/vgr/pick_up_and_transport` @ vgr_1 → `/hbw/store` @ hbw_1

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decisions. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | FIFO agreement: 100% over 10 decisions |
| All others | FIFO (default) | No contention observed (0% contention share) |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 19.1% | 18.1% | 62.8% |
| vgr | 26.4 | 51.6% | 0.0% | 48.4% |
| All others | ≤ 6.8 | 0.0% | 0.0% | 100% |

**Finding**: 63% of hbw waiting is extraneous (resource idle while case waits) — delay is caused by hand-off/transport, not resource contention. VGR shows 52% contention (true queueing).

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 6.88 |
| Release pattern | 6 bursts, mean burst size 2.83 |
| Burst IAT | 1.59 s (mean) |
| Gap IAT | 452.95 s (mean) |
| Completion-triggered | 0% within 5s/30s of completion |

Releases come in bursts (not completion-triggered, not WIP-capped). Model with gap/burst arrival process.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 39.8 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.8 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 30.5 |

50% of cases exhibit overlapping steps. Three concurrent pairs are modeled:
1. `store_empty_bucket` || `burn` (next processing starts while bucket is being stored)
2. `store_empty_bucket` || `vgr transport` (VGR is dispatched while bucket storage completes)
3. `vgr transport` || `get_empty_bucket` (return bucket request overlaps with transport)

### 5.5 Failure Handling

8 failure events (HTTP 418/401) observed. Per context directive, these are modeled as **retryable**: the operation retries and eventually succeeds, the workpiece continues through the process.

## 6. Variant Mix

| Variant | Probability | Line |
|---|---|---|
| WF_101 | 0.1333 | 1 |
| WF_102 | 0.1333 | 2 |
| WF_103 | 0.1333 | 1 |
| WF_104 | 0.0667 | cross-line |
| WF_105 | 0.1333 | 1 |
| WF_108 | 0.0667 | 2 |
| WF_109 | 0.0667 | 1 |
| WF_1106 | 0.1333 | 2 |
| WF_1107 | 0.1333 | 1 |

## 7. Modelling Assumptions

1. Warehouse-return sequence is canonical for every variant; observed absences are time-window truncation.
2. WF_104 uses intentional cross-line routing (two-stage design).
3. Role-based VGR assignment: vgr_2 for first transport, vgr_1 for subsequent transports.
4. Sorting ejection position is stochastic uniform over {1, 2, 3}.
5. 4 incomplete cases excluded from routing inference only.
6. 8 failure events (418/401) are retryable; workpiece continues.
7. hbw uses priority queue; vgr uses FIFO; all other resources default to FIFO.
8. Releases are bursty (open release with gap/burst pattern).
9. Intra-case concurrency modeled for 3 overlapping step pairs.
