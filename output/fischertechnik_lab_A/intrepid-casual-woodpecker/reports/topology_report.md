# Topology Report — Fischertechnik Lab

**Generated from:** `eventlog.parquet` (576 rows, 192 activity instances, 18 cases)
**Observation window:** 2021-07-06 15:08:27 → 15:41:51 UTC (~34 min, 3183 s)

---

## 1. Resources

15 concrete resources across 8 resource classes. Each resource has capacity 1.

| Resource | Class | Description | Shop Floor |
|----------|-------|-------------|------------|
| `hbw_1` | hbw | High Bay Warehouse | 1 |
| `hbw_2` | hbw | High Bay Warehouse | 2 |
| `vgr_1` | vgr | Vertical Gripper Robot | 1 |
| `vgr_2` | vgr | Vertical Gripper Robot | 2 |
| `mm_1` | mm | Milling Machine | 1 |
| `mm_2` | mm | Milling Machine | 2 |
| `ov_1` | ov | Oven | 1 |
| `ov_2` | ov | Oven | 2 |
| `sm_1` | sm | Sorting Machine | 1 |
| `sm_2` | sm | Sorting Machine | 2 |
| `wt_1` | wt | Work Table / Transport | 1 |
| `wt_2` | wt | Work Table / Transport | 2 |
| `dm_2` | dm | Drilling Machine | 2 |
| `pm_1` | pm | Punching Machine | 1 |
| `hw_1` | hw | Human Workstation | 1 |

**Key observations:**
- Resources with suffix `_1` operate on shop floor 1; `_2` on shop floor 2.
- Shop floor 1 has more resource types (pm_1, hw_1, hbw_1) and handles the final processing and storage steps.
- Shop floor 2 has dm_2 and handles initial processing for some variants.
- No resource class has capacity > 1 (all single-unit resources).

---

## 2. Product Variants and Routing

9 variants observed, each with 1–2 cases. Only 3 variants have complete cases (WF_101, WF_102, WF_1106).

### Variant Summary

| Variant | Cases | Complete | Share | Steps | Early Exit Prob. | Terminal Activity |
|---------|-------|----------|-------|-------|------------------|-------------------|
| WF_101 | 2 | 1 | 13.3% | 15 | 50% | /hbw/store |
| WF_102 | 2 | 1 | 13.3% | 13 | 50% | /hbw/store |
| WF_103 | 2 | 0 | 13.3% | 14 | 100% | — |
| WF_104 | 1 | 0 | 6.7% | 15 | 100% | — |
| WF_105 | 2 | 0 | 13.3% | 12 | 100% | — |
| WF_108 | 1 | 0 | 6.7% | 13 | 100% | — |
| WF_109 | 1 | 0 | 6.7% | 14 | 100% | — |
| WF_1106 | 2 | 1 | 13.3% | 14 | 50% | /hbw/store |
| WF_1107 | 2 | 0 | 13.3% | 13 | 100% | — |

### Complete Variant Routings (High Confidence)

**WF_101** (15 steps, shop floor 2 → 1):
```
hbw_2/unload → vgr_2/pick_up → hbw_2/store_empty_bucket → vgr_1/pick_up →
ov_1/burn → ov_1/temper → mm_1/mill → mm_1/deburr → sm_1/sort →
vgr_1/pick_up → hw_1/human_review → vgr_1/pick_up → hbw_1/get_empty_bucket →
vgr_1/pick_up → hbw_1/store
```

**WF_102** (13 steps, shop floor 2 → 1):
```
hbw_2/unload → vgr_2/pick_up → wt_2/pick_up → mm_2/drill → sm_2/transport →
dm_2/lower → hbw_2/store_empty_bucket → vgr_1/pick_up → hw_1/human_review →
vgr_1/pick_up → hbw_1/get_empty_bucket → vgr_1/pick_up → hbw_1/store
```

**WF_1106** (14 steps, shop floor 2 → 1):
```
hbw_2/unload → vgr_2/pick_up → ov_2/burn → wt_2/pick_up → hbw_1/get_empty_bucket →
mm_2/transport_from_to → sm_2/transport → dm_2/cylindrical_drill →
vgr_1/pick_up → hw_1/human_review → vgr_1/pick_up → hbw_1/get_empty_bucket →
vgr_1/pick_up → hbw_1/store
```

### Common Structural Pattern
All variants follow a similar macro-structure:
1. **Start:** `/hbw/unload` on `hbw_2` (except WF_104, which starts mid-process)
2. **Transport:** `/vgr/pick_up_and_transport` on `vgr_2`
3. **Processing:** Variant-specific machining/thermal steps (burn, temper, mill, deburr, drill, punch, sort)
4. **Review:** `/hw/human_review` on `hw_1`
5. **End:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` on `hbw_1`

### Early Exits

| Variant | Exit Probability | Exit After Step | Exit Activity |
|---------|-----------------|-----------------|---------------|
| WF_101 | 50% | 12 | /hw/human_review (success) |
| WF_102 | 50% | 10 | /hw/human_review (success) |
| WF_103 | 100% | 13–14 | /vgr/pick_up (failure), /hbw/get_empty_bucket (success) |
| WF_104 | 100% | 15 | /vgr/pick_up (failure) |
| WF_105 | 100% | 9–12 | /vgr/pick_up (success), /hw/human_review (success) |
| WF_108 | 100% | 13 | /hbw/get_empty_bucket (success) |
| WF_109 | 100% | 14 | /hbw/get_empty_bucket (success) |
| WF_1106 | 50% | 9 | /vgr/pick_up (failure) |
| WF_1107 | 100% | 3–13 | /hbw/get_empty_bucket (success), /hbw/store_empty_bucket (success) |

**Note:** Early exit probabilities are very noisy (1–2 cases per variant). Many "exits" may reflect the observation window ending rather than true process abandonment.

---

## 3. Censoring Summary

| Category | Count | Cases |
|----------|-------|-------|
| Complete | 3 | WF_101_30, WF_102_31, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (stopped mid-window) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored | 0 | — |
| Initial WIP | 0 | — |

**Impact:** Only 16.7% of cases are complete. Routing estimates for 6 of 9 variants are based on incomplete cases and are low confidence. The 3 right-censored cases are excluded from routing estimation.

---

## 4. Control Logic

### 4.1 Queue Discipline

| Resource Class | Decisions | FIFO Agreement | Best Rule | Priority Order |
|---------------|-----------|---------------|-----------|----------------|
| **hbw** | 34 | 55.9% | **activity_priority** (97.1%) | /hbw/store > /hbw/store_empty_bucket > /hbw/get_empty_bucket > /hbw/unload |
| **vgr** | 10 | 100% | FIFO | — |
| Other classes | <5 each | — | FIFO (default) | — |

**Finding:** `hbw` resources use activity-based priority queuing. `/hbw/store` (completion) is highest priority, `/hbw/unload` (new case start) is lowest. This means completed cases are stored before new cases are unloaded — a "clear the queue" policy.

**Top overtaking pattern:** `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (55 occurrences). This is the dominant priority inversion.

### 4.2 Waiting Time Decomposition

| Resource Class | Instances | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|-----------|---------------|------------|----------------|------------|
| hbw | 46 | 289.0 | 0% | 0% | **100%** |
| vgr | 55 | 26.4 | 0% | 0% | **100%** |
| mm | 21 | 6.2 | 0% | 0% | **100%** |
| ov | 18 | 6.2 | 0% | 0% | **100%** |
| wt | 14 | 5.5 | 0% | 0% | **100%** |
| hw | 14 | 3.9 | 0% | 0% | **100%** |
| sm | 15 | 2.7 | 0% | 0% | **100%** |
| dm | 4 | 4.1 | 0% | 0% | **100%** |
| pm | 5 | 3.2 | 0% | 0% | **100%** |

**Finding:** 100% of all waiting time is **extraneous** — resources are idle while cases wait. This indicates the system is not resource-constrained; delays are caused by hand-off/transport/release control logic, not contention. The `/hbw/unload` activity has the highest mean wait (609 s), suggesting release control is the main bottleneck.

### 4.3 Release Control

| Metric | Value |
|--------|-------|
| Total releases | 17 |
| Max WIP | 12 |
| Time-averaged WIP | 6.7 |
| WIP at release (mean ± std) | 5.4 ± 3.1 |
| Release pattern | **Bursty** (6 bursts, mean size 2.8) |
| Burst IAT (mean) | 1.6 s |
| Gap IAT (mean) | 453.0 s |
| Completion-triggered | No (0% within 5s of completion) |

**Finding:** Cases arrive in bursts (mean 2.8 cases per burst, spaced ~1.6s apart), with long gaps between bursts (mean 453s). Release is **not** completion-triggered and **not** WIP-capped. This is an **open (bursty) release** pattern.

### 4.4 Intra-Case Concurrency

**Finding:** No intra-case concurrency detected. 0% of cases have overlapping steps. All variants are strictly sequential step chains.

---

## 5. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:

- **window:** t0 = 2021-07-06T15:08:27.914751+00:00, horizon = 3183.2s, terminal = /hbw/store, first = /hbw/unload
- **resources:** 15 resources, 8 classes, all capacity 1
- **variants:** 9 variants with full step sequences, resource assignments, and early exit probabilities
- **control_policies:** hbw = priority queue, vgr = FIFO, release = open (bursty), no intra-case concurrency
- **initial_state:** WIP = 0, 3 right-censored cases excluded
- **assumptions:** 10 modelling assumptions documented

---

## 6. Open Questions and Caveats

1. **Low completion rate (3/18):** Only 3 variants have complete routings. The 6 incomplete variants have routing estimates based on partial traces. Are the incomplete interior cases truly abandoned/scrap, or is there missing data?

2. **Early exit after human review:** WF_101 and WF_102 both exit after `/hw/human_review` in 50% of cases. Is this a rejection/scrap decision by the human reviewer?

3. **WF_104 missing first step:** The single WF_104 case starts at `/vgr/pick_up_and_transport` rather than `/hbw/unload`. Is the first step truly different, or is it missing data?

4. **Variant mix:** 9 variants with near-uniform distribution (11.1% each) from only 18 cases. Is this representative of the true production mix?

5. **Extraneous waiting:** All waiting is extraneous (resource idle). The `/hbw/unload` activity waits ~609s on average. Is this due to a release scheduler or batch processing logic not captured in the event log?

6. **Shop floor assignment:** Variants tend to use one shop floor for processing. Is this a fixed routing rule (e.g., odd variants → floor 1, even → floor 2), or is it dynamic?
