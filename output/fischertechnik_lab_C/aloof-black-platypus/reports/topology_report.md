# Topology Report — Fischertechnik Lab C

## 1. Observation Window

| Parameter | Value |
|---|---|
| Start (t₀) | 2021-07-01T18:48:23.227456+00:00 |
| Horizon | 5,461.5 s (~91 min) |
| Cases observed | 37 |
| Activity instances | 379 |
| Successful completions | 374 |
| Failed completions | 5 (1.3%) |

## 2. Censoring Analysis

| Metric | Value |
|---|---|
| Complete cases | 13 / 37 (35.1%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete-interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Inferred lifecycle:** First activity = `/hbw/unload`, Terminal activity = `/hbw/store`.

No cases overlap the window edges. All 24 incomplete-interior cases end well inside the observation window and are classified as genuine early exits (scrap/abandonment), not truncation artifacts.

## 3. Resources

15 concrete resources across 9 resource classes, each with capacity 1:

| Resource | Class | Shop Floor | Activity Count |
|---|---|---|---|
| `hbw_1` | hbw | 1 | 81 |
| `hbw_2` | hbw | 2 | 213 |
| `vgr_1` | vgr | 1 | 204 |
| `vgr_2` | vgr | 2 | 108 |
| `ov_1` | ov | 1 | 66 |
| `ov_2` | ov | 2 | 54 |
| `mm_1` | mm | 1 | 66 |
| `mm_2` | mm | 2 | 57 |
| `sm_1` | sm | 1 | 45 |
| `sm_2` | sm | 2 | 51 |
| `dm_1` | dm | 1 | 33 |
| `dm_2` | dm | 2 | 33 |
| `wt_1` | wt | 1 | 42 |
| `wt_2` | wt | 2 | 45 |
| `hw_1` | hw | 1 | 51 |
| `pm_1` | pm | 1 | — |

**Key structural pattern:** Resources are partitioned by shop floor (`_1` / `_2`). Variants tend to route through one floor for processing and then cross to the other for final steps. Only `hw_1` and `pm_1` exist on floor 1 (no floor-2 counterparts observed).

## 4. Product Variants & Routing

9 variants identified. Variant mix from all 37 cases:

| Variant | Share | Cases | Completed | Early Exit Prob. | Main Sequence Length |
|---|---|---|---|---|---|
| WF_1106 | 16.2% | 6 | 1 | 83.3% | 14 steps |
| WF_102 | 13.5% | 5 | 2 | 60.0% | 14 steps |
| WF_103 | 13.5% | 5 | 2 | 60.0% | 17 steps |
| WF_101 | 10.8% | 4 | 2 | 50.0% | 16 steps |
| WF_105 | 10.8% | 4 | 2 | 50.0% | 14 steps |
| WF_1107 | 10.8% | 4 | 1 | 75.0% | 14 steps |
| WF_104 | 8.1% | 3 | 0 | 100% | 23 steps (partial) |
| WF_108 | 8.1% | 3 | 1 | 66.7% | 15 steps |
| WF_109 | 8.1% | 3 | 2 | 33.3% | 17 steps |

### Common Routing Pattern

All variants share a common backbone:
1. **Entry:** `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` (hbw_2)
2. **Processing:** Variant-specific machining/thermal steps on floor 1 or 2
3. **Exit:** `/hw/human_review` (hw_1) → `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)

### Variant-Specific Routing Details

**WF_101** (floor 1 processing): burn → temper → mill → deburr → sort → review → store
**WF_102** (floor 2 processing): burn → drill → transport → lower → review → store
**WF_103** (floor 1 processing): burn → temper → mill → deburr → transport → [punch_recesses] → review → store
**WF_104** (floor 2, no complete cases): sort → deburr → punch_gill → burn → mill → sort (longest partial)
**WF_105** (floor 1 processing): burn → deburr → sort → review → store
**WF_108** (floor 2 processing): burn → drill → deburr → sort → review → store
**WF_109** (floor 1 processing): burn → temper → mill → deburr → transport → punch_ribbing → review → store
**WF_1106** (floor 2 processing): burn → transport → transport → drill → review → store
**WF_1107** (floor 1 processing): burn → transport → transport → punch_gill → review → store

### Early Exit Points

| Variant | Exit Probability | Exit After (activity) |
|---|---|---|
| WF_101 | 50% | `/hbw/unload` (failure) |
| WF_102 | 60% | `/vgr/pick_up_and_transport` (67%), `/mm/drill` (33%) |
| WF_103 | 60% | `/hw/human_review` (33%), `/vgr/pick_up_and_transport` (67%) |
| WF_104 | 100% | `/vgr/pick_up_and_transport` (33%), `/sm/sort` (33%), `/vgr/pick_up_and_transport` failure (33%) |
| WF_105 | 50% | `/sm/sort` (100%) |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport` (50%), `/sm/sort` (50%) |
| WF_109 | 33.3% | `/mm/deburr` (100%) |
| WF_1106 | 83.3% | `/dm/drill` (60%), `/dm/cylindrical_drill` (40%) |
| WF_1107 | 75% | `/pm/punch_gill` (33%), `/vgr/pick_up_and_transport` failure (33%), `/hbw/unload` (33%) |

## 5. Queue Disciplines

### hbw (High-Bay Warehouse) — **PRIORITY**

| Rule | Agreement |
|---|---|
| case_age | 100% |
| activity_priority | 100% |
| most_progressed | 64.4% |
| FIFO | 50.8% |
| LIFO | 49.2% |

FIFO is **rejected** (50.8% vs case_age 100%). The learned priority order is:
1. `/hbw/store_empty_bucket` (priority 1 — highest)
2. `/hbw/unload` (priority 2)

This means empty bucket storage is always served before new unload requests. The top overtaking pattern: `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload` (122 occurrences).

**Waiting decomposition at hbw:** 23.5% contention, 26.1% prioritization (overtaking), 50.5% extraneous (resource idle while case waited).

### vgr (Vertical Gripper) — **FIFO**

FIFO agreement: 100% over 15 decision points. No overtaking detected.

**Waiting decomposition at vgr:** 52.9% contention, 0% prioritization, 47.1% extraneous.

### Other Resource Classes

All other resource classes (dm, hw, mm, ov, pm, sm, wt) show 100% extraneous waiting — the resource is idle while the case waits, indicating hand-off/transport delays rather than queueing.

## 6. Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| WIP at release (mean ± std) | 5.0 ± 1.9 |
| Number of bursts | 12 |
| Mean burst size | 3.1 |
| Mean gap IAT | 418.8 s |
| Mean burst IAT | 2.0 s |

Releases arrive in bursts of ~3 cases spaced ~2 s apart, with gaps of ~419 s between bursts. No WIP cap or completion-triggered release mechanism was detected. Only 10.8% of releases occur within 5 s of a completion (vs 3.2% chance, lift 3.3×), insufficient to conclude completion-triggered release.

## 7. Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Steps with overlap | 10.3% |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

### Top Overlapping Pairs

| Previous Activity | Next Activity | Count | Mean Overlap |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 s |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 s |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 s |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 s |

These overlaps are physically plausible: the next resource is requested/pipelined while the previous activity is still running. The simulation must model these as concurrent steps (not strictly sequential).

## 8. Failure & Retry Behavior

5 out of 379 activity instances (1.3%) failed:
- 3 failures with status 418 (precondition not met)
- 2 failures with status 401 (not authorised)

Failed operations are automatically retried as new activity instances of the same case. The spec models only the successful routing path; retries are absorbed into the observed service times.

## 9. Spec Sections Written

The following spec sections have been written to `simulation_spec.json`:

- **window**: t₀, horizon, terminal/first activities
- **resources**: 15 concrete resources, 9 classes, capacity 1 each
- **variants**: 9 variants with routing, resource assignments, concurrency flags, early exits
- **control_policies**: hbw priority queue, vgr FIFO, bursty open release, 4 concurrent pairs
- **initial_state**: WIP = 0, no excluded cases
- **assumptions**: 10 modelling assumptions documented

## 10. Deviations from Evidence

No deviations detected. The spec is fully consistent with the discovery evidence (`check_spec_against_evidence` returned zero deviations).
