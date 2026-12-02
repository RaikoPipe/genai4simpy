# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Property | Value |
|---|---|
| Start | 2021-07-01T18:48:23.227456+00:00 |
| End | 2021-07-01T20:19:24.734000+00:00 |
| Duration | 5 461.5 s (~91 min) |
| Cases observed | 37 |
| Activity instances | 379 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 374 / 379 (98.7 %) |

## 2. Resources

### 2.1 Resource Inventory

| Resource | Class | Capacity | Activities | Track |
|---|---|---|---|---|
| `ov_1` | ov | 1 | burn, temper | Shop-floor-1 |
| `ov_2` | ov | 1 | burn | Shop-floor-2 |
| `mm_1` | mm | 1 | mill, deburr, transport_from_to | Shop-floor-1 |
| `mm_2` | mm | 1 | mill, deburr, drill, transport_from_to | Shop-floor-2 |
| `wt_1` | wt | 1 | pick_up_and_transport | Shop-floor-1 |
| `wt_2` | wt | 1 | pick_up_and_transport | Shop-floor-2 |
| `sm_1` | sm | 1 | sort, transport | Shop-floor-1 |
| `sm_2` | sm | 1 | sort, transport | Shop-floor-2 |
| `vgr_1` | vgr | 1 | pick_up_and_transport | Shared (shop-floor-1 side) |
| `vgr_2` | vgr | 1 | pick_up_and_transport | Shared (shop-floor-2 side) |
| `pm_1` | pm | 1 | punch_recesses, punch_gill, punch_ribbing | Shop-floor-1 only |
| `dm_2` | dm | 1 | lower, drill, cylindrical_drill | Shop-floor-2 only |
| `hw_1` | hw | 1 | human_review | Shared |
| `hbw_1` | hbw | 1 | get_empty_bucket, store | Shop-floor-1 |
| `hbw_2` | hbw | 1 | unload, store_empty_bucket | Shop-floor-2 |

### 2.2 Track Architecture

The system has **two parallel production tracks** (shop-floor-1 and shop-floor-2) linked only for workpiece exchange:

- **Shop-floor-1**: `ov_1`, `mm_1`, `wt_1`, `sm_1`, `pm_1`, `hbw_1`
- **Shop-floor-2**: `ov_2`, `mm_2`, `wt_2`, `sm_2`, `dm_2`, `hbw_2`
- **Shared**: `vgr_1`, `vgr_2` (AGVs), `hw_1` (human review)

Variants WF_101, WF_103, WF_105, WF_109, WF_1107 route through shop-floor-1.
Variants WF_102, WF_104, WF_108, WF_1106 route through shop-floor-2.

## 3. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (end at `/hbw/store`) | 13 | WF_101_25, WF_101_29, WF_102_28, WF_102_30, WF_103_24, WF_103_26, WF_105_17, WF_105_19, WF_108_16, WF_109_12, WF_109_14, WF_1106_16, WF_1107_14 |
| Incomplete interior (success, non-terminal) | 20 | Missing data — observation window didn't capture full process |
| Incomplete interior (failure) | 4 | WF_101_26, WF_101_28, WF_103_27, WF_1107_13 — real scrap |
| Right-censored | 0 | — |
| Left-censored | 0 | — |

**Decision**: Only failure-state cases are modeled as early exits (real scrap). Success-at-non-terminal cases are treated as missing data per context_file instructions.

## 4. Variant Routing

### 4.1 Variant Mix (all cases)

| Variant | Cases | Share | Completed | Track |
|---|---|---|---|---|
| WF_1106 | 6 | 16.2% | 1 | Shop-floor-2 |
| WF_102 | 5 | 13.5% | 2 | Shop-floor-2 |
| WF_103 | 5 | 13.5% | 2 | Shop-floor-1 |
| WF_101 | 4 | 10.8% | 2 | Shop-floor-1 |
| WF_105 | 4 | 10.8% | 2 | Shop-floor-1 |
| WF_1107 | 4 | 10.8% | 1 | Shop-floor-1 |
| WF_104 | 3 | 8.1% | 0 | Shop-floor-2 (rework) |
| WF_108 | 3 | 8.1% | 1 | Shop-floor-2 |
| WF_109 | 3 | 8.1% | 2 | Shop-floor-1 |

### 4.2 Routing Sequences (from complete cases)

**WF_101** (shop-floor-1, 16 steps):
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → sort → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_102** (shop-floor-2, 14 steps):
`unload → vgr → store_empty_bucket → burn → wt → drill → transport → lower → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_103** (shop-floor-1, 17 steps):
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → transport → punch_recesses → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_104** (shop-floor-2, rework loop, 23 steps):
`unload → vgr → store_empty_bucket → burn → wt → sort → vgr → vgr → wt → deburr → transport → punch_gill → vgr → human_review → vgr → store_empty_bucket → burn → wt → mill → sort → vgr → vgr → vgr`
*Note: No complete cases. Longest partial sequence shows a rework loop after human_review failure.*

**WF_105** (shop-floor-1, 14 steps):
`unload → vgr → store_empty_bucket → vgr → burn → wt → deburr → sort → vgr → human_review → vgr → get_empty_bucket → vgr → store`

**WF_108** (shop-floor-2, 15 steps):
`unload → vgr → store_empty_bucket → burn → wt → drill → deburr → sort → vgr → vgr → human_review → vgr → get_empty_bucket → vgr → store`

**WF_109** (shop-floor-1, 17 steps):
`unload → vgr → store_empty_bucket → vgr → burn → temper → wt → mill → deburr → transport → punch_ribbing → vgr → human_review → get_empty_bucket → vgr → vgr → store`

**WF_1106** (shop-floor-2, 14 steps):
`unload → vgr → store_empty_bucket → burn → wt → transport_from_to → transport → drill → vgr → human_review → vgr → get_empty_bucket → vgr → store`

**WF_1107** (shop-floor-1, 14 steps):
`unload → vgr → store_empty_bucket → vgr → burn → transport_from_to → transport → punch_gill → vgr → human_review → get_empty_bucket → vgr → vgr → store`

### 4.3 Early Exits (failure-state scrap only)

| Variant | Early Exit Prob. | Exit Point | Evidence |
|---|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) | 2/4 cases failed at unload |
| WF_103 | 20% | `/vgr/pick_up_and_transport` (failure) | 1/5 cases failed at vgr |
| WF_104 | 33% | `/vgr/pick_up_and_transport` (failure) | 1/3 cases failed at vgr |
| WF_1107 | 25% | `/vgr/pick_up_and_transport` (failure) | 1/4 cases failed at vgr |
| WF_102, WF_105, WF_108, WF_109, WF_1106 | 0% | — | No failure-state cases |

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Best Rule | FIFO Agreement | Decision |
|---|---|---|---|
| **hbw** | case_age (100%) | 50.8% | **Priority queue**: `/hbw/store_empty_bucket` > `/hbw/unload` |
| **vgr** | FIFO (100%) | 100% | FIFO |

**Evidence**: `test_dispatching_rules` over 80 decision points. hbw has 65 decisions where `store_empty_bucket` overtakes `unload` 122 times. This is modeled with `simpy.PriorityResource`.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 24.2% | 26.9% | 48.9% |
| vgr | 19.4 | 58.2% | 0% | 41.8% |
| All others | <7 | 0% | 0% | 100% |

**Key finding**: Only hbw and vgr show material contention. All other resources have 100% extraneous waiting (idle while case waits), indicating hand-off/transport delays rather than resource bottlenecks.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| Number of bursts | 12 |
| Mean burst size | 3.1 |
| Burst IAT | 2.0 s |
| Gap IAT | 418.8 s |

Releases come in bursts of ~3 cases spaced ~2 s apart, with gaps of ~419 s between bursts. Not completion-triggered (only 8.1% within 5 s of completion vs 3.2% chance).

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 4 | 23.8 |

**81.1% of cases** have at least one overlapping step pair. The dominant pattern is `store_empty_bucket` overlapping with the next activity (burn or vgr transport), meaning the next step is requested before the previous one releases its resource.

**Modeling decision**: The pairs `(store_empty_bucket, burn)` and `(store_empty_bucket, vgr)` are modeled as concurrent steps.

## 6. Initial State

| Property | Value |
|---|---|
| WIP at window start | 0 (all cases start with `/hbw/unload` within the window) |
| Cases in progress | None |
| Excluded from estimation | None |

## 7. Deviations from Tool Evidence

All deviations are in early-exit probabilities. The tool `discover_variant_routings` counts ALL incomplete cases as early exits. The spec overrides this to count only **failure-state** cases as early exits, per context_file instructions:

> "Truncated cases: drop 1–2 activity stubs ending on non-terminal activity with no complete/failure (missing data); keep short sequences ending on a failure state (real scrap). Use lifecycle:state to disambiguate."

| Variant | Tool early_exit | Spec early_exit | Reason |
|---|---|---|---|
| WF_102 | 0.60 | 0.00 | 3 incomplete cases all end with success state (missing data) |
| WF_103 | 0.60 | 0.20 | 2 of 3 incomplete cases end with success; 1 with failure |
| WF_104 | 1.00 | 0.33 | 2 of 3 incomplete cases end with success; 1 with failure |
| WF_105 | 0.50 | 0.00 | 2 incomplete cases both end with success |
| WF_108 | 0.67 | 0.00 | 2 incomplete cases both end with success |
| WF_109 | 0.33 | 0.00 | 1 incomplete case ends with success |
| WF_1106 | 0.83 | 0.00 | 5 incomplete cases all end with success |
| WF_1107 | 0.75 | 0.25 | 2 of 3 incomplete cases end with success; 1 with failure |

## 8. Modelling Assumptions

1. WF_104 rework loop (human_review failure → reprocess) modeled as a single linear sequence with repeated activities.
2. Early exits only model failure-state cases as real scrap; success-at-non-terminal cases treated as missing data.
3. WF_1106 modeled as single process with conditional routing, not separate variants.
4. Two parallel production tracks are separate capacity pools linked only for workpiece exchange.
5. pm and hw are shop-floor-1 only; dm is shop-floor-2 only — single-instance resources.
6. hbw_1 handles get_empty_bucket and store (shop-floor-1); hbw_2 handles unload and store_empty_bucket (shop-floor-2).
7. hbw queue uses activity priority (store_empty_bucket > unload) based on case_age rule.
8. vgr queue uses FIFO discipline.
9. Release pattern is open with bursty arrivals.
10. All waiting at non-hbw resources is extraneous (hand-off/transport delays).
