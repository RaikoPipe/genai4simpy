# Topology Report — Fischertechnik Lab

## 1. System Overview

| Property | Value |
|---|---|
| Observation window | 2021-06-30 15:24:34 → 17:03:18 (~99 min, 5943.7 s) |
| Total cases (workpieces) | 38 |
| Complete cases | 14 (36.8%) |
| Incomplete interior cases | 24 (63.2%) |
| Activity instances | 461 |
| Unique activities | 20 |
| Unique resources | 15 |
| Product variants | 9 |
| Success outcomes | 452 (98.0%) |
| Failure outcomes | 9 (2.0%) |

## 2. Resources

15 concrete resources across 9 resource classes. All have capacity 1.

| Resource | Class | Description | Capacity |
|---|---|---|---|
| hbw_1 | hbw | High Bay Warehouse (storage) | 1 |
| hbw_2 | hbw | High Bay Warehouse (loading) | 1 |
| vgr_1 | vgr | Vertical Gripper Robot (transport) | 1 |
| vgr_2 | vgr | Vertical Gripper Robot (transport) | 1 |
| mm_1 | mm | Milling Machine | 1 |
| mm_2 | mm | Milling Machine | 1 |
| ov_1 | ov | Oven | 1 |
| ov_2 | ov | Oven | 1 |
| wt_1 | wt | Wheel Transporter | 1 |
| wt_2 | wt | Wheel Transporter | 1 |
| sm_1 | sm | Sorting Machine | 1 |
| sm_2 | sm | Sorting Machine | 1 |
| pm_1 | pm | Punching Machine | 1 |
| dm_2 | dm | Deposition Machine | 1 |
| hw_1 | hw | Human Workstation | 1 |

### Resource Line Structure
- **Line 1 (mm_1, ov_1, wt_1, sm_1, pm_1, hbw_1)**: Processes variants WF_101, WF_103, WF_105, WF_109, WF_1107
- **Line 2 (mm_2, ov_2, wt_2, sm_2, dm_2, hbw_2)**: Processes variants WF_102, WF_104, WF_108, WF_1106
- **Shared**: vgr_1/vgr_2 (transport), hw_1 (human review)

## 3. Variant Routing

### 3.1 Variant Mix (all cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100.0% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100.0% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0.0% |

### 3.2 Routing Sequences (Main Sequences from Complete Cases)

**WF_101** (16 steps, 100% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
Early exits: after /hw/human_review (75%), after /vgr/pick_up_and_transport (25%)

**WF_102** (13 steps, 50% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/drill
→ /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Alternative (1 case): includes /hbw/store_empty_bucket after first /vgr/pick_up_and_transport
Early exits: after /hbw/unload failure (33%), after /hw/human_review (33%), after /vgr failure (33%)

**WF_103** (13 steps, no complete cases — longest partial sequence)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review
```
Early exits: after /ov/burn (20%), after /hw/human_review (80%)

**WF_104** (19 steps, 50% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /wt/pick_up_and_transport
→ /mm/deburr → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Alternative (1 case): omits /hbw/store_empty_bucket after first /vgr/pick_up_and_transport
Early exits: after /hbw/unload failure (33%), after /ov/burn (33%), after /hw/human_review (33%)

**WF_105** (14 steps, 50% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store
```
Alternative (1 case): different vgr transport sequence before /hbw/get_empty_bucket
Early exits: after /sm/sort (100%)

**WF_108** (15 steps, 100% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
Early exits: after /hw/human_review (100%)

**WF_109** (13 steps, no complete cases — longest partial sequence)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport
→ /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review
```
Early exits: after /hw/human_review (100%)

**WF_1106** (14 steps, 50% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport
→ /mm/mill → /sm/transport → /dm/cylindrical_drill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```
Alternative (1 case): /mm/transport_from_to instead of /mm/mill
Early exits: after /dm/cylindrical_drill (50%), after /hw/human_review (50%)

**WF_1107** (15 steps, 50% main sequence share)
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```
Alternative (1 case): /mm/mill + /pm/punch_recesses instead of /mm/transport_from_to + /pm/punch_ribbing
Early exits: none (0%)

### 3.3 Common Routing Pattern

All variants share a common backbone:
1. **Start**: /hbw/unload (hbw_2) → /vgr/pick_up_and_transport (vgr_2)
2. **Optional**: /hbw/store_empty_bucket (hbw_2) — conditional storage step
3. **Processing**: variant-specific sequence through ov, wt, mm, sm, pm, dm
4. **Review**: /hw/human_review (hw_1)
5. **End**: /hbw/get_empty_bucket (hbw_1) → /vgr/pick_up_and_transport → /hbw/store (hbw_1)

### 3.4 Optional/Conditional Steps

- `/hbw/store_empty_bucket`: Present in 50% of WF_102 complete cases; always present in other variants
- `/mm/mill` vs `/mm/transport_from_to`: Variant-specific alternative in WF_1106, WF_1107
- `/pm/punch_recesses` vs `/pm/punch_ribbing` vs `/pm/punch_gill`: Variant-specific punching operations

## 4. Censoring Analysis

| Metric | Value |
|---|---|
| Window start (t0) | 2021-06-30T15:24:34.013477+00:00 |
| Window horizon | 5943.7 s (~99 min) |
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Incomplete interior cases | 24 |
| Initial WIP at window start | 0 |

**Key finding**: No cases are truncated by window edges. All 24 incomplete cases are genuine early exits (scrap, abandonment, or failure) that terminate mid-process well inside the observation window. Routing estimation uses only the 14 complete cases.

**Inferred activities**:
- First activity (case start): `/hbw/unload`
- Terminal activity (case completion): `/hbw/store`

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | Agreement | FIFO Rejected? |
|---|---|---|---|---|
| hbw | 66 | case_age / activity_priority | 98.5% / 97.0% | **Yes** (FIFO: 50%) |
| vgr | 21 | FIFO | 100.0% | No |

**hbw priority order** (learned from overtaking patterns):
1. `/hbw/store` (highest priority)
2. `/hbw/get_empty_bucket`
3. `/hbw/store_empty_bucket`
4. `/hbw/unload` (lowest priority)

Top overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (110 occurrences).

**Implementation**: Use `simpy.PriorityResource` for hbw resources with the learned activity priority order. Use standard FIFO for vgr and all other resources.

### 5.2 Waiting Time Decomposition

| Resource Class | Steps | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|
| hbw | 104 | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 127 | 23.0 | 49.5% | 0.0% | 50.5% |
| mm | 54 | 4.9 | 0.0% | 0.0% | 100.0% |
| ov | 47 | 5.0 | 0.0% | 0.0% | 100.0% |
| wt | 41 | 4.7 | 0.0% | 0.0% | 100.0% |
| sm | 37 | 2.3 | 0.0% | 0.0% | 100.0% |
| hw | 30 | 2.9 | 0.0% | 0.0% | 100.0% |
| dm | 8 | 2.3 | 0.0% | 0.0% | 100.0% |
| pm | 13 | 1.9 | 0.0% | 0.0% | 100.0% |

**Key findings**:
- **hbw**: 28% of waiting is due to prioritization (later-enabled steps overtaking). This confirms the non-FIFO queue discipline.
- **vgr**: 50% extraneous waiting (resource idle while case waits) — likely hand-off/transport delays between resources.
- **All other resources**: 100% extraneous waiting — delays are not caused by resource contention but by hand-off/transport between stations.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Release rule | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| Mean WIP at release | 5.0 (std: 2.3) |
| Burst size (mean) | 2.7 |
| Burst IAT (mean) | 2.4 s |
| Gap IAT (mean) | 394.7 s |
| Completion-triggered (within 30s) | 23.7% (lift: 1.39 over chance) |

**Interpretation**: Arrivals come in bursts (mean 2.7 cases per burst, spaced ~2.4 s apart), separated by long gaps (mean ~395 s). This is NOT a completion-triggered release (only 2.6% within 5s of completion, below chance level). Model as an open arrival stream with burst/gap structure.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 68.4% |
| Steps with overlap | 8.0% |
| Overlapping steps per completed case | 1.57 |

**Top overlapping pairs**:

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| /hbw/store_empty_bucket | /ov/burn | 12 | 34.5 |
| /hbw/store_empty_bucket | /vgr/pick_up_and_transport | 11 | 25.3 |
| /hbw/get_empty_bucket | /vgr/pick_up_and_transport | 6 | 31.4 |
| /vgr/pick_up_and_transport | /hbw/get_empty_bucket | 5 | 20.7 |
| /hbw/store_empty_bucket | /wt/pick_up_and_transport | 3 | 21.7 |

**Interpretation**: The next step of a case is often requested before the previous one completes. This is physically plausible — e.g., while the oven is burning, the next transport is already scheduled. Model these as concurrent steps (not strictly sequential).

**Concurrent pairs in spec**:
1. `/hbw/store_empty_bucket` || `/ov/burn`
2. `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
3. `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`

## 6. Failure and Rework

- 9 failure outcomes out of 461 activity instances (2.0%)
- Failures observed in WF_102 (3 failures), WF_104 (4 failures), WF_109 (1 failure), WF_1107 (1 failure)
- Failed cases typically terminate without retry (early exit)
- Modelled as early exits rather than retry-on-same-resource due to low failure rate and lack of observed retry patterns

## 7. Modelling Assumptions

1. WF_103 and WF_109 have no complete cases; routing is based on longest observed partial sequence.
2. Early exits at step 0 (WF_102, WF_104) represent failures at /hbw/unload with no recovery.
3. Alternative sequences within variants are minor (1 case each); main sequence used in spec.
4. hbw uses priority queue with order: /hbw/store > /hbw/get_empty_bucket > /hbw/store_empty_bucket > /hbw/unload.
5. vgr and all other resources use FIFO queue discipline.
6. Release is open (bursty): arrivals come in bursts of mean size 2.7.
7. Failure/rework modelled as early exit (case termination) rather than retry.
8. WF_102_16 is a single-event truncation artifact; excluded from routing estimation.
9. Storage steps (get_empty_bucket → store) are conditional but captured in all complete-case routings.

## 8. Spec Sections Written

- **window**: t0, horizon_s, terminal_activity (/hbw/store), first_activity (/hbw/unload)
- **resources**: 15 concrete resources across 9 classes, all capacity 1
- **variants**: 9 variants with routing sequences, probabilities, early exits, and concurrent steps
- **control_policies**: hbw priority queue, vgr FIFO, open bursty release, 3 concurrent pairs
- **initial_state**: WIP=0, no cases in progress, no excluded cases
- **assumptions**: 10 modelling assumptions recorded
