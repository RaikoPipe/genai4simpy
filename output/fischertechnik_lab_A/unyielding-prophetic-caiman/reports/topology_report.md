# Topology Report — Fischertechnik Manufacturing Simulation

## 1. System Overview

| Property | Value |
|---|---|
| Observation window | 2021-07-06 15:08:27 → 15:41:51 UTC (~53 min, 3183 s) |
| Activity instances | 192 (3 lifecycle events each → 576 rows) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 (WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106, WF_1107) |
| Success rate | 184/192 (95.8%); 8 failures (4.2%) |
| Complete cases (with /hbw/store) | 3 (WF_101_30, WF_102_31, WF_1106_22) |
| Right-censored cases | 3 (WF_104_21, WF_108_18, WF_109_16) |
| Incomplete interior cases | 12 (truncated by window end, missing return sequence) |

## 2. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| hbw_1 | hbw | 1 | High-bay warehouse 1 (return storage) |
| hbw_2 | hbw | 1 | High-bay warehouse 2 (input storage) |
| vgr_1 | vgr | 1 | VGR 1 (post-processing transport) |
| vgr_2 | vgr | 1 | VGR 2 (initial transport from hbw_2) |
| ov_1 | ov | 1 | Oven 1 (burn/temper) |
| ov_2 | ov | 1 | Oven 2 (burn) |
| mm_1 | mm | 1 | Milling machine 1 (mill, deburr) |
| mm_2 | mm | 1 | Milling machine 2 (drill, deburr, transport) |
| sm_1 | sm | 1 | Sorting machine 1 (sort, transport) |
| sm_2 | sm | 1 | Sorting machine 2 (sort, transport) |
| pm_1 | pm | 1 | Punching machine 1 (punch_gill, punch_recesses, punch_ribbing) |
| dm_2 | dm | 1 | Drilling machine 2 (cylindrical_drill, lower) |
| wt_1 | wt | 1 | Workpiece transporter 1 |
| wt_2 | wt | 1 | Workpiece transporter 2 |
| hw_1 | hw | 1 | Human workstation (quality review) |

### Resource Classes by Line
- **Line 1**: ov_1, mm_1, sm_1, pm_1, wt_1
- **Line 2**: ov_2, mm_2, sm_2, dm_2, wt_2
- **Shared**: hbw_1, hbw_2, vgr_1, vgr_2, hw_1

### VGR Role Assignment
- **vgr_2**: Performs first transport from hbw_2 (initial pickup)
- **vgr_1**: Performs all subsequent transports (post-processing, return to warehouse)
- **Exceptions**: WF_104 and WF_108 use vgr_2 for post-sorting transport during cross-line handoff

## 3. Variant Routing Topologies

### 3.1 WF_101 (Line 1 — Standard)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport → ov_1/burn → ov_1/temper
  → mm_1/mill → mm_1/deburr → sm_1/sort
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 15
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, mm_1, sm_1, hw_1, hbw_1
- **Complete cases**: 1/2 (WF_101_30)

### 3.2 WF_102 (Line 2 — Drill/Lower)
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill
  → sm_2/transport → dm_2/lower → hbw_2/store_empty_bucket
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 13
- **Resources**: hbw_2, vgr_2, wt_2, mm_2, sm_2, dm_2, vgr_1, hw_1, hbw_1
- **Complete cases**: 1/2 (WF_102_31)

### 3.3 WF_103 (Line 1 — Punch Recesses)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport → ov_1/burn → ov_1/temper
  → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport
  → pm_1/punch_recesses → vgr_1/transport → hw_1/human_review
  → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 16
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, hw_1, hbw_1
- **Complete cases**: 0/2 (both truncated)

### 3.4 WF_104 (Two-Stage Cross-Line)
```
Stage 1 (Line 2):
  hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
    → [concurrent] ov_2/burn → wt_2/transport → mm_2/mill → sm_2/sort
    → vgr_2/transport (cross-line handoff)

Stage 2 (Line 1):
  → vgr_1/transport → wt_1/transport → mm_1/deburr → sm_1/transport
  → pm_1/punch_gill → vgr_1/transport → hw_1/human_review
  → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 18
- **Resources**: hbw_2, vgr_2, ov_2, wt_2, mm_2, sm_2, vgr_1, wt_1, mm_1, sm_1, pm_1, hw_1, hbw_1
- **Complete cases**: 0/1 (truncated)
- **Note**: Only variant with intentional two-stage cross-line routing

### 3.5 WF_105 (Line 1 — Short)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport → ov_1/burn
  → wt_1/transport → mm_1/deburr → sm_1/sort
  → vgr_1/transport → hw_1/human_review
  → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 13
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, hw_1, hbw_1
- **Complete cases**: 0/2 (both truncated)

### 3.6 WF_108 (Line 2 — Drill/Deburr/Sort)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] ov_2/burn → wt_2/transport → mm_2/drill → mm_2/deburr → sm_2/sort
  → vgr_2/transport (cross-line handoff) → vgr_1/transport
  → hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket
  → vgr_1/transport → hbw_1/store
```
- **Steps**: 15
- **Resources**: hbw_2, vgr_2, ov_2, wt_2, mm_2, sm_2, vgr_1, hw_1, hbw_1
- **Complete cases**: 0/1 (truncated)

### 3.7 WF_109 (Line 1 — Punch Ribbing)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport → ov_1/burn → ov_1/temper
  → wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport
  → pm_1/punch_ribbing → vgr_1/transport → hw_1/human_review
  → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 16
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, hw_1, hbw_1
- **Complete cases**: 0/1 (truncated)

### 3.8 WF_1106 (Line 2 — Cylindrical Drill)
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport
  → hbw_1/get_empty_bucket (early bucket retrieval)
  → mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 14
- **Resources**: hbw_2, vgr_2, ov_2, wt_2, hbw_1, mm_2, sm_2, dm_2, vgr_1, hw_1
- **Complete cases**: 1/2 (WF_1106_22)
- **Note**: Unusual early /hbw/get_empty_bucket before processing steps

### 3.9 WF_1107 (Line 1 — Drill/Punch Ribbing)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket
  → [concurrent] vgr_1/transport → ov_1/burn
  → wt_1/transport → mm_1/drill → sm_1/transport → pm_1/punch_ribbing
  → vgr_1/transport → hw_1/human_review
  → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- **Steps**: 15
- **Resources**: hbw_2, vgr_2, vgr_1, ov_1, wt_1, mm_1, sm_1, pm_1, hw_1, hbw_1
- **Complete cases**: 0/2 (both truncated)

## 4. Censoring and Truncation

### 4.1 Complete Cases (3)
| Case | Variant | Terminal Activity | Notes |
|---|---|---|---|
| WF_101_30 | WF_101 | /hbw/store | Full routing observed |
| WF_102_31 | WF_102 | /hbw/store | Full routing observed |
| WF_1106_22 | WF_1106 | /hbw/store | Full routing observed |

### 4.2 Right-Censored Cases (3)
Cases cut by the observation window end:
| Case | Variant | Last Observed Activity |
|---|---|---|
| WF_104_21 | WF_104 | /ov/burn |
| WF_108_18 | WF_108 | /hbw/unload |
| WF_109_16 | WF_109 | /hbw/unload |

### 4.3 Incomplete Interior Cases (12)
Cases that end inside the window without the terminal activity (/hbw/store). Per context semantics, these are attributed to **time-window truncation** (missing return sequence), not real early exits:
- WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17

All 12 cases have completed their processing steps (including /hw/human_review) but are missing the return sequence (/hbw/get_empty_bucket, /vgr/transport, /hbw/store).

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Activity Priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decisions. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | FIFO agreement: 100% over 10 decisions. No overtaking observed. |
| All others | FIFO (default) | No contention observed (0% contention share) |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 289.0 | 18.1% | 17.6% | 64.3% |
| vgr | 26.4 | 45.6% | 0.0% | 54.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |

**Key finding**: 64% of overall waiting is "extraneous" (resource idle while case waits), indicating hand-off/transport delays dominate queueing. Only vgr shows material contention (45.6%).

### 5.3 Release Control (Arrival Process)

- **Verdict**: Open with bursty releases
- **Burst pattern**: 6 bursts observed, sizes [8, 1, 2, 2, 3, 1]
- **Burst IAT**: Mean 1.6 s (within-burst spacing)
- **Gap IAT**: Mean 453 s (between-burst spacing)
- **Max WIP**: 12
- **Time-averaged WIP**: 6.87
- **Completion-triggered**: 0% (no evidence of completion-triggered release)

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| /hbw/store_empty_bucket → /ov/burn | 4 | 38.7 |
| /hbw/store_empty_bucket → /vgr/pick_up_and_transport | 3 | 35.1 |
| /vgr/pick_up_and_transport → /hbw/get_empty_bucket | 2 | 26.5 |
| /hbw/get_empty_bucket → /vgr/pick_up_and_transport | 1 | 27.4 |
| /hbw/get_empty_bucket → /mm/transport_from_to | 1 | 31.2 |
| /hbw/store_empty_bucket → /wt/pick_up_and_transport | 1 | 30.1 |
| /wt/pick_up_and_transport → /hbw/get_empty_bucket | 1 | 4.6 |

- **50% of cases** show at least one overlapping step pair
- **6.8% of steps** overlap with previous steps
- **Primary concurrency**: `/hbw/store_empty_bucket` overlaps with subsequent processing steps (ov/burn, vgr/transport, wt/transport)

## 6. Failure Events

8 failure events observed (4.2% of activity instances):
- **7× status 418** (precondition failed): vgr/transport (5), hbw/store_empty_bucket (2)
- **1× status 401** (auth error): hbw/unload (1)

Per context semantics, all failures are modeled as **retryable** — the operation retries and eventually succeeds, and the workpiece continues.

## 7. Sorting Machine Ejection Position

The `sorting_machine_ejection_position` parameter is observed for `/sm/sort` activities:
- Position 1: 6 occurrences
- Position 2: 6 occurrences
- Position 3: 6 occurrences

**Modeling**: Uniform distribution over {1, 2, 3}.

## 8. Initial State

- **WIP at window start**: 0 (no cases in progress at t0)
- **Excluded from estimation**: WF_104_21, WF_108_18, WF_109_16 (right-censored)

## 9. Key Modelling Decisions

1. **No early exits**: All 12 incomplete interior cases are attributed to window truncation (missing return sequence), not process abandonment. No cases were rejected at human_review.
2. **WF_104 two-stage routing**: Intentional cross-line design — first stage on line 2, second stage on line 1.
3. **WF_108 vgr_2 exception**: Uses vgr_2 for post-sorting transport during cross-line handoff.
4. **WF_1106 early bucket**: Retrieves empty bucket from hbw_1 before processing steps (unusual pattern).
5. **Equal variant probabilities**: 1/9 ≈ 0.1111 for each variant (uniform mix observed).
6. **Retryable failures**: All 8 failure events modeled as transient; workpiece continues after retry.
