# Topology Report — Fischertechnik Lab B

## 1. Observation Window

| Parameter | Value |
|---|---|
| Window start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Horizon | 5943.7 s (~99 min) |
| Total event rows | 1383 |
| Activity instances | 461 |
| Cases observed | 38 |
| Complete cases | **0** |

## 2. Censoring Summary

| Category | Count | Cases |
|---|---|---|
| Left-censored (initial WIP) | 4 | WF_101_13, WF_102_14, WF_103_14, WF_104_7 |
| Right-censored (cut by window end) | 1 | WF_108_9 |
| Incomplete interior (early exits / failures) | 33 | All remaining cases |
| **Complete** | **0** | — |

- All 4 left-censored cases first appear at `/hbw/unload` on `hbw_2`.
- **No cases are complete** within the observation window. All routing estimates are based on the longest observed partial sequences and carry low confidence.
- 9 failures observed (`response_status_code` 418 or 401); retries appear as new activity instances.

## 3. Resources

15 concrete resources across 9 resource classes:

| Resource | Class | Observed activity instances |
|---|---|---|
| `vgr_1` | vgr (vertical gripper) | 255 |
| `vgr_2` | vgr (vertical gripper) | 126 |
| `hbw_1` | hbw (high-bay warehouse) | 90 |
| `hbw_2` | hbw (high-bay warehouse) | 222 |
| `mm_1` | mm (milling machine) | 111 |
| `mm_2` | mm (milling machine) | 51 |
| `ov_1` | ov (oven) | 105 |
| `ov_2` | ov (oven) | 36 |
| `sm_1` | sm (sorting machine) | 69 |
| `sm_2` | sm (sorting machine) | 42 |
| `wt_1` | wt (wheel transporter) | 81 |
| `wt_2` | wt (wheel transporter) | 42 |
| `pm_1` | pm (punching machine) | 39 |
| `hw_1` | hw (human workstation) | 90 |
| `dm_2` | dm (drilling machine) | 24 |

### Resource Classes Summary

| Class | Capacity | Instances |
|---|---|---|
| vgr | 2 | vgr_1, vgr_2 |
| hbw | 2 | hbw_1, hbw_2 |
| mm | 2 | mm_1, mm_2 |
| ov | 2 | ov_1, ov_2 |
| sm | 2 | sm_1, sm_2 |
| wt | 2 | wt_1, wt_2 |
| pm | 1 | pm_1 |
| hw | 1 | hw_1 |
| dm | 1 | dm_2 |

## 4. Product Variants and Routing Topologies

9 variants observed. All routings are the longest observed partial sequences (no complete cases).

### Variant Mix

| Variant | Share | Cases | Steps (longest observed) |
|---|---|---|---|
| WF_101 | 15.8% | 5 | 16 |
| WF_102 | 13.2% | 4 | 13 |
| WF_103 | 13.2% | 4 | 13 |
| WF_104 | 13.2% | 4 | 19 |
| WF_105 | 10.5% | 4 | 14 |
| WF_108 | 7.9% | 2 | 15 |
| WF_109 | 10.5% | 4 | 13 |
| WF_1106 | 10.5% | 4 | 14 |
| WF_1107 | 5.3% | 2 | 15 |

### Routing Details per Variant

#### WF_101 (15.8%, 5 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → ov_1: /ov/burn → ov_1: /ov/temper
→ wt_1: /wt/pick_up_and_transport → mm_1: /mm/mill → mm_1: /mm/deburr → sm_1: /sm/sort
→ vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review → hbw_1: /hbw/get_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → vgr_1: /vgr/pick_up_and_transport
→ hbw_1: /hbw/store
```
- Early exits: 60% after step 12 (`/hw/human_review`), 40% after step 15 (`/vgr/pick_up_and_transport`)
- Path: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1

#### WF_102 (13.2%, 4 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ ov_2: /ov/burn → wt_2: /wt/pick_up_and_transport → mm_2: /mm/drill → sm_2: /sm/transport
→ dm_2: /dm/lower → vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review
→ vgr_1: /vgr/pick_up_and_transport → hbw_1: /hbw/get_empty_bucket [concurrent]
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → hbw_1: /hbw/store
```
- Early exits: 25% at step 0 (failure at `/hbw/unload`), 25% at step 8, 25% at step 10, 25% at step 13
- Path: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → hbw_1

#### WF_103 (13.2%, 4 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → ov_1: /ov/burn → ov_1: /ov/temper
→ wt_1: /wt/pick_up_and_transport → mm_1: /mm/mill → mm_1: /mm/deburr → sm_1: /sm/transport
→ pm_1: /pm/punch_recesses → vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review
```
- Early exits: 100% after step 13 (`/hw/human_review`)
- Path: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1

#### WF_104 (13.2%, 4 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ ov_2: /ov/burn [concurrent] → wt_2: /wt/pick_up_and_transport → mm_2: /mm/mill
→ sm_2: /sm/sort → vgr_2: /vgr/pick_up_and_transport → vgr_1: /vgr/pick_up_and_transport
→ wt_1: /wt/pick_up_and_transport → mm_1: /mm/deburr → sm_1: /sm/transport
→ pm_1: /pm/punch_gill → vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review
→ vgr_1: /vgr/pick_up_and_transport → hbw_1: /hbw/get_empty_bucket [concurrent]
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → hbw_1: /hbw/store
```
- Early exits: 25% at step 0 (failure), 25% at step 4, 25% at step 14, 25% at step 18
- Longest variant (19 steps); uses both production lines (mm_2/sm_2/dm_2 and mm_1/sm_1/pm_1)

#### WF_105 (10.5%, 4 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → ov_1: /ov/burn
→ wt_1: /wt/pick_up_and_transport → mm_1: /mm/deburr → sm_1: /sm/sort
→ vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review
→ vgr_1: /vgr/pick_up_and_transport → hbw_1: /hbw/get_empty_bucket [concurrent]
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → hbw_1: /hbw/store
```
- Early exits: 50% after step 8 (`/sm/sort`), 50% after step 14 (`/hbw/store`)
- Path: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → vgr_1 → hw_1 → hbw_1

#### WF_108 (7.9%, 2 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ ov_2: /ov/burn [concurrent] → wt_2: /wt/pick_up_and_transport → mm_2: /mm/drill
→ mm_2: /mm/deburr → sm_2: /sm/sort → vgr_2: /vgr/pick_up_and_transport
→ vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review → hbw_1: /hbw/get_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → vgr_1: /vgr/pick_up_and_transport
→ hbw_1: /hbw/store
```
- Early exits: 50% after step 10 (`/hw/human_review`), 50% after step 15 (`/hbw/store`)
- Path: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → vgr_2 → vgr_1 → hw_1 → hbw_1

#### WF_109 (10.5%, 4 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → ov_1: /ov/burn → ov_1: /ov/temper
→ wt_1: /wt/pick_up_and_transport → mm_1: /mm/mill → mm_1: /mm/deburr → sm_1: /sm/transport
→ pm_1: /pm/punch_ribbing → vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review
```
- Early exits: 100% after step 13 (`/hw/human_review`)
- Path: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1

#### WF_1106 (10.5%, 4 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ ov_2: /ov/burn [concurrent] → wt_2: /wt/pick_up_and_transport → mm_2: /mm/mill
→ sm_2: /sm/transport → dm_2: /dm/cylindrical_drill → vgr_1: /vgr/pick_up_and_transport
→ hw_1: /hw/human_review → hbw_1: /hbw/get_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → vgr_1: /vgr/pick_up_and_transport
→ hbw_1: /hbw/store
```
- Early exits: 25% after step 8 (`/dm/cylindrical_drill`), 25% after step 10 (`/hw/human_review`), 50% after step 14 (`/hbw/store`)
- Path: hbw_2 → vgr_2 → hbw_2 → ov_2 → wt_2 → mm_2 → sm_2 → dm_2 → vgr_1 → hw_1 → hbw_1

#### WF_1107 (5.3%, 2 cases)
```
hbw_2: /hbw/unload → vgr_2: /vgr/pick_up_and_transport → hbw_2: /hbw/store_empty_bucket
→ vgr_1: /vgr/pick_up_and_transport [concurrent] → ov_1: /ov/burn
→ wt_1: /wt/pick_up_and_transport → mm_1: /mm/transport_from_to → sm_1: /sm/transport
→ pm_1: /pm/punch_ribbing → vgr_1: /vgr/pick_up_and_transport → hw_1: /hw/human_review
→ hbw_1: /hbw/get_empty_bucket → vgr_1: /vgr/pick_up_and_transport [concurrent]
→ vgr_1: /vgr/pick_up_and_transport → hbw_1: /hbw/store
```
- Early exits: 100% after step 15 (`/hbw/store`)
- Path: hbw_2 → vgr_2 → hbw_2 → vgr_1 → ov_1 → wt_1 → mm_1 → sm_1 → pm_1 → vgr_1 → hw_1 → hbw_1

### Common Routing Patterns

All variants share a common structure:
1. **Retrieval**: `/hbw/unload` from `hbw_2`, transport by `vgr_2`, store empty bucket at `hbw_2`
2. **Processing**: Varies by variant (burn/temper at oven, milling/deburring/drilling at mm, sorting/punching at sm/pm, lowering/drilling at dm)
3. **Quality check**: `/hw/human_review` at `hw_1`
4. **Return**: Get empty bucket from `hbw_1`, transport by `vgr_1`, store at `hbw_1`

Two production lines are evident:
- **Line 1** (primary): `ov_1` → `wt_1` → `mm_1` → `sm_1` → `pm_1`
- **Line 2** (secondary): `ov_2` → `wt_2` → `mm_2` → `sm_2` → `dm_2`

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Priority** (activity-based) | FIFO rejected: 50% agreement vs 98.5% for case_age over 66 decisions |
| vgr | FIFO | 100% FIFO agreement over 21 decisions |
| mm, ov, sm, pm, dm, wt, hw | FIFO (default) | No contention observed (0% contention share) |

**HBW Priority Order** (highest → lowest):
1. `/hbw/store` (highest priority)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority)

Top overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences).

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0.0% | 50.5% |
| mm | 4.9 | 0.0% | 0.0% | 100% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| sm | 2.3 | 0.0% | 0.0% | 100% |
| pm | 1.9 | 0.0% | 0.0% | 100% |
| dm | 2.3 | 0.0% | 0.0% | 100% |
| wt | 4.7 | 0.0% | 0.0% | 100% |
| hw | 2.9 | 0.0% | 0.0% | 100% |

- **hbw** is the main bottleneck: mean wait 144.8s, with significant contention (27.5%) and prioritization (28.3%)
- **vgr** shows moderate contention (49.5%) but also 50.5% extraneous waiting (hand-off delays)
- All other resources show 100% extraneous waiting (delays are due to upstream hand-offs, not resource contention)

### 5.3 Release Control

- **Verdict**: Open (no control detected)
- No WIP cap or completion-triggered release pattern identified
- All 38 cases were already in progress or released within the window without discernible pattern

### 5.4 Intra-Case Concurrency

68.4% of cases exhibit at least one overlapping step pair. 5 material concurrent pairs identified:

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` | `/wt/pick_up_and_transport` | 3 | 21.7 |

These overlaps reflect the physical system requesting downstream resources before the current step completes (pipelined hand-offs).

## 6. Early Exits

All 38 cases terminate before reaching a confirmed terminal activity. Early exits occur at:

| Activity | Cases | Variants |
|---|---|---|
| `/hw/human_review` | 15 | WF_101, WF_102, WF_103, WF_104, WF_105, WF_108, WF_109, WF_1106 |
| `/hbw/store` | 8 | WF_101, WF_102, WF_104, WF_105, WF_108, WF_1106, WF_1107 |
| `/sm/sort` | 2 | WF_105 |
| `/dm/cylindrical_drill` | 1 | WF_1106 |
| `/ov/burn` | 1 | WF_104 |
| `/hbw/unload` (failure) | 2 | WF_102, WF_104 |
| `/vgr/pick_up_and_transport` (failure) | 1 | WF_102 |

Two interpretations are possible:
1. Cases genuinely stop mid-process (scrap, abandonment, or the process model has multiple valid terminal activities)
2. The observation window is too short to capture full process completion

Given the window duration (~99 min) and the long process chains (up to 19 steps), interpretation 2 is plausible. However, some cases end well inside the window, suggesting genuine early exits for some variants.

## 7. Confidence Notes

- **Routing confidence: LOW** — 0 complete cases; all sequences are longest observed partial paths
- **Variant mix confidence: MODERATE** — based on all 38 cases, not just complete ones
- **Queue discipline confidence: HIGH** — 87 decision points with clear FIFO rejection for hbw
- **Concurrency confidence: MODERATE** — 68.4% of cases show overlap, but small sample size
- **Release control confidence: LOW** — no clear pattern detected in small sample

## 8. Spec Sections Written

The following sections have been written to the simulation spec:
- `resources`: 15 concrete resources across 9 classes
- `variants`: 9 variants with routing, per-step resources, concurrency flags, and early exit probabilities
- `control_policies`: hbw priority queue, vgr FIFO, open release, 5 concurrent pairs
- `initial_state`: 4 left-censored cases as initial WIP
- `assumptions`: 8 modelling assumptions documented
