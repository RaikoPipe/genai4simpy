# Topology Report — Fischertechnik Manufacturing Simulation

## 1. Dataset Overview

| Attribute | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Activity instances | 379 |
| Unique cases | 37 |
| Unique activities | 21 |
| Unique resources | 15 |
| Observation window | 2021-07-01 18:48:23 → 20:19:25 (~5,462 s ≈ 91 min) |
| Complete cases (ending at `/hbw/store`) | 13 |
| Incomplete interior cases | 24 |
| Failure cases (lifecycle:state=failure) | 5 (1.3%) |

## 2. Censoring Analysis

**Terminal activity**: `/hbw/store` (packaging completion)  
**First activity**: `/hbw/unload` (release from bucket warehouse)

- **Right-censored**: 0 cases
- **Left-censored**: 0 cases (with `/hbw/unload` as first activity)
- **Initial WIP at window start**: 0 cases
- **Incomplete interior cases**: 24 cases end inside the window without reaching `/hbw/store`

**Decision**: Per user context, incomplete interior cases ending with `lifecycle:state=success` at non-terminal activities are treated as **truncated/missing data** (not real scrap). Only 5 cases end with `lifecycle:state=failure` — these represent real scrap. Routing estimation uses only the 13 complete cases.

### Failure Cases

| Case | Variant | Failure Activity | Resource |
|---|---|---|---|
| WF_101_26 | WF_101 | /hbw/unload | hbw_2 |
| WF_101_28 | WF_101 | /hbw/unload | hbw_2 |
| WF_103_27 | WF_103 | /vgr/pick_up_and_transport | vgr_1 |
| WF_104_17 | WF_104 | /vgr/pick_up_and_transport | vgr_1 |
| WF_1107_13 | WF_1107 | /vgr/pick_up_and_transport | vgr_1 |

## 3. Resources

### Resource Inventory

| Resource | Class | Capacity | Track | Activities |
|---|---|---|---|---|
| hbw_1 | hbw | 1 | Shared (shop-floor-1) | /hbw/get_empty_bucket, /hbw/store |
| hbw_2 | hbw | 1 | Shared (shop-floor-2) | /hbw/unload, /hbw/store_empty_bucket |
| vgr_1 | vgr | 1 | shop-floor-1 | /vgr/pick_up_and_transport |
| vgr_2 | vgr | 1 | shop-floor-2 | /vgr/pick_up_and_transport |
| ov_1 | ov | 1 | Track 1 | /ov/burn, /ov/temper |
| ov_2 | ov | 1 | Track 2 | /ov/burn |
| mm_1 | mm | 1 | Track 1 | /mm/mill, /mm/deburr, /mm/transport_from_to |
| mm_2 | mm | 1 | Track 2 | /mm/mill, /mm/drill, /mm/deburr, /mm/transport_from_to |
| wt_1 | wt | 1 | Track 1 | /wt/pick_up_and_transport |
| wt_2 | wt | 1 | Track 2 | /wt/pick_up_and_transport |
| sm_1 | sm | 1 | Track 1 | /sm/sort, /sm/transport |
| sm_2 | sm | 1 | Track 2 | /sm/sort, /sm/transport |
| hw_1 | hw | 1 | Shared (shop-floor-1) | /hw/human_review |
| pm_1 | pm | 1 | Shared (shop-floor-1) | /pm/punch_gill, /pm/punch_recesses, /pm/punch_ribbing |
| dm_2 | dm | 1 | Shared (shop-floor-2) | /dm/lower, /dm/drill, /dm/cylindrical_drill |

### Resource Architecture

Two parallel production tracks:
- **Track 1** (shop-floor-1): `ov_1 → mm_1 → wt_1 → sm_1`
- **Track 2** (shop-floor-2): `ov_2 → mm_2 → wt_2 → sm_2`

Shared resources:
- `hw_1` (human review) — shop-floor-1 only
- `pm_1` (punching machine) — shop-floor-1 only
- `dm_2` (drilling machine) — shop-floor-2 only
- `hbw_1` (packaging) — shop-floor-1 only
- `hbw_2` (release) — shop-floor-2 only
- `vgr_1` / `vgr_2` — transport robots per floor

## 4. Variant Routings

### Variant Mix (from complete cases)

| Variant | Probability | Complete Cases | Track | Key Activities |
|---|---|---|---|---|
| WF_101 | 0.108 | 2/4 | Track 1 | burn → temper → mill → deburr → sort → review → store |
| WF_102 | 0.135 | 2/5 | Track 2 | burn → drill → transport → lower → review → store |
| WF_103 | 0.135 | 2/5 | Track 1 | burn → temper → mill → deburr → transport → [punch_recesses] → review → store |
| WF_104 | 0.081 | 0/3 | Track 2→1→2 | sort → deburr → punch_gill → review → **rework loop** → mill → sort → store |
| WF_105 | 0.108 | 2/4 | Track 1 | burn → deburr → sort → review → store |
| WF_108 | 0.081 | 1/3 | Track 2 | burn → drill → deburr → sort → review → store |
| WF_109 | 0.081 | 2/3 | Track 1 | burn → temper → mill → deburr → transport → punch_ribbing → review → store |
| WF_1106 | 0.162 | 1/6 | Track 2 | burn → [mm variant] → transport → [dm variant] → review → store |
| WF_1107 | 0.108 | 1/4 | Track 1 | burn → transport_from_to → transport → punch_gill → review → store |

### Common Routing Pattern

All variants follow a common structure:

```
Release (hbw_2) → Transport (vgr_2) → Store Empty Bucket (hbw_2)
    → [Track 1 or 2 processing]
    → Transport to review (vgr_1) → Human Review (hw_1)
    → Packaging (hbw_1, vgr_1) → Store (hbw_1)
```

### WF_104 — Quality Rework Loop

WF_104 is the only variant with a rework loop. After the first pass through sort → deburr → punch_gill → human_review, the case returns to Track 2 for a second processing pass (burn → mill → sort) before final packaging. This models a quality rework scenario where the first human review triggers reprocessing.

### WF_1106 — Conditional Routing

WF_1106 has the highest variant probability (16.2%) and exhibits conditional routing:
- **mm step**: varies between `transport_from_to`, `drill`, `mill`, `deburr` depending on workpiece
- **dm step**: varies between `drill` and `cylindrical_drill`
- **wt step**: optional (present in 5/6 cases)

### WF_103 — Optional Punch Step

WF_103 has an optional `/pm/punch_recesses` step (present in 1/2 complete cases).

### WF_102 — Optional Transport Steps

WF_102 has optional `/vgr/pick_up_and_transport` after unload and optional `/wt/pick_up_and_transport` after burn (each present in 1/2 complete cases).

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Discipline | Evidence |
|---|---|---|
| **hbw** | **Priority** (store_empty_bucket > unload) | FIFO agreement: 50.8% over 65 decisions. Best rule: case_age (100%). 122 overtakes of store_empty_bucket ahead of unload. |
| **vgr** | FIFO | 100% FIFO agreement over 15 decisions. |
| All others | FIFO (default) | No contention observed (0% contention share). |

**Interpretation**: The hbw resource prioritizes `store_empty_bucket` (clearing buckets from completed cases) over `unload` (releasing new cases). This makes operational sense: clearing the bucket warehouse is urgent to free space for incoming workpieces.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0.0% | 47.1% |
| ov | 5.0 | 0.0% | 0.0% | 100.0% |
| wt | 6.5 | 0.0% | 0.0% | 100.0% |
| mm | 4.8 | 0.0% | 0.0% | 100.0% |
| sm | 2.5 | 0.0% | 0.0% | 100.0% |
| hw | 3.1 | 0.0% | 0.0% | 100.0% |
| dm | 3.0 | 0.0% | 0.0% | 100.0% |
| pm | 3.2 | 0.0% | 0.0% | 100.0% |

**Key findings**:
- **hbw**: 26% of waiting is due to prioritization (non-FIFO overtaking). 50% is extraneous (resource idle while case waits — hand-off/transport delay).
- **vgr**: 53% contention (actual queueing), 47% extraneous. This is the main bottleneck resource.
- **All other resources**: 100% extraneous waiting — delays are caused by upstream hand-off, not resource contention.

### 5.3 Release Control

**Verdict**: Open (bursty releases)

| Metric | Value |
|---|---|
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Mean WIP at release | 5.03 |
| Burst count | 12 |
| Mean burst size | 3.08 |
| Mean burst IAT | 1.97 s |
| Mean gap IAT | 418.8 s |
| Completion-triggered (within 5s) | 10.8% (lift: 3.3× over chance) |

**Interpretation**: Releases come in bursts (mean 3 cases per burst) separated by long gaps (mean 419 s). No WIP cap or completion-triggered release policy is strong enough to model as controlled. Model as open arrival with burst/gap structure.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| /hbw/store_empty_bucket → /ov/burn | 17 | 35.5 |
| /hbw/store_empty_bucket → /vgr/pick_up_and_transport | 13 | 28.8 |
| /vgr/pick_up_and_transport → /hbw/get_empty_bucket | 5 | 17.2 |
| /hbw/get_empty_bucket → /vgr/pick_up_and_transport | 4 | 22.3 |

**Statistics**: 81.1% of cases have at least one overlapping step pair. 1.46 overlapping steps per completed case.

**Interpretation**: The next step is requested before the previous one completes. This is physically plausible:
- `store_empty_bucket → burn`: After storing the empty bucket, the oven is preheated while the bucket is still being stored.
- `store_empty_bucket → vgr`: The transport robot is dispatched while the bucket is still being stored.
- `vgr → get_empty_bucket`: The packaging bucket is fetched while the workpiece is still being transported.

## 6. Simulation Spec Summary

### Spec Sections Written

| Section | Status |
|---|---|
| `window` | t0: 2021-07-01T18:48:23, horizon: 5461.5s, terminal: /hbw/store, first: /hbw/unload |
| `resources` | 15 resources across 9 classes (hbw, vgr, ov, mm, wt, sm, hw, pm, dm) |
| `variants` | 9 variants with conditional routing and concurrency flags |
| `control_policies` | hbw priority queue, vgr FIFO, open release, 4 concurrent pairs |
| `initial_state` | WIP=0, no excluded cases |
| `assumptions` | 14 modelling assumptions documented |

### Deviations from Evidence

The spec sets `early_exit_probability=0.0` for most variants, while `discover_variant_routings` reports high early exit rates (0.33–1.0). This is a **deliberate deviation**: the tool's "early exits" are truncated cases (ending with success at non-terminal activities), not real scrap. Per user context, these are missing data due to the observation window. Only WF_101 has a non-zero early exit probability (0.5) because 2 of 4 cases failed at `/hbw/unload` with `lifecycle:state=failure`.

## 7. Key Modelling Decisions

1. **Two-track architecture**: Track 1 (ov_1/mm_1/wt_1/sm_1) and Track 2 (ov_2/mm_2/wt_2/sm_2) are separate capacity pools. Variants are assigned to tracks based on observed resource usage.

2. **WF_104 rework loop**: Modelled as a single variant with 26 steps including the rework loop (steps 15-26). The rework returns to Track 2 for burn → mill → sort before final packaging.

3. **WF_1106 conditional routing**: Modelled as a single variant with probability-weighted mm and dm steps to capture workpiece-dependent variability.

4. **hbw priority queue**: Implemented as `simpy.PriorityResource` with `/hbw/store_empty_bucket` (priority 0) ahead of `/hbw/unload` (priority 1).

5. **Intra-case concurrency**: 4 concurrent pairs modelled using `concurrent_with_previous=true` flags in the variant steps.

6. **Open bursty release**: No WIP cap or completion-triggered policy. Model as open arrivals with burst/gap structure (mean burst size 3.1, mean gap 419 s).
