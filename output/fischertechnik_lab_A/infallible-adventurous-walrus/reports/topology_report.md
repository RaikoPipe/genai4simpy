# Topology Report — Fischertechnik Lab A

## 1. Observation Window

| Parameter | Value |
|-----------|-------|
| Start (t₀) | 2021-07-06T15:08:27.914751+00:00 |
| Horizon | 3 183.2 s (~53 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Resources

| Resource | Class | Capacity | Role |
|----------|-------|----------|------|
| hbw_1 | hbw | 1 | High-bay warehouse (line 1, finished goods) |
| hbw_2 | hbw | 1 | High-bay warehouse (line 2, raw materials) |
| vgr_1 | vgr | 1 | VGR — subsequent transports (line 1) |
| vgr_2 | vgr | 1 | VGR — first transport from hbw_2 |
| ov_1 | ov | 1 | Oven (line 1) |
| ov_2 | ov | 1 | Oven (line 2) |
| mm_1 | mm | 1 | Milling machine (line 1) |
| mm_2 | mm | 1 | Milling/drilling machine (line 2) |
| sm_1 | sm | 1 | Sorting/transport machine (line 1) |
| sm_2 | sm | 1 | Sorting/transport machine (line 2) |
| wt_1 | wt | 1 | Water treatment (line 1) |
| wt_2 | wt | 1 | Water treatment (line 2) |
| hw_1 | hw | 1 | Human workstation (shared) |
| pm_1 | pm | 1 | Punching machine (shared) |
| dm_2 | dm | 1 | Drilling machine (line 2) |

**Total: 15 concrete resources across 8 resource classes.**

## 3. Censoring Summary

| Category | Count | Cases |
|----------|-------|-------|
| Complete (reached `/hbw/store`) | 3 | WF_101_31, WF_102_32, WF_1106_21 |
| Right-censored (cut by window end) | 3 | WF_104_21, WF_108_18, WF_109_16 |
| Incomplete interior (mid-process stop) | 12 | WF_101_31, WF_102_32, WF_103_29, WF_103_30, WF_104_20, WF_105_21, WF_105_22, WF_108_17, WF_109_15, WF_1106_21, WF_1107_16, WF_1107_17 |
| Left-censored | 0 | — |
| Initial WIP | 0 | — |

**Modelling decision:** Per the authoritative context, the end-of-process warehouse-return sequence (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`) is canonical for every variant. Cases that stop mid-process inside the window are attributed to time-window truncation, not to genuine early exits. Thus **no early exits are modelled**. The 4 cases excluded from routing inference are: WF_104_21, WF_108_18, WF_109_16, WF_1107_17.

## 4. Variant Routing Table

All 9 variants have uniform probability **p = 1/9 ≈ 0.1111** (18 cases ÷ 9 variants).

### WF_101 (15 steps) — Line 1 full process
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ (with prev) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /ov/temper | ov_1 | — |
| 7 | /mm/mill | mm_1 | — |
| 8 | /mm/deburr | mm_1 | — |
| 9 | /sm/sort | sm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | ✅ (with prev) |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

### WF_102 (13 steps) — Line 2 machining + line 1 review
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /wt/pick_up_and_transport | wt_2 | — |
| 4 | /mm/drill | mm_2 | — |
| 5 | /sm/transport | sm_2 | — |
| 6 | /dm/lower | dm_2 | — |
| 7 | /hbw/store_empty_bucket | hbw_2 | — |
| 8 | /vgr/pick_up_and_transport | vgr_1 | ✅ (with prev) |
| 9 | /hw/human_review | hw_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | ✅ (with prev) |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

### WF_103 (16 steps) — Line 1 with punching
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ (with prev) |
| 5 | /ov/burn | ov_1 | — |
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

### WF_104 (17 steps) — Cross-line two-stage design
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /vgr/pick_up_and_transport | vgr_2 | — |
| 2 | /hbw/store_empty_bucket | hbw_2 | — |
| 3 | /ov/burn | ov_2 | ✅ (with prev) |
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

**Note:** WF_104 is the only variant with intentional cross-line routing. Stage 1 uses line 2 resources (steps 1–7), stage 2 uses line 1 resources (steps 8–17). It does not start with `/hbw/unload`.

### WF_105 (13 steps) — Line 1 shortened process
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ (with prev) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/deburr | mm_1 | — |
| 8 | /sm/sort | sm_1 | — |
| 9 | /vgr/pick_up_and_transport | vgr_1 | — |
| 10 | /hw/human_review | hw_1 | — |
| 11 | /hbw/get_empty_bucket | hbw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/store | hbw_1 | — |

### WF_108 (15 steps) — Line 2 with cross-line review
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /ov/burn | ov_2 | ✅ (with prev) |
| 5 | /wt/pick_up_and_transport | wt_2 | — |
| 6 | /mm/drill | mm_2 | — |
| 7 | /mm/deburr | mm_2 | — |
| 8 | /sm/sort | sm_2 | — |
| 9 | /vgr/pick_up_and_transport | vgr_2 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | ✅ (with prev) |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

### WF_109 (16 steps) — Line 1 with ribbing punch
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ (with prev) |
| 5 | /ov/burn | ov_1 | — |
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

### WF_1106 (14 steps) — Line 2 with cylindrical drill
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
| 12 | /hbw/get_empty_bucket | hbw_1 | ✅ (with prev) |
| 13 | /vgr/pick_up_and_transport | vgr_1 | — |
| 14 | /hbw/store | hbw_1 | — |

### WF_1107 (15 steps) — Line 1 with ribbing punch
| Step | Activity | Resource | Concurrent? |
|------|----------|----------|-------------|
| 1 | /hbw/unload | hbw_2 | — |
| 2 | /vgr/pick_up_and_transport | vgr_2 | — |
| 3 | /hbw/store_empty_bucket | hbw_2 | — |
| 4 | /vgr/pick_up_and_transport | vgr_1 | ✅ (with prev) |
| 5 | /ov/burn | ov_1 | — |
| 6 | /wt/pick_up_and_transport | wt_1 | — |
| 7 | /mm/drill | mm_1 | — |
| 8 | /sm/transport | sm_1 | — |
| 9 | /pm/punch_ribbing | pm_1 | — |
| 10 | /vgr/pick_up_and_transport | vgr_1 | — |
| 11 | /hw/human_review | hw_1 | — |
| 12 | /vgr/pick_up_and_transport | vgr_1 | — |
| 13 | /hbw/get_empty_bucket | hbw_1 | ✅ (with prev) |
| 14 | /vgr/pick_up_and_transport | vgr_1 | — |
| 15 | /hbw/store | hbw_1 | — |

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Rule | Evidence |
|----------------|------|----------|
| **hbw** | **Activity priority** | FIFO agreement: 55.9% (rejected). Best rule: activity_priority at 97.1% over 34 decision points. Priority order: `/hbw/store` > `/hbw/store_empty_bucket` > `/hbw/get_empty_bucket` > `/hbw/unload`. |
| **vgr** | **FIFO** | FIFO agreement: 100% over 10 decision points. |
| All others | FIFO (default) | No contention observed (0 decision points with multiple waiting steps). |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritisation | Extraneous |
|----------------|--------------|------------|----------------|------------|
| hbw | 289.0 | 18.1% | 17.6% | **64.3%** |
| vgr | 26.4 | **45.6%** | 0.0% | 54.4% |
| mm | 6.2 | 0.0% | 0.0% | 100% |
| ov | 6.2 | 0.0% | 0.0% | 100% |
| wt | 5.5 | 0.0% | 0.0% | 100% |
| hw | 3.9 | 0.0% | 0.0% | 100% |
| pm | 3.2 | 0.0% | 0.0% | 100% |
| sm | 2.7 | 0.0% | 0.0% | 100% |
| dm | 4.1 | 0.0% | 0.0% | 100% |

**Key finding:** 64% of overall waiting is "extraneous" — the resource is idle while the case waits. This indicates hand-off/transport delays dominate, not resource contention. The hbw class has the longest mean wait (289 s) but most of it is extraneous (transport/hand-off time).

### 5.3 Release Control

| Parameter | Value |
|-----------|-------|
| Verdict | **Open (bursty releases)** |
| Max WIP | 12 |
| Time-averaged WIP | 7.09 |
| Release pattern | Two-regime: bursts of 2.6 cases (mean) spaced ~1.6 s apart, separated by gaps of ~377 s |
| Completion-triggered | 0% (no lift over chance) |

Releases come in bursts (7 bursts observed, sizes: 8, 1, 1, 2, 2, 3, 1). Not completion-triggered and not WIP-capped.

### 5.4 Intra-Case Concurrency

50% of cases exhibit overlapping steps. Top overlapping pairs:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|---------------|------------------|
| /hbw/store_empty_bucket | /ov/burn | 4 | 38.7 |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 3 | 35.1 |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 2 | 26.5 |

**Modelling decision:** Three concurrent pairs are modelled:
1. `/hbw/store_empty_bucket` → `/ov/burn`
2. `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport`
3. `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket`

These represent the system requesting the next resource before the previous one fully releases (pipelining).

## 6. Failure Handling

8 failure events (HTTP 418/401) are observed. Per the authoritative context, these are modelled as **retryable**: the operation retries and eventually succeeds, and the workpiece continues its process. No scrap or abandonment is modelled.

## 7. Stochastic Elements

| Element | Distribution | Source |
|---------|-------------|--------|
| Sorting machine ejection position | Uniform over {1, 2, 3} | Context directive |
| Variant mix | Uniform over 9 variants (p = 1/9) | 18 cases / 9 variants |
| Release pattern | Bursty (gap ~377 s, burst size ~2.6, burst IAT ~1.6 s) | detect_release_control |

## 8. Assumptions and Decisions

1. **Canonical end sequence:** The warehouse-return sequence (`/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`) is appended to every variant, even when absent in the observed data. Absence is attributed to time-window truncation.
2. **No early exits:** Cases stopping mid-process inside the window are treated as truncated, not as genuine process abandonments.
3. **WF_104 cross-line routing:** WF_104 uses a two-stage design (line 2 → line 1) and does not start with `/hbw/unload`. This is intentional.
4. **Role-based VGR assignment:** vgr_2 performs the first transport from hbw_2; vgr_1 performs all subsequent transports.
5. **Uniform variant mix:** All 9 variants have equal probability (1/9), based on 2 cases per variant in the 18-case sample.
6. **Excluded cases:** WF_104_21, WF_108_18, WF_109_16, WF_1107_17 are excluded from routing inference only.
