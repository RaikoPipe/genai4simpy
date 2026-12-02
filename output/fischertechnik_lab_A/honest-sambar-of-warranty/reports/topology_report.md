# Topology Report — Fischertechnik Lab A

## 1. System Overview

| Attribute | Value |
|-----------|-------|
| Source file | `eventlog_cleaned.parquet` |
| Rows | 576 (192 activity instances × 3 lifecycle transitions) |
| Cases (workpieces) | 18 |
| Distinct activities | 20 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-06 15:08:27 → 15:61:51 (~53 min, 3183.2 s) |
| Success rate | 184/192 (95.8%) |
| Complete cases | 3/18 (WF_101_30, WF_102_31, WF_1106_21) |

## 2. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Description | Used By |
|----------|-------|-------------|---------|
| `hbw_1` | hbw | High-bay warehouse 1 (return) | /hbw/get_empty_bucket, /hbw/store |
| `hbw_2` | hbw | High-bay warehouse 2 (input) | /hbw/unload, /hbw/store_empty_bucket |
| `vgr_1` | vgr | Vertical gantry robot 1 (main transport) | /vgr/pick_up_and_transport (subsequent) |
| `vgr_2` | vgr | Vertical gantry robot 2 (first transport) | /vgr/pick_up_and_transport (first) |
| `ov_1` | ov | Laser cutter/oven 1 (line 1) | /ov/burn, /ov/temper |
| `ov_2` | ov | Laser cutter/oven 2 (line 2) | /ov/burn |
| `mm_1` | mm | Milling machine 1 (line 1) | /mm/mill, /mm/deburr |
| `mm_2` | mm | Milling machine 2 (line 2) | /mm/drill, /mm/deburr, /mm/transport_from_to |
| `sm_1` | sm | Sorting machine 1 (line 1) | /sm/sort, /sm/transport |
| `sm_2` | sm | Sorting machine 2 (line 2) | /sm/sort, /sm/transport |
| `pm_1` | pm | Punching machine 1 (line 1) | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing |
| `wt_1` | wt | Workpiece transporter 1 (line 1) | /wt/pick_up_and_transport |
| `wt_2` | wt | Workpiece transporter 2 (line 2) | /wt/pick_up_and_transport |
| `dm_1` | dm | Drilling machine 1 (line 1) | — |
| `dm_2` | dm | Drilling machine 2 (line 2) | /dm/lower, /dm/cylindrical_drill |
| `hw_1` | hw | Human workstation | /hw/human_review |

**VGR Role Assignment:** vgr_2 performs the first transport from hbw_2; vgr_1 performs all subsequent transports. This is enforced by the system design.

## 3. Censoring Summary

| Category | Cases | Count |
|----------|-------|-------|
| Complete (full lifecycle) | WF_101_30, WF_102_31, WF_1106_21 | 3 |
| Right-censored (cut by window end) | WF_104_21, WF_108_18, WF_109_16 | 3 |
| Incomplete interior (early exits) | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 | 12 |
| **Excluded from routing** | WF_104_21, WF_108_18, WF_109_16, WF_1107_17 | 4 |

- **First activity:** `/hbw/unload`
- **Terminal activity:** `/hbw/store`
- **Initial WIP at window start:** 0
- **Edge tolerance:** 55.4 s

Only 3/18 cases are complete. Routing estimates from complete cases are thin; partial sequences from incomplete cases are used with caution.

## 4. Variant Routing Table

### 4.1 Complete Variants (from complete cases only)

**WF_101** (p=0.1333, 15 steps, early_exit_p=0.5 after step 12)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Resources: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → ov_1 → mm_1 → mm_1 → sm_1 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

**WF_102** (p=0.1333, 13 steps, early_exit_p=0.5 after step 10)
```
/hbw/unload → /vgr/pick_up_and_transport → /wt/pick_up_and_transport → /mm/drill → /sm/transport
→ /dm/lower → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Resources: hbw_2 → vgr_2 → wt_2 → mm_2 → sm_2 → dm_2 → hbw_2 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

**WF_1106** (p=0.1333, 14 steps, early_exit_p=0.5 after step 9)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /hbw/get_empty_bucket
→ /mm/transport_from_to → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Resources: hbw_2 → vgr_2 → ov_2 → wt_2 → hbw_1 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → vgr_1 → hbw_1 → vgr_1 → hbw_1

### 4.2 Partial Variants (no complete cases; longest observed sequence)

**WF_103** (p=0.1333, 14 steps, early_exit_p=1.0)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
```
Line 1 variant. Early exits at step 13 (vgr failure) or step 14 (get_empty_bucket success).

**WF_104** (p=0.0667, 15 steps, early_exit_p=1.0)
```
/vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /wt/pick_up_and_transport → /mm/deburr → /sm/transport → /pm/punch_gill
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
```
**Cross-line variant (two-stage design):** First stage on line 2 (ov_2, wt_2, mm_2, sm_2), second stage on line 1 (wt_1, mm_1, sm_1, pm_1). Missing /hbw/unload at start (WF_104_20 has missing first activity).

**WF_105** (p=0.1333, 12 steps, early_exit_p=1.0)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
```
Line 1 variant. Early exits at step 9 (vgr success) or step 12 (human_review success).

**WF_108** (p=0.0667, 13 steps, early_exit_p=1.0)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn
→ /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket
```
Cross-line variant: line 2 (ov_2, wt_2, mm_2, sm_2) → line 1 (vgr_1, hw_1).

**WF_109** (p=0.0667, 14 steps, early_exit_p=1.0)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
```
Line 1 variant. Early exit at step 14 (get_empty_bucket success).

**WF_1107** (p=0.1333, 13 steps, early_exit_p=1.0)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket
```
Line 1 variant. Early exits at step 3 (store_empty_bucket) or step 13 (get_empty_bucket).

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | Agreement | FIFO Rejected? | Priority Order |
|---------------|-----------|-----------|----------------|----------------|
| hbw | activity_priority | 97.1% | **Yes** (55.9%) | /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload |
| vgr | FIFO | 100.0% | No | — |

**Evidence:** 34 hbw decision points show store/store_empty_bucket consistently overtaking unload/get_empty_bucket. 10 vgr decision points are fully FIFO-consistent.

### 5.2 Waiting Time Decomposition

| Resource Class | N Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------|---------------|------------|----------------|------------|
| hbw | 46 | 289.0 | 19.1% | 18.1% | **62.8%** |
| vgr | 55 | 26.4 | **51.6%** | 0.0% | 48.4% |
| mm | 21 | 6.2 | 0.0% | 0.0% | 100.0% |
| ov | 18 | 6.2 | 0.0% | 0.0% | 100.0% |
| wt | 14 | 5.5 | 0.0% | 0.0% | 100.0% |
| hw | 14 | 3.9 | 0.0% | 0.0% | 100.0% |
| sm | 15 | 2.7 | 0.0% | 0.0% | 100.0% |
| dm | 4 | 4.1 | 0.0% | 0.0% | 100.0% |
| pm | 5 | 3.2 | 0.0% | 0.0% | 100.0% |

**Key findings:**
- **hbw:** 63% extraneous waiting — delays are due to hand-off/transport/release control, not resource contention. 18% prioritization confirms non-FIFO queue discipline.
- **vgr:** 52% contention — vgr robots are the primary bottleneck with genuine queueing.
- **All other resources:** 100% extraneous — waiting is purely transport/hand-off delay, no contention.

### 5.3 Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.1 |
| WIP at release (mean ± std) | 5.5 ± 3.0 |
| Number of bursts | 7 |
| Mean burst size | 2.57 |
| Burst IAT (mean) | 1.6 s |
| Gap IAT (mean) | 377.5 s |
| Completion-triggered share (within 30s) | 0.0% |

Releases come in bursts (up to 8 cases in one burst) separated by long gaps (up to 800 s). No completion-triggered release pattern detected.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|-----------------|-------|------------------|
| /hbw/store_empty_bucket → /ov/burn | 4 | 39.8 |
| /hbw/store_empty_bucket → /vgr/pick_up_and_transport | 3 | 35.8 |
| /vgr/pick_up_and_transport → /hbw/get_empty_bucket | 2 | 30.5 |
| /hbw/get_empty_bucket → /vgr/pick_up_and_transport | 1 | 28.2 |
| /hbw/get_empty_bucket → /mm/transport_from_to | 1 | 34.4 |
| /hbw/store_empty_bucket → /wt/pick_up_and_transport | 1 | 31.3 |

50% of cases show at least one overlapping step pair. 6.8% of steps overlap. The most common pattern is `/hbw/store_empty_bucket` overlapping with the next processing step, indicating the system schedules the next resource while the bucket is being stored.

### 5.5 Failure Handling

8 failure events (HTTP 418/401) observed across 192 activity instances. These are **retryable failures**: the operation retries and eventually succeeds, and the workpiece continues its route. No cases are permanently lost to failure.

## 6. Early Exit Patterns

| Variant | Early Exit Probability | Exit Point(s) | After N Steps |
|---------|----------------------|---------------|---------------|
| WF_101 | 0.5 | /hw/human_review (success) | 12 |
| WF_102 | 0.5 | /hw/human_review (success) | 10 |
| WF_103 | 1.0 | /vgr (failure), /hbw/get_empty_bucket (success) | 13, 14 |
| WF_104 | 1.0 | /vgr (failure) | 15 |
| WF_105 | 1.0 | /vgr (success), /hw/human_review (success) | 9, 12 |
| WF_108 | 1.0 | /hbw/get_empty_bucket (success) | 13 |
| WF_109 | 1.0 | /hbw/get_empty_bucket (success) | 14 |
| WF_1106 | 0.5 | /vgr (failure) | 9 |
| WF_1107 | 1.0 | /hbw/get_empty_bucket (success), /hbw/store_empty_bucket (success) | 3, 13 |

**Note:** Early exits at `/hw/human_review` represent cases rejected at the human workstation (real scrap/abandonment). Early exits at `/hbw/get_empty_bucket` without subsequent `/hbw/store` are cases that got the bucket but were cut by the observation window or stopped mid-return.

## 7. Modelling Assumptions

1. **Canonical completion:** Warehouse-return sequence (`hbw_1/get_empty_bucket` → `vgr/pick_up_and_transport` → `hbw_1/store`) marks case completion for all variants.
2. **Truncation vs early exit:** Missing return sequence = window truncation for in-progress cases at window end. Earlier stops = real early exits.
3. **WF_104 cross-line routing:** Intentional two-stage design (line 2 → line 1).
4. **VGR role assignment:** vgr_2 for first transport, vgr_1 for subsequent transports.
5. **Sorting ejection position:** Stochastic, uniform over {1, 2, 3}.
6. **Retryable failures:** 8 failure events (418/401) are retried until success; workpiece continues.
7. **Excluded cases:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 excluded from routing inference only.
8. **Bursty arrivals:** Model with gap process (mean 377.5 s) and burst sizes (mean 2.57).
9. **hbw priority queue:** Activity priority `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`.
10. **Intra-case concurrency:** `/hbw/store_empty_bucket` may overlap with `/ov/burn` and `/vgr/pick_up_and_transport`; `/vgr/pick_up_and_transport` may overlap with `/hbw/get_empty_bucket`.

## 8. Open Questions / Limitations

1. **Low complete-case count:** Only 3/18 cases are complete. Routing for 6/9 variants is based on partial sequences. Confidence in step ordering for incomplete variants is lower.
2. **WF_104 missing first activity:** Case WF_104_20 lacks `/hbw/unload` at start. This may be a data issue or a special release pattern for cross-line variants.
3. **Early exit interpretation:** For variants with early_exit_p=1.0 (no complete cases), the exit points may reflect window truncation rather than true process abandonment. The context file treats these as real early exits.
4. **Burst arrival modeling:** The burst/gap decomposition (7 bursts, mean size 2.57) needs validation against production scheduling logic. The large first burst (8 cases) may represent system startup rather than steady-state behavior.
