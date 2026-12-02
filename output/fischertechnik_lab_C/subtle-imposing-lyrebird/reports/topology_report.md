# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Window start (t₀) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| Window end | ~2021-07-01T20:19:24.734000+00:00 |
| Total activity instances | 379 |
| Total cases | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |

## 2. Resource Topology

15 concrete resources across 9 resource classes. Each resource has capacity 1.

| Resource | Class | Shop Floor | Activity Count |
|---|---|---|---|
| hbw_1 | hbw | 1 | 81 |
| hbw_2 | hbw | 2 | 213 |
| vgr_1 | vgr | 1 | 204 |
| vgr_2 | vgr | 2 | 108 |
| ov_1 | ov | 1 | 66 |
| ov_2 | ov | 2 | 54 |
| mm_1 | mm | 1 | 66 |
| mm_2 | mm | 2 | 57 |
| sm_1 | sm | 1 | 45 |
| sm_2 | sm | 2 | 51 |
| wt_1 | wt | 1 | 42 |
| wt_2 | wt | 2 | 45 |
| dm_2 | dm | 2 | 30 |
| hw_1 | hw | 1 | 51 |
| pm_1 | pm | 1 | 24 |

**Shop floor split:** Resources with suffix `_1` belong to shop floor 1, `_2` to shop floor 2.
- Shop floor 1: hbw_1, vgr_1, ov_1, mm_1, sm_1, wt_1, hw_1, pm_1
- Shop floor 2: hbw_2, vgr_2, ov_2, mm_2, sm_2, wt_2, dm_2

**Key observation:** Variants tend to use one shop floor consistently. Variants WF_101, WF_103, WF_105, WF_109, WF_1107 primarily use shop floor 1 resources (mm_1, ov_1, sm_1, wt_1). Variants WF_102, WF_104, WF_108, WF_1106 primarily use shop floor 2 resources (mm_2, ov_2, sm_2, wt_2). The vgr transport robots and hbw machines serve both floors.

## 3. Variant Routing

### 3.1 Variant Mix (all cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_1106 | 6 | 16.2% | 1 | 83.3% |
| WF_102 | 5 | 13.5% | 2 | 60.0% |
| WF_103 | 5 | 13.5% | 2 | 60.0% |
| WF_101 | 4 | 10.8% | 2 | 50.0% |
| WF_105 | 4 | 10.8% | 2 | 50.0% |
| WF_1107 | 4 | 10.8% | 1 | 75.0% |
| WF_104 | 3 | 8.1% | 0 | 100% |
| WF_108 | 3 | 8.1% | 1 | 66.7% |
| WF_109 | 3 | 8.1% | 2 | 33.3% |

### 3.2 Main Routing Sequences (from complete cases)

**WF_101** (16 steps, shop floor 1):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_102** (14 steps, shop floor 2):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/sm/transport` → `/dm/lower` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_103** (17 steps, shop floor 1):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_recesses` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_104** (23 steps, shop floor 2, **no complete cases** — low confidence):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/transport` → `/pm/punch_gill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/mill` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport`

**WF_105** (14 steps, shop floor 1):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_108** (15 steps, shop floor 2):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/drill` → `/mm/deburr` → `/sm/sort` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_109** (17 steps, shop floor 1):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/ov/temper` → `/wt/pick_up_and_transport` → `/mm/mill` → `/mm/deburr` → `/sm/transport` → `/pm/punch_ribbing` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_1106** (14 steps, shop floor 2):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/ov/burn` → `/wt/pick_up_and_transport` → `/mm/transport_from_to` → `/sm/transport` → `/dm/drill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

**WF_1107** (14 steps, shop floor 1):
`/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` → `/ov/burn` → `/mm/transport_from_to` → `/sm/transport` → `/pm/punch_gill` → `/vgr/pick_up_and_transport` → `/hw/human_review` → `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/vgr/pick_up_and_transport` → `/hbw/store`

### 3.3 Common Structure

All variants share a common backbone:
1. **Entry:** `/hbw/unload` (always at hbw_2)
2. **Transport to processing:** `/vgr/pick_up_and_transport` (vgr_2)
3. **Bucket management:** `/hbw/store_empty_bucket` (hbw_2)
4. **Processing phase:** variant-specific activities (burn, mill, drill, punch, etc.)
5. **Quality check:** `/hw/human_review` (hw_1)
6. **Exit:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` (hbw_1)

### 3.4 Early Exits

24 of 37 cases (64.9%) are incomplete interior cases — genuine early exits (scrap/abandonment), not window truncation.

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_101 | 50% | After `/hbw/unload` (failure) |
| WF_102 | 60% | After `/vgr/pick_up_and_transport` (success), `/mm/drill` (success) |
| WF_103 | 60% | After `/hw/human_review` (success), `/vgr/pick_up_and_transport` (failure/success) |
| WF_104 | 100% | After `/vgr/pick_up_and_transport` (failure/success), `/sm/sort` (success) |
| WF_105 | 50% | After `/sm/sort` (success) |
| WF_108 | 66.7% | After `/vgr/pick_up_and_transport` (success), `/sm/sort` (success) |
| WF_109 | 33.3% | After `/mm/deburr` (success) |
| WF_1106 | 83.3% | After `/dm/drill` (success), `/dm/cylindrical_drill` (success) |
| WF_1107 | 75% | After `/hbw/unload` (success), `/vgr/pick_up_and_transport` (failure), `/pm/punch_gill` (success) |

## 4. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Complete (first → terminal) | 13 | WF_101_25, WF_101_29, WF_102_28, WF_102_30, WF_103_24, WF_103_26, WF_105_17, WF_105_19, WF_108_16, WF_109_12, WF_109_14, WF_1106_16, WF_1107_14 |
| Incomplete interior (early exit) | 24 | All other cases |
| Right-censored (cut by window end) | 0 | — |
| Left-censored (started before window) | 0 | — |

**First activity:** `/hbw/unload` (all cases start here)
**Terminal activity:** `/hbw/store` (all complete cases end here)
**Initial WIP:** 0 (no cases in progress at window start)

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | FIFO Agreement | Best Rule | Decision |
|---|---|---|---|
| hbw | 50.8% | case_age (100%) | **Priority queue**: `/hbw/store_empty_bucket` > `/hbw/unload` |
| vgr | 100% | FIFO | FIFO |
| All others | N/A (no contention) | — | FIFO (default) |

**Evidence:** At hbw resources, 65 queue decisions were observed. `/hbw/store_empty_bucket` consistently overtook `/hbw/unload` (122 overtakes). The `case_age` rule (oldest case first) and `activity_priority` rule both achieve 100% agreement. FIFO is rejected at hbw.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0% | 47.1% |
| ov | 5.0 | 0% | 0% | 100% |
| wt | 6.5 | 0% | 0% | 100% |
| mm | 4.8 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |
| dm | 3.0 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |

**Key findings:**
- **hbw** is the main bottleneck: mean wait 177.9s, with 26% of waiting caused by prioritization (later-enabled steps overtaking) and 50% extraneous (resource idle while case waits — hand-off/transport delays).
- **vgr** has moderate contention (53%) but no prioritization.
- All other resources show 100% extraneous waiting — delays are caused by upstream hand-off/transport, not resource contention.

### 5.3 Release Control

| Parameter | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean) | 5.03 |
| Release pattern | Two-regime: bursts of mean size 3.08, gap between bursts mean 418.8s, intra-burst spacing mean 1.97s |
| Completion-triggered | 10.8% within 5s (lift 3.3× over chance) |

Releases come in bursts (12 bursts observed, sizes ranging from 1 to 9). There is no strict WIP cap or completion-triggered gate, but the burst pattern suggests batch release behavior.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Steps with overlap | 10.3% |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

The dominant concurrency pattern: after `/hbw/store_empty_bucket`, the next step (`/ov/burn` or `/vgr/pick_up_and_transport`) is requested before the bucket-storing operation completes. This is physically plausible — the system pre-emptively requests the next resource while the bucket is still being stored.

## 6. Failures

5 of 379 activity instances (1.3%) failed:
- 3 failures with HTTP 418 (precondition not met)
- 2 failures with HTTP 401 (not authorised)

Failed instances are retried as new activity instances of the same case. Early exits at `/hbw/unload` (failure) are observed for WF_101.

## 7. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:
- **window**: t₀, horizon, first/terminal activities
- **resources**: 15 resources, 9 classes, capacity 1 each
- **variants**: 9 variants with routing sequences, resource assignments, early exit probabilities
- **control_policies**: hbw priority queue, vgr FIFO, bursty release, intra-case concurrency
- **initial_state**: WIP = 0, no excluded cases
- **assumptions**: 12 modelling assumptions documented

## 8. Confidence Notes

- **Low confidence:** WF_104 routing (no complete cases; based on longest partial sequence).
- **Moderate confidence:** Variants with ≤2 complete cases (WF_101, WF_102, WF_103, WF_105, WF_108, WF_109, WF_1106, WF_1107).
- **High confidence:** Resource topology, queue discipline at hbw and vgr, release pattern, concurrency patterns.
- **Early exits:** 64.9% of cases exit before completion. This is a dominant feature of the system and must be modelled.
