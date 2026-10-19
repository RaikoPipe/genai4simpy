# Topology Report — Fischertechnik Lab Manufacturing Simulation

## 1. Observation Window

| Property | Value |
|---|---|
| Start (t0) | 2021-07-01 18:48:23 UTC |
| Horizon | 5,461.5 s (~91 min) |
| End | 2021-07-01 20:19:24 UTC |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

---

## 2. Resource Topology

**15 concrete resources** across **9 resource classes**. Each resource has capacity 1.

| Resource | Class | Shop Floor | Activities |
|---|---|---|---|
| `hbw_1` | hbw | 1 | get_empty_bucket, store |
| `hbw_2` | hbw | 2 | unload, store_empty_bucket |
| `vgr_1` | vgr | 1 | pick_up_and_transport |
| `vgr_2` | vgr | 2 | pick_up_and_transport |
| `mm_1` | mm | 1 | mill, deburr, transport_from_to |
| `mm_2` | mm | 2 | drill, deburr, transport_from_to |
| `ov_1` | ov | 1 | burn, temper |
| `ov_2` | ov | 2 | burn |
| `sm_1` | sm | 1 | sort, transport |
| `sm_2` | sm | 2 | sort, transport |
| `wt_1` | wt | 1 | pick_up_and_transport |
| `wt_2` | wt | 2 | pick_up_and_transport |
| `pm_1` | pm | 1 | punch_recesses, punch_gill, punch_ribbing |
| `dm_2` | dm | 2 | drill, lower, cylindrical_drill |
| `hw_1` | hw | 1 | human_review |

**Shop floor split:**
- **Floor 1** (`_1` suffix): Post-processing zone — milling, sorting, punching, final transport, human review, and storage.
- **Floor 2** (`_2` suffix): Pre-processing zone — unloading, initial transport, burning, drilling, and initial sorting.

---

## 3. Variant Routing

**9 product variants** observed. Only **13 of 37 cases** completed (reached `/hbw/store`). The remaining 24 cases are early exits (scrap/abandonment mid-process), not window truncation.

### Variant Summary

| Variant | Cases | Completed | Share | Early Exit Prob. | Main Seq. Length |
|---|---|---|---|---|---|
| WF_101 | 4 | 2 | 10.8% | 50% | 16 steps |
| WF_102 | 5 | 2 | 13.5% | 60% | 14 steps |
| WF_103 | 5 | 2 | 13.5% | 60% | 17 steps |
| WF_104 | 3 | 0 | 8.1% | 100% | 23 steps* |
| WF_105 | 4 | 2 | 10.8% | 50% | 14 steps |
| WF_108 | 3 | 1 | 8.1% | 66.7% | 15 steps |
| WF_109 | 3 | 2 | 8.1% | 33.3% | 17 steps |
| WF_1106 | 6 | 1 | 16.2% | 83.3% | 14 steps |
| WF_1107 | 4 | 1 | 10.8% | 75% | 14 steps |

*WF_104 has no complete cases; routing is the longest observed partial sequence.

### Common Routing Pattern

All variants share a common backbone:
1. **Entry**: `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing**: Variant-specific machining (burn, temper, mill, deburr, drill, punch, sort)
3. **Exit**: `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

### Variant-Specific Processing Steps

| Variant | Processing Activities |
|---|---|
| WF_101 | burn → temper → mill → deburr → sort |
| WF_102 | burn → drill → lower |
| WF_103 | burn → temper → mill → deburr → transport → punch_recesses |
| WF_104 | burn → sort → (deburr → transport → punch_gill → burn → mill → sort) — double-pass |
| WF_105 | burn → deburr → sort |
| WF_108 | burn → drill → deburr → sort |
| WF_109 | burn → temper → mill → deburr → transport → punch_ribbing |
| WF_1106 | burn → transport_from_to → transport → drill |
| WF_1107 | burn → transport_from_to → transport → punch_gill |

### Early Exit Points

| Variant | Exit After | Exit Activity |
|---|---|---|
| WF_101 | 0 steps | `/hbw/unload` (failure) |
| WF_102 | 6, 8, 12 steps | `/vgr/pick_up_and_transport`, `/mm/drill` |
| WF_103 | 3, 4, 12 steps | `/hw/human_review`, `/vgr/pick_up_and_transport` |
| WF_104 | 6, 15, 23 steps | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_105 | 8 steps | `/sm/sort` |
| WF_108 | 7, 9 steps | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_109 | 8 steps | `/mm/deburr` |
| WF_1106 | 7, 8 steps | `/dm/drill`, `/dm/cylindrical_drill` |
| WF_1107 | 1, 3, 8 steps | `/hbw/unload`, `/pm/punch_gill`, `/vgr/pick_up_and_transport` |

---

## 4. Censoring Analysis

| Metric | Value |
|---|---|
| Total cases | 37 |
| Complete cases | 13 (35.1%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 (64.9%) |
| Initial WIP at window start | 0 |

**Key finding:** No cases are truncated by the observation window edges. All 24 incomplete cases are genuine early exits (scrap, abandonment, or process failures) occurring well within the window. Routing and variant-mix estimates must use complete cases only.

---

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | FIFO Agreement | FIFO Rejected? |
|---|---|---|---|---|
| **hbw** | 65 | case_age (100%) | 50.8% | **Yes** |
| **vgr** | 15 | FIFO (100%) | 100% | No |

**hbw priority order:** `/hbw/store_empty_bucket` > `/hbw/unload`

The hbw resource class exhibits strong non-FIFO behavior: `store_empty_bucket` consistently overtakes `unload` (122 overtakes observed). The best-fitting rule is `case_age` (oldest case first), equivalent to activity priority. Model hbw as a `PriorityResource` with `store_empty_bucket` having higher priority.

All other resource classes (dm, hw, mm, ov, pm, sm, wt) show negligible waiting times and no contention — they are effectively always available when requested.

### 5.2 Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| hbw | 98 | 177.9 | 24.2% | 26.9% | 48.9% |
| vgr | 104 | 19.4 | 58.2% | 0% | 41.8% |
| mm | 41 | 4.8 | 0% | 0% | 100% |
| ov | 40 | 5.0 | 0% | 0% | 100% |
| wt | 29 | 6.5 | 0% | 0% | 100% |
| sm | 32 | 2.5 | 0% | 0% | 100% |
| pm | 8 | 3.2 | 0% | 0% | 100% |
| hw | 17 | 3.1 | 0% | 0% | 100% |
| dm | 10 | 3.0 | 0% | 0% | 100% |

**Overall:** Mean wait 53.3s; 26.7% contention, 23.2% prioritization, 50.1% extraneous (resource idle while case waited).

The high extraneous share (50%) across most resources indicates that waiting is primarily caused by hand-off/transport delays between resources, not by resource contention. Only hbw and vgr show material contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 37 |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| WIP at release (mean ± std) | 5.05 ± 1.9 |
| Number of bursts | 12 |
| Mean burst size | 3.1 |
| Gap IAT (mean) | 418.8 s |
| Burst IAT (mean) | 1.97 s |

Releases arrive in bursts of ~3 cases spaced ~2s apart, with gaps of ~419s between bursts. Not completion-triggered (only 8.1% within 5s of a completion, vs 3.2% chance). Model as an open arrival process with burst/gap structure.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Steps overlapping | 10.3% |
| Overlapping steps per case | 1.05 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 23.8 |

The next step is often requested before the previous one completes. This is physically plausible: the system pre-schedules downstream resources while upstream processing is still running. Model these 4 pairs as concurrent steps.

---

## 6. Failure Handling

5 of 379 activity instances (1.3%) failed:
- **HTTP 418** (precondition not met): 3 cases — e.g., NFC tag mismatch, missing workpiece
- **HTTP 401** (unauthorized): 2 cases

All failures are followed by a retry (new activity instance). Failures are not modeled as separate topology elements; they are absorbed into the service time distribution of the affected activity.

---

## 7. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:

- **window**: t0, horizon, terminal/first activities
- **resources**: 15 resources, 9 classes, capacity 1 each
- **variants**: 9 variants with full routing, resource assignments, early exits, and concurrency flags
- **control_policies**: hbw priority queue, vgr FIFO, bursty open release, 4 concurrent pairs
- **initial_state**: 0 WIP at start, no excluded cases
- **assumptions**: 13 modeling assumptions documented

No deviations between spec and evidence were found (`check_spec_against_evidence` returned zero deviations).

---

## 8. Key Modeling Decisions

1. **hbw priority queue**: `store_empty_bucket` is served before `unload` based on 100% case_age agreement vs 51% FIFO.
2. **Bursty arrivals**: Releases come in bursts of ~3 cases every ~419s, not as a steady stream.
3. **Intra-case concurrency**: 4 activity pairs overlap materially; modeled as concurrent steps.
4. **Early exits**: 64.9% of cases exit mid-process; modeled with per-variant early exit probabilities.
5. **WF_104 incomplete**: No complete cases; routing inferred from longest partial sequence.
6. **Shop floor split**: `_1` resources handle post-processing, `_2` resources handle pre-processing.
