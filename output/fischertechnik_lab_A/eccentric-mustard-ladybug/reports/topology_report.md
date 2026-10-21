# Topology Report — Fischertechnik Lab A

**Generated:** 2025-07-09
**Data:** `eventlog_cleaned.parquet` (576 rows, 192 activity instances, 18 cases, 9 variants)
**Observation window:** 2021-07-06 15:08:27 → 16:01:51 UTC (~53.4 min)

---

## 1 Resources

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| `hbw_1` | hbw | 1 | Late-stage handling (get_empty_bucket, store) |
| `hbw_2` | hbw | 1 | Early-stage handling (unload, store_empty_bucket) |
| `vgr_1` | vgr | 1 | AGV transport (post-processing side) |
| `vgr_2` | vgr | 1 | AGV transport (pre-processing side) |
| `mm_1` | mm | 1 | Milling/deburring (line 1) |
| `mm_2` | mm | 1 | Milling/drilling (line 2) |
| `ov_1` | ov | 1 | Oven burn/temper (line 1) |
| `ov_2` | ov | 1 | Oven burn (line 2) |
| `sm_1` | sm | 1 | Sorting/transport (line 1) |
| `sm_2` | sm | 1 | Sorting/transport (line 2) |
| `pm_1` | pm | 1 | Punching (recesses, gill, ribbing) |
| `dm_2` | dm | 1 | Drilling (lower, cylindrical_drill) |
| `wt_1` | wt | 1 | Workstation transport (line 1) |
| `wt_2` | wt | 1 | Workstation transport (line 2) |
| `hw_1` | hw | 1 | Human review station |

**Key structural finding:** Resources are organized in two parallel lines (suffix `_1` vs `_2`). Early processing (unload, initial transport) uses `_2` resources; later processing (final transport, storage) uses `_1` resources. The `pm` and `hw` resource classes have only a single instance.

---

## 2 Product Variants & Routing

### 2.1 Variant Mix

| Variant | Share | Cases | Completed | Early Exit Prob. |
|---------|-------|-------|-----------|------------------|
| WF_101 | 13.3% | 2 | 1 | 50% |
| WF_102 | 13.3% | 2 | 1 | 50% |
| WF_103 | 13.3% | 2 | 0 | 100% |
| WF_104 | 6.7% | 1 | 0 | 100% |
| WF_105 | 13.3% | 2 | 0 | 100% |
| WF_108 | 6.7% | 1 | 0 | 100% |
| WF_109 | 6.7% | 1 | 0 | 100% |
| WF_1106 | 13.3% | 2 | 1 | 50% |
| WF_1107 | 13.3% | 2 | 0 | 100% |

**Warning:** Only 3/18 cases reach the terminal activity (`/hbw/store`). Routing for incomplete variants is based on longest observed partial sequences and may be biased.

### 2.2 Complete Variant Routings (from complete cases only)

**WF_101** (15 steps, shop floor 1):
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn
→ ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort → vgr_1/transport → hw_1/human_review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
Early exit: 50% of cases stop after `/hw/human_review` (step 12).

**WF_102** (13 steps, shop floor 2):
```
hbw_2/unload → vgr_2/transport → wt_2/transport → mm_2/drill → sm_2/transport
→ dm_2/lower → hbw_2/store_empty_bucket → vgr_1/transport → hw_1/human_review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
Early exit: 50% of cases stop after `/hw/human_review` (step 10).

**WF_1106** (14 steps, mixed):
```
hbw_2/unload → vgr_2/transport → ov_2/burn → wt_2/transport → hbw_1/get_empty_bucket
→ mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill → vgr_1/transport
→ hw_1/human_review → vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
Early exit: 50% of cases stop after `/vgr/pick_up_and_transport` (step 9).

### 2.3 Incomplete Variant Routings (partial sequences)

| Variant | Steps | Key Activities | Early Exit Point |
|---------|-------|----------------|------------------|
| WF_103 | 14 | burn, temper, mill, deburr, punch_recesses | After human_review or get_empty_bucket |
| WF_104 | 15 | burn, mill, sort, deburr, punch_gill | After transport (step 15) |
| WF_105 | 12 | burn, deburr, sort | After transport (step 9) or human_review (step 12) |
| WF_108 | 13 | burn, drill, deburr, sort | After get_empty_bucket (step 13) |
| WF_109 | 14 | burn, temper, mill, deburr, punch_ribbing | After get_empty_bucket (step 14) |
| WF_1107 | 13 | burn, drill, punch_ribbing | After store_empty_bucket (step 3) or get_empty_bucket (step 13) |

### 2.4 Common Routing Pattern

All variants share a common structure:
1. **Entry:** `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2)
2. **Bucket handling:** `/hbw/store_empty_bucket` (hbw_2)
3. **Processing:** Variant-specific machining (burn, temper, mill, drill, punch, sort)
4. **Quality gate:** `/hw/human_review` (hw_1)
5. **Exit:** `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)

---

## 3 Censoring Analysis

| Category | Count | Cases |
|----------|-------|-------|
| Complete | 3 | WF_101_30, WF_102_32, WF_1106_21 |
| Right-censored (window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (early exit) | 12 | All remaining cases |
| Left-censored (window start) | 0 | — |
| Initial WIP | 0 | — |

**Interpretation:** The 3 right-censored cases are excluded from routing estimation. The 12 incomplete-interior cases represent genuine early exits (scrap/abandonment mid-process), not window truncation. These are modelled as early exits in the simulation.

---

## 4 Control Logic

### 4.1 Queue Disciplines

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---------------|-----------|-----------|----------------|----------------|
| **hbw** | activity_priority | 97.1% | **Yes** (55.9%) | /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload |
| **vgr** | FIFO | 100% | No | — |
| Other (dm, hw, mm, ov, pm, sm, wt) | FIFO (default) | N/A | No contention | — |

**Finding:** The hbw resource class uses a strict activity-based priority queue. Storing finished products (`/hbw/store`) takes highest priority, followed by bucket management operations. This explains why new unload requests wait while the resource handles downstream operations.

### 4.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | 45.6% | 0% | 54.4% |
| mm | 6.2 | 0% | 0% | 100% |
| ov | 6.2 | 0% | 0% | 100% |
| wt | 5.5 | 0% | 0% | 100% |
| hw | 3.9 | 0% | 0% | 100% |
| sm | 2.7 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| dm | 4.1 | 0% | 0% | 100% |

**Key finding:** 64% of hbw waiting time is "extraneous" — the resource is idle while cases wait. This indicates hand-off/transport delays (AGV travel time, release control) rather than resource contention. Only vgr shows material contention (45.6%).

### 4.3 Release Control

- **Verdict:** Open (bursty releases)
- **Burst pattern:** 6 bursts, mean size 2.8 cases
- **Burst IAT:** mean 1.6s (cases within a burst arrive rapidly)
- **Gap IAT:** mean 453s (long pauses between bursts)
- **Max WIP:** 12 cases
- **Time-averaged WIP:** 6.87
- **Completion-triggered:** No (0% of releases within 30s of a completion)

**Interpretation:** Cases are released in bursts (likely batch production runs), not triggered by completions. Model as an open arrival process with burst/gap structure.

### 4.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|-----------------|-------|------------------|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 38.7 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.1 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 26.5 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 27.4 |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 31.2 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 1 | 30.1 |

**50% of cases** exhibit at least one overlapping step pair. The dominant pattern: while hbw is still storing the empty bucket, the next processing step (burn or transport) is already requested. This is physically plausible — the system pre-requests downstream resources while the current operation completes.

**Modelled as concurrent pairs:**
- `/hbw/store_empty_bucket` || `/ov/burn`
- `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`

---

## 5 Simulation Spec Summary

### 5.1 Written Sections
- **window:** t0 = 2021-07-06T15:08:27.914751+00:00, horizon = 3183.2s, terminal = `/hbw/store`, first = `/hbw/unload`
- **resources:** 15 concrete resources across 9 classes (all capacity 1)
- **variants:** 9 variants with uniform probability (1/9 each), full routing sequences, early exit probabilities
- **control_policies:** hbw = activity_priority, vgr = FIFO, release = open (bursty), concurrency = 2 concurrent pairs
- **initial_state:** WIP = 0, 3 right-censored cases excluded from estimation
- **assumptions:** 12 modelling assumptions documented

### 5.2 Deviations from Evidence
None. The spec is fully consistent with discovery tool results.

---

## 6 Limitations & Confidence Notes

1. **Small sample:** Only 18 cases observed; 3 complete. Routing for 6/9 variants is based on partial sequences.
2. **Early exit ambiguity:** 12 cases stop mid-process. These are modelled as early exits, but the distinction between scrap, abandonment, and incomplete observation cannot be fully resolved from the data alone.
3. **Resource capacity:** All resources assumed capacity 1. No evidence of parallel processing on the same resource.
4. **Variant mix:** Uniform distribution assumed (1/9 each). The complete-case mix (WF_101, WF_102, WF_1106 only) is likely biased by the short observation window.
5. **Burst arrivals:** The burst/gap pattern (6 bursts in 53 min) may reflect manual batch loading rather than a stochastic process. Longer observation windows would clarify.
