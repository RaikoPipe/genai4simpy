# Topology Report — Fischertechnik Lab B

## 1. Observation Window

| Parameter | Value |
|---|---|
| Window start (`t0`) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5 943.7 s (~99 min) |
| Window end | ~2021-06-30T17:03:37 UTC |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |

## 2. Censoring Summary

| Metric | Value |
|---|---|
| Total cases | 38 |
| Complete cases | 14 |
| Right-censored (cut by window end) | 0 |
| Left-censored (started before window) | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Key finding:** No cases are truncated by the observation window edges. All 24 incomplete cases end inside the window without reaching `/hbw/store`. These are genuine **early exits** (scrap, abandonment, or quality rejection) and must be modelled as such. Routing and variant-mix estimates are based on the 14 complete cases only.

## 3. Resource Topology

15 concrete resources across 9 resource classes. All resources have capacity 1.

| Resource | Class | Capacity | Activities served |
|---|---|---|---|
| `hbw_1` | hbw | 1 | `/hbw/get_empty_bucket`, `/hbw/store` |
| `hbw_2` | hbw | 1 | `/hbw/unload`, `/hbw/store_empty_bucket` |
| `vgr_1` | vgr | 1 | `/vgr/pick_up_and_transport` (shop floor 1) |
| `vgr_2` | vgr | 1 | `/vgr/pick_up_and_transport` (shop floor 2) |
| `mm_1` | mm | 1 | `/mm/mill`, `/mm/deburr`, `/mm/transport_from_to` |
| `mm_2` | mm | 1 | `/mm/mill`, `/mm/drill`, `/mm/deburr` |
| `ov_1` | ov | 1 | `/ov/burn`, `/ov/temper` |
| `ov_2` | ov | 1 | `/ov/burn` |
| `wt_1` | wt | 1 | `/wt/pick_up_and_transport` (shop floor 1) |
| `wt_2` | wt | 1 | `/wt/pick_up_and_transport` (shop floor 2) |
| `sm_1` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `sm_2` | sm | 1 | `/sm/sort`, `/sm/transport` |
| `pm_1` | pm | 1 | `/pm/punch_gill`, `/pm/punch_recesses`, `/pm/punch_ribbing` |
| `dm_2` | dm | 1 | `/dm/lower`, `/dm/cylindrical_drill` |
| `hw_1` | hw | 1 | `/hw/human_review` |

**Shop floor pattern:** Resources with suffix `_1` (shop floor 1) handle finishing operations (sorting, deburring, punching, final transport, human review, storage). Resources with suffix `_2` (shop floor 2) handle initial operations (unloading, initial transport, burning, milling/drilling).

## 4. Variant Routing

9 product variants discovered. Variant mix from all 38 released cases:

| Variant | Cases | Share | Completed | Early exit prob. | Main sequence length |
|---|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% | 16 steps |
| WF_102 | 5 | 13.2% | 2 | 60.0% | 13 steps |
| WF_103 | 5 | 13.2% | 0 | 100% | 13 steps |
| WF_104 | 5 | 13.2% | 2 | 60.0% | 19 steps |
| WF_105 | 4 | 10.5% | 2 | 50.0% | 14 steps |
| WF_108 | 3 | 7.9% | 2 | 33.3% | 15 steps |
| WF_109 | 4 | 10.5% | 0 | 100% | 13 steps |
| WF_1106 | 4 | 10.5% | 2 | 50.0% | 14 steps |
| WF_1107 | 2 | 5.3% | 2 | 0% | 15 steps |

### Common Routing Pattern

All variants share a common backbone:
1. **Initial phase (shop floor 2):** `/hbw/unload` → `/vgr/pick_up_and_transport` → optional `/hbw/store_empty_bucket` → `/ov/burn` → optional `/ov/temper`
2. **Processing phase:** variant-specific machining (`/mm/mill`, `/mm/drill`, `/mm/deburr`, `/sm/sort`, `/sm/transport`, `/pm/punch_*`, `/dm/lower`, `/dm/cylindrical_drill`)
3. **Quality gate:** `/hw/human_review` (common early exit point)
4. **Final phase (shop floor 1):** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

### Variant-Specific Activities

| Variant | Unique activities | Notes |
|---|---|---|
| WF_101 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/sort` | Heat treatment + milling path |
| WF_102 | `/mm/drill`, `/sm/transport`, `/dm/lower` | Drilling + lowering path |
| WF_103 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_recesses` | Punching recesses path |
| WF_104 | `/mm/mill`, `/sm/sort`, `/mm/deburr`, `/sm/transport`, `/pm/punch_gill` | Longest routing (19 steps), punch gill |
| WF_105 | `/mm/deburr`, `/sm/sort` | Short processing, early exit at sort |
| WF_108 | `/mm/drill`, `/mm/deburr`, `/sm/sort` | Drill + sort path |
| WF_109 | `/ov/temper`, `/mm/mill`, `/mm/deburr`, `/sm/transport`, `/pm/punch_ribbing` | Punch ribbing path |
| WF_1106 | `/mm/mill`, `/sm/transport`, `/dm/cylindrical_drill` | Cylindrical drilling path |
| WF_1107 | `/mm/transport_from_to`, `/sm/transport`, `/pm/punch_ribbing` | Transport + ribbing path |

### Early Exit Points

Early exits occur at specific activities (not window truncation):

| Variant | Early exit probability | Exit after activity | Exit probability |
|---|---|---|---|
| WF_101 | 66.7% | `/hw/human_review` | 75% |
| WF_101 | | `/vgr/pick_up_and_transport` | 25% |
| WF_102 | 60.0% | `/hbw/unload` (failure) | 33% |
| WF_102 | | `/hw/human_review` | 33% |
| WF_102 | | `/vgr/pick_up_and_transport` (failure) | 33% |
| WF_103 | 100% | `/ov/burn` | 20% |
| WF_103 | | `/hw/human_review` | 80% |
| WF_104 | 60.0% | `/hbw/unload` (failure) | 33% |
| WF_104 | | `/ov/burn` | 33% |
| WF_104 | | `/hw/human_review` | 33% |
| WF_105 | 50.0% | `/sm/sort` | 100% |
| WF_108 | 33.3% | `/hw/human_review` | 100% |
| WF_109 | 100% | `/hw/human_review` | 100% |
| WF_1106 | 50.0% | `/dm/cylindrical_drill` | 50% |
| WF_1106 | | `/hw/human_review` | 50% |
| WF_1107 | 0% | — | — |

`/hw/human_review` is the dominant early exit point across variants, suggesting quality rejection at the inspection station.

## 5. Control Logic

### 5.1 Queue Discipline

| Resource class | Decision points | Best rule | Agreement | FIFO rejected? |
|---|---|---|---|---|
| **hbw** | 66 | `case_age` (oldest case first) | 98.5% | **Yes** (FIFO: 50%) |
| **vgr** | 21 | `FIFO` | 100% | No |
| All others | — | — | — | Insufficient contention |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority — finishing)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority — starting)

The hbw resource class uses a **priority queue** (not FIFO). The dominant overtaking pattern is `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences), meaning the system prioritises bucket-handling operations over new case unloading.

**vgr** follows strict FIFO ordering (100% agreement over 21 decision points).

### 5.2 Waiting Time Decomposition

| Resource class | Steps | Mean wait (s) | Contention | Prioritisation | Extraneous |
|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 27.5% | **28.3%** | 44.2% |
| vgr | 127 | 23.0 | 49.5% | 0% | 50.5% |
| mm | 54 | 4.9 | 0% | 0% | 100% |
| ov | 47 | 5.0 | 0% | 0% | 100% |
| wt | 41 | 4.7 | 0% | 0% | 100% |
| sm | 37 | 2.3 | 0% | 0% | 100% |
| hw | 30 | 2.9 | 0% | 0% | 100% |
| dm | 8 | 2.3 | 0% | 0% | 100% |
| pm | 13 | 1.9 | 0% | 0% | 100% |

**Overall:** 29.5% contention, 22.6% prioritisation, 47.9% extraneous (resource idle while case waited).

**Key findings:**
- **hbw** is the main bottleneck: mean wait 144.8 s, with 28% of waiting caused by later-enabled steps overtaking (non-FIFO discipline).
- **vgr** shows 50% contention but also 50% extraneous waiting (hand-off delays between resources).
- All other resources show 100% extraneous waiting — delays are caused by upstream hand-offs, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 38 |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| WIP at release (mean ± std) | 5.0 ± 2.3 |
| Release pattern | Two-regime (bursts + gaps) |
| Burst size (mean) | 2.7 |
| Burst inter-arrival (mean) | 2.4 s |
| Gap inter-arrival (mean) | 394.7 s |
| Completion-triggered (within 5 s) | 2.6% (no lift over chance) |
| Completion-triggered (within 30 s) | 23.7% (lift 1.39) |

Releases come in **bursts** of 1–9 cases (mean 2.7), with short inter-arrival times within bursts (~2.4 s) and long gaps between bursts (~395 s). There is no strong WIP cap or completion-triggered release mechanism. The system operates with **open (bursty) arrivals**.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlapping steps | 68.4% (26/38) |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top overlapping activity pairs:**

| Previous activity | Next activity | Overlap count | Mean overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

**Interpretation:** The next step is often requested before the previous step completes. This is physically plausible: while the hbw is still storing an empty bucket, the system already triggers the next burn or transport operation. Three concurrent pairs are modelled:
1. `/hbw/store_empty_bucket` ∥ `/ov/burn`
2. `/hbw/store_empty_bucket` ∥ `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` ∥ `/vgr/pick_up_and_transport`

## 6. Summary of Modelling Decisions

| Aspect | Decision | Evidence |
|---|---|---|
| Terminal activity | `/hbw/store` | Inferred by detect_censoring |
| First activity | `/hbw/unload` | Inferred by detect_censoring |
| Resources | 15 concrete, 9 classes, capacity 1 each | discover_variant_routings |
| Queue discipline (hbw) | Priority queue | FIFO rejected (50% agreement), case_age 98.5% |
| Queue discipline (vgr) | FIFO | 100% agreement over 21 decisions |
| Queue discipline (others) | FIFO (default) | No contention observed |
| Release rule | Open (bursty) | No WIP cap, no completion trigger |
| Intra-case concurrency | 3 concurrent pairs | 68.4% cases have overlaps |
| Early exits | Modelled per variant | 24 interior incomplete cases (not truncation) |
| Variant mix | From all 38 cases | WF_101 (15.8%) to WF_1107 (5.3%) |

## 7. Assumptions

1. **No initial WIP:** All 38 cases start within the observation window; no cases were in progress at `t0`.
2. **Capacity 1 per resource:** Each physical machine processes one case at a time.
3. **Shop floor split:** Resources `_1` handle finishing (floor 1), resources `_2` handle initial processing (floor 2). This pattern is consistent across all variants.
4. **Early exits are quality-based:** Cases stopping at `/hw/human_review` are assumed to be rejected at quality inspection. Cases stopping at other activities may be due to precondition failures (HTTP 418/401).
5. **Failed activity retries:** 9 failed activity instances (2.0%) may be retried as new instances. Retries are modelled as part of the routing (additional steps for the same case).
6. **Bursty arrivals:** The two-regime arrival pattern (bursts of ~2.7 cases every ~395 s) is preserved as-is; no Poisson approximation is used.
7. **Extraneous waiting:** The 47.9% extraneous waiting (resource idle while case waits) reflects hand-off/transport delays between resources, not modelling errors.
