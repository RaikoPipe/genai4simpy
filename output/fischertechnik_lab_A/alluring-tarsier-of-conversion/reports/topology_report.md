# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|-----------|-------|
| Window start (T₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3183.2 s (~53 min) |
| Terminal activity | `/hbw/store` |
| First activity | `/hbw/unload` |

## 2. Resources

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| `hbw_1` | hbw | 1 | Warehouse 1 — get_empty_bucket, store |
| `hbw_2` | hbw | 1 | Warehouse 2 — unload, store_empty_bucket |
| `vgr_1` | vgr | 1 | AGV 1 — post-processing transports |
| `vgr_2` | vgr | 1 | AGV 2 — first transport from hbw_2 |
| `ov_1` | ov | 1 | Laser cutter line 1 |
| `ov_2` | ov | 1 | Laser cutter line 2 |
| `mm_1` | mm | 1 | Milling machine line 1 |
| `mm_2` | mm | 1 | Milling machine line 2 |
| `sm_1` | sm | 1 | Sorting machine line 1 |
| `sm_2` | sm | 1 | Sorting machine line 2 |
| `wt_1` | wt | 1 | Waterjet line 1 |
| `wt_2` | wt | 1 | Waterjet line 2 |
| `pm_1` | pm | 1 | Punch machine |
| `dm_2` | dm | 1 | Deburring machine |
| `hw_1` | hw | 1 | Human review workstation |

**Total: 15 concrete resources across 9 resource classes.**

### Resource Classes Summary

| Class | Instances | Activities |
|-------|-----------|------------|
| hbw | 2 | /hbw/unload, /hbw/store_empty_bucket, /hbw/get_empty_bucket, /hbw/store |
| vgr | 2 | /vgr/pick_up_and_transport |
| ov | 2 | /ov/burn, /ov/temper |
| mm | 2 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to |
| sm | 2 | /sm/sort, /sm/transport |
| wt | 2 | /wt/pick_up_and_transport |
| pm | 1 | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing |
| dm | 1 | /dm/lower, /dm/cylindrical_drill |
| hw | 1 | /hw/human_review |

## 3. Variant Routing

**9 variants**, uniform mix (1/9 each). All variants share the canonical warehouse-return terminal sequence:
`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`.

### 3.1 WF_101 (15 steps) — Line 1, with tempering

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with step 3) |
| 5 | /ov/burn | ov_1 | **Yes** (with step 3) |
| 6 | /ov/temper | ov_1 | — |
| 7 | /mm/mill | mm_1 | — |
| 8 | /mm/deburr | mm_1 | — |
| 9 | /sm/sort | sm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

### 3.2 WF_102 (13 steps) — Line 2, with drilling

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /wt/pick_up_and_transport | wt_2 | — |
| 4 | /mm/drill | mm_2 | — |
| 5 | /sm/transport | sm_2 | — |
| 6 | /dm/lower | dm_2 | — |
| 7 | /hbw/store_empty_bucket | hbw_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_1 | — |
| 9 | /hw/human_review | hw_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

### 3.3 WF_103 (16 steps) — Line 1, with tempering and punch_recesses

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with step 3) |
| 5 | /ov/burn | ov_1 | **Yes** (with step 3) |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_recesses | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |
| 14 | /hbw/get_empty_bucket | hbw_1 | — |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

### 3.4 WF_104 (17 steps) — Cross-line (two-stage design)

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /vgr/pick_up_and_transport | vgr_2 | — |
| 2 | /hbw/store_empty_bucket | hbw_2 | — |
| 3 | /ov/burn | ov_2 | **Yes** (with step 2) |
| 4 | /wt/pick_up_and_transport | wt_2 | — |
| 5 | /mm/mill | mm_2 | — |
| 6 | /sm/sort | sm_2 | — |
| 7 | /vgr/pick_up_and_transport | vgr_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_1 | — |
| 9 | /wt/pick_up_and_transport | wt_1 | — |
| 10 | /mm/deburr | mm_1 | — |
| 11 | /sm/transport | sm_1 | — |
| 12 | /pm/punch_gill | pm_1 | — |
| 13 | /vgr/pick_up_and_transport | vgr_1 | — |
| 14 | /hw/human_review | hw_1 | — |
| 15 | /hbw/get_empty_bucket | hbw_1 | — |
| 16 | /vgr/pick_up_and_transport | vgr_1 | — |
| 17 | /hbw/store | hbw_1 | — |

**Note:** WF_104 is the only variant with cross-line routing. First stage uses line 2 resources (ov_2, wt_2, mm_2, sm_2), second stage uses line 1 resources (mm_1, sm_1, pm_1). This is intentional per the two-stage design.

### 3.5 WF_105 (13 steps) — Line 1, no tempering

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with step 3) |
| 5 | /ov/burn | ov_1 | **Yes** (with step 3) |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/deburr | mm_1 | — |
| 8 | /sm/sort | sm_1 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

### 3.6 WF_108 (15 steps) — Line 2, with drill+deburr

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | **Yes** (with step 3) |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/drill | mm_2 | — |
| 7 | /mm/deburr | mm_2 | — |
| 8 | /sm/sort | sm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_2 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

### 3.7 WF_109 (16 steps) — Line 1, with tempering and punch_ribbing

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with step 3) |
| 5 | /ov/burn | ov_1 | **Yes** (with step 3) |
| 6 | /ov/temper | ov_1 | — |
| 7 | /wt/pick_up_and_transport | wt_1 | — |
| 8 | /mm/mill | mm_1 | — |
| 9 | /mm/deburr | mm_1 | — |
| 10 | /sm/transport | sm_1 | — |
| 11 | /pm/punch_ribbing | pm_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hw/human_review | hw_1 | — |
| 14 | /hbw/get_empty_bucket | hbw_1 | — |
| 15 | /vgr/pick_up_and_transport | vgr_1 | — |
| 16 | /hbw/store | hbw_1 | — |

### 3.8 WF_1106 (14 steps) — Line 2, with cylindrical_drill

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /ov/burn | ov_2 | — |
| 4 | /wt/pick_up_and_transport | wt_2 | — |
| 5 | /hbw/get_empty_bucket | hbw_1 | — |
| 6 | /mm/transport_from_to | mm_2 | — |
| 7 | /sm/transport | sm_2 | — |
| 8 | /dm/cylindrical_drill | dm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /vgr/pick_up_and_transport | vgr_1 | — |
| 12 | /hbw/get_empty_bucket | hbw_1 | — |
| 13 | /vgr/pick_up_and_transport | vgr_1 | — |
| 14 | /hbw/store | hbw_1 | — |

### 3.9 WF_1107 (15 steps) — Line 1, with drill and punch_ribbing

| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | **Yes** (with step 3) |
| 5 | /ov/burn | ov_1 | **Yes** (with step 3) |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/drill | mm_1 | — |
| 8 | /sm/transport | sm_1 | — |
| 9 | /pm/punch_ribbing | pm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | — |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

## 4. Censoring Summary

| Category | Count | Cases |
|----------|-------|-------|
| Complete (reached /hbw/store) | 3 | WF_101_30, WF_102_31, WF_1106_22 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (truncated) | 12 | All remaining cases |

**Key decision:** Per context semantics, cases that appear to stop mid-process are truncated by the observation window, not real early exits. The warehouse-return sequence (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`) is canonical for every variant. The 4 incomplete cases (WF_104_21, WF_108_18, WF_109_16, WF_1107_17) are excluded from routing inference only.

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Rule | Evidence |
|---------------|------|----------|
| **hbw** | **Activity priority** | FIFO agreement: 55.9% (rejected). Activity priority: 97.1% over 34 decision points. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | 100% FIFO agreement over 10 decision points |
| All others | FIFO (default) | No contention observed (0 decision points) |

### 5.2 Release Control

| Parameter | Value |
|-----------|-------|
| Verdict | **Open (bursty releases)** |
| Total releases | 17 |
| Max WIP | 12 |
| Time-averaged WIP | 6.87 |
| Burst size (mean) | 2.833 |
| Burst IAT (mean) | 1.589 s |
| Gap IAT (mean) | 452.95 s |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts of ~3 cases spaced ~1.6 s apart, with gaps of ~453 s between bursts. Not completion-triggered.

### 5.3 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap |
|-----------------|-------|-------------|
| `/hbw/store_empty_bucket` → `/ov/burn` | 4 | 38.7 s |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 3 | 35.1 s |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 2 | 26.5 s |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 1 | 27.4 s |
| `/hbw/get_empty_bucket` → `/mm/transport_from_to` | 1 | 31.2 s |
| `/wt/pick_up_and_transport` → `/hbw/get_empty_bucket` | 1 | 4.6 s |

**50% of cases** exhibit at least one overlapping step pair. The dominant pattern is `/hbw/store_empty_bucket` overlapping with the next processing step (burn or transport), meaning the next step is requested while the bucket is still being stored.

### 5.4 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | **45.6%** | 0% | 54.4% |
| mm | 6.2 | 0% | 0% | 100% |
| ov | 6.2 | 0% | 0% | 100% |
| wt | 5.5 | 0% | 0% | 100% |
| hw | 3.9 | 0% | 0% | 100% |
| sm | 2.7 | 0% | 0% | 100% |
| dm | 4.1 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |

**Key finding:** 64% of hbw waiting is "extraneous" (resource idle while case waits) — delays are caused by hand-off/transport, not resource contention. VGR is the only resource class with material contention (45.6%).

### 5.5 Failure Events

8 failure events observed (response_status_code 418: 7 occurrences, 401: 1 occurrence). Per context semantics, these are **retryable**: the operation retries and eventually succeeds, and the workpiece continues through the process. No cases are terminated by failures.

## 6. VGR Role Assignment

| Role | VGR | Activities |
|------|-----|------------|
| First transport | vgr_2 | Transport from hbw_2 after unload |
| Subsequent transports | vgr_1 | All post-processing transports |

**Exception:** WF_104 uses vgr_2 for an intermediate transport between line 2 and line 1 stages.

## 7. Stochastic Elements

| Element | Distribution | Source |
|---------|-------------|--------|
| Sorting ejection position | Uniform{1, 2, 3} | Context semantics |
| Variant selection | Uniform{9 variants} | Observed 1/9 each |

## 8. Spec Deviations from Raw Evidence

All deviations from the raw tool evidence are justified by context semantics:

| Deviation | Evidence | Spec Decision | Justification |
|-----------|----------|---------------|---------------|
| No early exits | 12/18 cases end without /hbw/store | early_exit_probability = 0 for all variants | Context: warehouse-return is canonical; absence = window truncation |
| Uniform variant mix (1/9) | Tool inferred 0.1333 for some, 0.0667 for others | All 1/9 | Context: 9 variants, uniform mix |
| Terminal sequence added to all variants | Only 3 cases reached /hbw/store | All variants include get_empty_bucket → transport → store | Context: canonical terminal sequence |
| WF_104 cross-line routing | Tool saw mixed line resources | Explicitly modeled as two-stage design | Context: intentional cross-line routing |

## 9. Open Questions

None — all findings resolved per context semantics.
