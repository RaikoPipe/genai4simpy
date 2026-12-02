# Topology Report — Fischertechnik Lab C

## 1. Dataset Summary

| Attribute | Value |
|-----------|-------|
| Source | `eventlog_cleaned.parquet` |
| Rows | 1,137 (379 activity instances × 3 lifecycle transitions) |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-01 18:48:23 → 20:19:24 UTC (~91 min, 5,462 s) |
| Successful completions | 374 (98.7%) |
| Failed completions | 5 (1.3%) |

## 2. Censoring Analysis

| Category | Count | Cases |
|----------|-------|-------|
| Complete cases | 13 | — |
| Right-censored (window end) | 0 | — |
| Left-censored (window start) | 0 | — |
| Incomplete interior (early exits) | 24 | WF_101_26, WF_101_28, WF_102_26, WF_102_27, WF_102_29, WF_103_25, WF_103_27, WF_103_28, WF_104_17, WF_104_18, WF_104_19, WF_105_18, WF_105_20, WF_108_14, WF_108_15, WF_109_13, WF_1106_15, WF_1106_17, WF_1106_18, WF_1106_19, WF_1106_20, WF_1107_12, WF_1107_13, WF_1107_15 |

- **Inferred first activity**: `/hbw/unload`
- **Inferred terminal activity**: `/hbw/store`
- **Initial WIP at window start**: 0 (empty system)
- **Routing estimation**: Based on 13 complete cases only; 24 incomplete interior cases represent real early exits (scrap/abandonment), not window truncation

## 3. Resources

### 3.1 Resource Inventory

| Resource | Class | Shop Floor | Capacity | Activities Served |
|----------|-------|------------|----------|-------------------|
| `dm_2` | dm | 2 | 1 | /dm/drill, /dm/cylindrical_drill, /dm/lower |
| `hbw_1` | hbw | 1 | 1 | /hbw/get_empty_bucket, /hbw/store |
| `hbw_2` | hbw | 2 | 1 | /hbw/unload, /hbw/store_empty_bucket |
| `hw_1` | hw | 1 | 1 | /hw/human_review |
| `mm_1` | mm | 1 | 1 | /mm/mill, /mm/deburr, /mm/transport_from_to |
| `mm_2` | mm | 2 | 1 | /mm/mill, /mm/deburr, /mm/drill, /mm/transport_from_to |
| `ov_1` | ov | 1 | 1 | /ov/burn, /ov/temper |
| `ov_2` | ov | 2 | 1 | /ov/burn |
| `pm_1` | pm | 1 | 1 | /pm/punch_recesses, /pm/punch_gill, /pm/punch_ribbing |
| `sm_1` | sm | 1 | 1 | /sm/sort, /sm/transport |
| `sm_2` | sm | 2 | 1 | /sm/sort, /sm/transport |
| `vgr_1` | vgr | 1 | 1 | /vgr/pick_up_and_transport |
| `vgr_2` | vgr | 2 | 1 | /vgr/pick_up_and_transport |
| `wt_1` | wt | 1 | 1 | /wt/pick_up_and_transport |
| `wt_2` | wt | 2 | 1 | /wt/pick_up_and_transport |

### 3.2 Shop Floor Architecture

- **Shop Floor 2** (`_2` suffix): Initial processing — unload, burn, drill, transport
- **Shop Floor 1** (`_1` suffix): Finishing — mill, deburr, sort, punch, human review, store
- All variants flow from shop floor 2 → shop floor 1

### 3.3 Resource Sharing

| Resource Class | Shared Resources | Activities |
|---------------|-----------------|------------|
| hbw | hbw_1, hbw_2 | get_empty_bucket, store, unload, store_empty_bucket |
| mm | mm_1, mm_2 | mill, deburr, drill, transport_from_to |
| ov | ov_1, ov_2 | burn, temper |
| sm | sm_1, sm_2 | sort, transport |
| vgr | vgr_1, vgr_2 | pick_up_and_transport (universal material handler) |
| wt | wt_1, wt_2 | pick_up_and_transport |

## 4. Product Variants

### 4.1 Variant Mix

| Variant | Probability | Cases | Completed | Early Exit Prob. | Steps |
|---------|-------------|-------|-----------|------------------|-------|
| WF_101 | 10.81% | 4 | 2 | 50.0% | 16 |
| WF_102 | 13.51% | 5 | 2 | 60.0% | 14 |
| WF_103 | 13.51% | 5 | 2 | 60.0% | 17 |
| WF_104 | 8.11% | 3 | 0 | 100.0% | 23 |
| WF_105 | 10.81% | 4 | 2 | 50.0% | 14 |
| WF_108 | 8.11% | 3 | 1 | 66.7% | 15 |
| WF_109 | 8.11% | 3 | 2 | 33.3% | 17 |
| WF_1106 | 16.22% | 6 | 1 | 83.3% | 14 |
| WF_1107 | 10.81% | 4 | 1 | 75.0% | 14 |

### 4.2 Common Routing Structure

All variants follow a three-phase pattern:

1. **Initial phase** (shop floor 2): `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn`
2. **Processing phase**: Variant-specific machining operations (mill, drill, deburr, punch, sort, transport, temper)
3. **Finishing phase** (shop floor 1): `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

### 4.3 Variant-Specific Processing Paths

| Variant | Key Processing Steps | Shop Floor |
|---------|---------------------|------------|
| WF_101 | burn → temper → mill → deburr → sort | 1 |
| WF_102 | burn → drill → transport → lower | 2 |
| WF_103 | burn → temper → mill → deburr → transport → punch_recesses | 1 |
| WF_104 | burn → sort → deburr → transport → punch_gill → burn → mill → sort | 1+2 |
| WF_105 | burn → deburr → sort | 1 |
| WF_108 | burn → drill → deburr → sort | 2 |
| WF_109 | burn → temper → mill → deburr → transport → punch_ribbing | 1 |
| WF_1106 | burn → transport → drill | 2 |
| WF_1107 | burn → transport → punch_gill | 1 |

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---------------|------------|----------|
| **hbw** | **Priority** | FIFO rejected (50.8% agreement, 65 decisions). Best: case_age/activity_priority (100%). Priority: `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | **FIFO** | 100% FIFO agreement (15 decisions) |
| dm, hw, mm, ov, pm, sm, wt | FIFO (default) | No contention observed |

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0.0% | 47.1% |
| dm | 3.0 | 0.0% | 0.0% | 100.0% |
| hw | 3.1 | 0.0% | 0.0% | 100.0% |
| mm | 4.8 | 0.0% | 0.0% | 100.0% |
| ov | 5.0 | 0.0% | 0.0% | 100.0% |
| pm | 3.2 | 0.0% | 0.0% | 100.0% |
| sm | 2.5 | 0.0% | 0.0% | 100.0% |
| wt | 6.5 | 0.0% | 0.0% | 100.0% |

**Key bottleneck**: `hbw` dominates waiting (mean 177.9s, p90 643.4s). 26% of hbw waiting is caused by later-enabled steps overtaking (non-FIFO), and 50% is extraneous (resource idle while case waits — hand-off/transport delays).

### 5.3 Release Control

- **Verdict**: Open (bursty releases)
- **12 bursts**, mean burst size 3.08 cases
- **Burst IAT**: 1.97s (mean), 1.08s (median)
- **Gap IAT**: 418.8s (mean), 416.8s (median)
- **Max WIP**: 9 cases; **Time-averaged WIP**: 6.07
- **WIP at release**: mean 5.03, median 5.0, range 0–8
- Only 10.8% of releases occur within 5s of a completion (not completion-triggered)

### 5.4 Intra-Case Concurrency

4 activity pairs show material temporal overlap:

| Previous | Next | Overlap Count | Mean Overlap (s) |
|----------|------|---------------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

- 81.1% of cases have at least one overlapping step pair
- 10.3% of steps overlap with their predecessor
- Mean overlapping steps per case: 1.05 (all), 1.46 (completed)

### 5.5 Early Exits

24 of 37 cases (64.9%) terminate mid-process inside the observation window. These are real process exits (scrap/abandonment/failure), not window truncation.

| Variant | Early Exit Prob. | Exit After N Steps | Exit Activities |
|---------|------------------|-------------------|-----------------|
| WF_101 | 50.0% | 0 | /hbw/unload (failure) |
| WF_102 | 60.0% | 6, 8, 12 | /vgr/pick_up_and_transport, /mm/drill |
| WF_103 | 60.0% | 3, 4, 12 | /hw/human_review, /vgr/pick_up_and_transport |
| WF_104 | 100.0% | 6, 15, 23 | /vgr/pick_up_and_transport, /sm/sort |
| WF_105 | 50.0% | 8 | /sm/sort |
| WF_108 | 66.7% | 7, 9 | /vgr/pick_up_and_transport, /sm/sort |
| WF_109 | 33.3% | 8 | /mm/deburr |
| WF_1106 | 83.3% | 7, 8 | /dm/drill, /dm/cylindrical_drill |
| WF_1107 | 75.0% | 1, 3, 8 | /pm/punch_gill, /vgr/pick_up_and_transport, /hbw/unload |

## 6. Modelling Assumptions

1. All 15 resources have capacity 1 (single-server queues).
2. hbw uses priority queue: `/hbw/store_empty_bucket` served before `/hbw/unload`.
3. vgr uses FIFO queue discipline.
4. All other resource classes default to FIFO (no contention observed).
5. Release pattern is open with bursty arrivals (12 bursts, mean size 3.08).
6. Intra-case concurrency modelled for 4 activity pairs.
7. Early exits modelled as probabilistic termination at specific activities.
8. WF_104 routing is the longest observed partial sequence (no complete cases).
9. 5 failed activity instances (1.3%) are treated as retries, not separate topology branches.
10. Shop floor 1 handles finishing; shop floor 2 handles initial processing.

## 7. Evidence Sources

| Finding | Tool | Evidence File |
|---------|------|---------------|
| Censoring | `detect_censoring` | `evidence/detect_censoring.json` |
| Variant routings | `discover_variant_routings` | `evidence/discover_variant_routings.json` |
| Queue disciplines | `test_dispatching_rules` | `evidence/test_dispatching_rules.json` |
| Waiting causes | `decompose_waiting_times` | `evidence/decompose_waiting_times.json` |
| Release control | `detect_release_control` | `evidence/detect_release_control.json` |
| Concurrency | `detect_intra_case_concurrency` | `evidence/detect_intra_case_concurrency.json` |
