# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|-----------|-------|
| Start (t0) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| First activity | `/hbw/unload` |
| Terminal activity | `/hbw/store` |
| Cases observed | 37 |
| Activity instances | 379 (374 success, 5 failure) |

## 2. Resource Topology

15 concrete resources across 9 resource classes, distributed over two shop floors.

| Resource | Class | Shop Floor | Capacity |
|----------|-------|------------|----------|
| `hbw_1` | hbw (High Bay Warehouse) | 1 | 1 |
| `hbw_2` | hbw (High Bay Warehouse) | 2 | 1 |
| `vgr_1` | vgr (Vertical Gantry Robot) | 1 | 1 |
| `vgr_2` | vgr (Vertical Gantry Robot) | 2 | 1 |
| `ov_1` | ov (Oven) | 1 | 1 |
| `ov_2` | ov (Oven) | 2 | 1 |
| `mm_1` | mm (Milling Machine) | 1 | 1 |
| `mm_2` | mm (Milling Machine) | 2 | 1 |
| `sm_1` | sm (Sanding Machine) | 1 | 1 |
| `sm_2` | sm (Sanding Machine) | 2 | 1 |
| `hw_1` | hw (Human Workstation) | 1 | 1 |
| `dm_1` | dm (Delivery Machine) | 1 | 1 |
| `dm_2` | dm (Delivery Machine) | 2 | 1 |
| `nfc_1` | nfc (NFC Reader) | 1 | 1 |
| `nfc_2` | nfc (NFC Reader) | 2 | 1 |

**Note:** `dm_1`, `nfc_1`, and `nfc_2` appear in the resource list but are not actively used in the observed variant routings. Only `dm_2` is used (by WF_102 and WF_1106).

## 3. Censoring Analysis

| Metric | Value |
|--------|-------|
| Complete cases | 13 / 37 (35.1%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 / 37 (64.9%) |
| Initial WIP at window start | 0 |

**Key finding:** 24 cases end inside the observation window without reaching `/hbw/store`. These are **not** window truncation (they are not right-censored) — they represent genuine early exits (scrap, abandonment, or conditional process termination). Routing and variant-mix estimates must use complete cases only.

## 4. Variant Routing

### 4.1 Variant Mix (all cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---------|-------|-------|-----------|------------------|
| WF_1106 | 6 | 16.2% | 1 | 83.3% |
| WF_102 | 5 | 13.5% | 2 | 60.0% |
| WF_103 | 5 | 13.5% | 2 | 60.0% |
| WF_101 | 4 | 10.8% | 2 | 50.0% |
| WF_105 | 4 | 10.8% | 2 | 50.0% |
| WF_1107 | 4 | 10.8% | 1 | 75.0% |
| WF_104 | 3 | 8.1% | 0 | 100% |
| WF_108 | 3 | 8.1% | 1 | 66.7% |
| WF_109 | 3 | 8.1% | 2 | 33.3% |

### 4.2 Main Sequences (from complete cases)

**WF_101** (16 steps, shop floor 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_102** (14 steps, shop floor 2):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_103** (17 steps, shop floor 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_104** (23 steps, mixed floors — no complete cases):
Longest partial sequence observed. Routing is uncertain; subject to revision with more data.

**WF_105** (14 steps, shop floor 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_108** (15 steps, shop floor 2):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_109** (17 steps, shop floor 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_1106** (14 steps, shop floor 2):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /dm/drill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_1107** (14 steps, shop floor 1):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /mm/transport_from_to → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

### 4.3 Common Structure

All variants share a common backbone:
1. **Entry:** `/hbw/unload` (always on `hbw_2`)
2. **Transport:** `/vgr/pick_up_and_transport` (always on `vgr_2`)
3. **Store empty bucket:** `/hbw/store_empty_bucket` (always on `hbw_2`)
4. **Processing phase:** variant-specific (burn, mill, drill, punch, etc.)
5. **Quality check:** `/hw/human_review` (always on `hw_1`)
6. **Exit:** `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store` (always on shop floor 1 resources)

### 4.4 Early Exit Points

| Variant | Early Exit Prob. | Exit After (activity) |
|---------|------------------|----------------------|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (67%), `/mm/drill` (33%) |
| WF_103 | 60% | `/hw/human_review` (33%), `/vgr/pick_up_and_transport` (33% failure, 33% success) |
| WF_104 | 100% | `/vgr/pick_up_and_transport` (33%), `/sm/sort` (33%), `/vgr/pick_up_and_transport` failure (33%) |
| WF_105 | 50% | `/sm/sort` (100%) |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport` (50%), `/sm/sort` (50%) |
| WF_109 | 33.3% | `/mm/deburr` (100%) |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/hbw/unload` (33%), `/pm/punch_gill` (33%), `/vgr/pick_up_and_transport` failure (33%) |

## 5. Queue Disciplines

| Resource Class | Decision Points | FIFO Agreement | Best Rule | Verdict |
|---------------|-----------------|----------------|-----------|---------|
| **hbw** | 65 | 50.8% | case_age (100%) | **NOT FIFO** — priority queue |
| **vgr** | 15 | 100% | FIFO | FIFO |
| Other classes | — | — | — | No contention observed |

### hbw Priority Order
`/hbw/store_empty_bucket` is served before `/hbw/unload` (122 overtakes observed). Model with `simpy.PriorityResource` using activity priority.

## 6. Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|-------|---------------|------------|----------------|------------|
| hbw | 98 | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 104 | 19.4 | 52.9% | 0% | 47.1% |
| wt | 29 | 6.5 | 0% | 0% | 100% |
| ov | 40 | 5.0 | 0% | 0% | 100% |
| mm | 41 | 4.8 | 0% | 0% | 100% |
| sm | 32 | 2.5 | 0% | 0% | 100% |
| pm | 8 | 3.2 | 0% | 0% | 100% |
| hw | 17 | 3.1 | 0% | 0% | 100% |
| dm | 10 | 3.0 | 0% | 0% | 100% |

**Key findings:**
- **hbw** is the main bottleneck: mean wait 177.9s, with 26% of waiting due to prioritization (non-FIFO overtaking) and 50% extraneous (hand-off/transport delays).
- **vgr** shows 53% contention (resource busy) but is FIFO-consistent.
- All other resources show 100% extraneous waiting — delays are caused by upstream hand-offs, not resource contention.

## 7. Release Control

| Metric | Value |
|--------|-------|
| Verdict | **Open (bursty releases)** |
| Total releases | 37 |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean ± std) | 5.03 ± 1.91 |
| Burst count | 12 |
| Mean burst size | 3.08 |
| Burst IAT (mean) | 1.97 s |
| Gap IAT (mean) | 418.83 s |
| Completion-triggered (within 5s) | 10.8% (lift 3.34x over chance) |

Releases come in bursts of ~3 cases spaced ~2s apart, with gaps of ~419s between bursts. Not completion-triggered or WIP-capped.

## 8. Intra-Case Concurrency

| Metric | Value |
|--------|-------|
| Cases with overlap | 81.1% |
| Steps overlapping | 10.3% |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

### Top Overlapping Pairs

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|-------------------|---------------|-------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Modeling implication:** These pairs must be modeled as concurrent (next step requested before previous releases its resource), not as a strictly sequential chain.

## 9. Control Logic Summary

| Policy | Decision | Evidence |
|--------|----------|----------|
| Queue discipline (hbw) | Priority: `/hbw/store_empty_bucket` > `/hbw/unload` | case_age 100% vs FIFO 51% (65 decisions) |
| Queue discipline (vgr) | FIFO | 100% agreement (15 decisions) |
| Queue discipline (other) | FIFO (default) | No contention observed |
| Release rule | Open, bursty | 12 bursts, mean size 3.1, gap IAT 419s |
| Intra-case concurrency | 4 concurrent pairs | 81% of cases show overlap |
| Early exits | Modeled per variant | 24/37 cases exit before `/hbw/store` |

## 10. Assumptions and Caveats

1. All resources have capacity 1 (single-server queues).
2. Two shop floors (_1 and _2) operate in parallel; variants are assigned to one floor based on observed routing.
3. WF_104 has no complete cases; its routing is the longest observed partial sequence and is subject to revision.
4. 5 failed activity instances (lifecycle:state=failure) are treated as early exit points.
5. Early exit probabilities are estimated from all cases, not just complete cases.
6. The observation window starts with 0 WIP; no initial cases in progress.
7. `dm_1`, `nfc_1`, and `nfc_2` are listed as resources but not actively used in observed routings.
8. Waiting times at non-hbw/non-vgr resources are entirely extraneous (hand-off/transport delays), not resource contention.
