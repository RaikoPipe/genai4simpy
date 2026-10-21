# Topology Report — Fischertechnik Lab C

## 1. System Overview

| Property | Value |
|---|---|
| Observation window | 2021-07-01 18:48:23 → 20:39:24 UTC (~91 min, 5462 s) |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Success rate | 374 / 379 (98.7 %) |
| Complete cases | 13 / 37 (35.1 %) |
| Early-exit cases | 24 / 37 (64.9 %) |

The system is a two-line manufacturing lab with workpiece exchange. Raw material is unloaded by `hbw_2`, processed through one of two parallel production lines, and stored by `hbw_1`. A shared human workstation (`hw_1`) performs quality review before final storage.

---

## 2. Resources

### 2.1 Resource Inventory

| Resource | Class | Capacity | Line | Role |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | Line 1 (final) | Get empty bucket, store finished workpiece |
| `hbw_2` | hbw | 1 | Line 2 (initial) | Unload raw material, store empty bucket |
| `vgr_1` | vgr | 1 | Line 1 | Pick up and transport (Line 1 side) |
| `vgr_2` | vgr | 1 | Line 2 | Pick up and transport (Line 2 side) |
| `ov_1` | ov | 1 | Line 1 | Burn, temper |
| `ov_2` | ov | 1 | Line 2 | Burn |
| `mm_1` | mm | 1 | Line 1 | Mill, deburr, transport_from_to |
| `mm_2` | mm | 1 | Line 2 | Drill, deburr, transport_from_to |
| `wt_1` | wt | 1 | Line 1 | Pick up and transport |
| `wt_2` | wt | 1 | Line 2 | Pick up and transport |
| `sm_1` | sm | 1 | Line 1 | Sort, transport |
| `sm_2` | sm | 1 | Line 2 | Sort, transport |
| `pm_1` | pm | 1 | Line 1 only | Punch (gill, recesses, ribbing) |
| `dm_2` | dm | 1 | Line 2 only | Drill (lower, cylindrical) |
| `hw_1` | hw | 1 | Shared | Human review (quality check) |

### 2.2 Line Architecture

- **Line 1** (shop-floor 1): `ov_1`, `mm_1`, `wt_1`, `sm_1`, `pm_1`
- **Line 2** (shop-floor 2): `ov_2`, `mm_2`, `wt_2`, `sm_2`, `dm_2`
- **Shared resources**: `hbw_1`/`hbw_2` (two instances, different roles), `vgr_1`/`vgr_2` (two instances, different sides), `hw_1` (single shared human workstation)
- **Single-instance exceptions**: `pm_1` (Line 1 only), `dm_2` (Line 2 only), `hw_1` (shared)

---

## 3. Variant Routings

### 3.1 Variant Mix (All Released Cases)

| Variant | Cases | Probability | Completed | Early Exit Rate |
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

### 3.2 Routing Sequences (Complete Cases)

#### WF_101 (16 steps, Line 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/sort → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- **Early exit**: 50% fail at `/hbw/unload` (failure state)
- **Resources**: Line 1 processing, hbw_2 for initial, hbw_1 for final

#### WF_102 (14 steps, Line 2)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport
→ mm/drill → sm/transport → dm/lower → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- **Early exit**: 60% (at vgr/transport step 6, mm/drill step 8, or vgr/transport step 12)
- **Resources**: Line 2 processing (ov_2, mm_2, dm_2)

#### WF_103 (17 steps, Line 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/transport → pm/punch_recesses
→ vgr/transport → hw/human_review → hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- **Early exit**: 60% (at vgr/transport step 3-4, or hw/human_review step 12)
- **Conditional**: `/pm/punch_recesses` present in 50% of complete cases
- **Resources**: Line 1 + pm_1

#### WF_104 (23 steps, Rework Loop — No Complete Cases)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport → sm/sort
→ vgr/transport → vgr/transport → wt/transport → mm/deburr → sm/transport → pm/punch_gill
→ vgr/transport → hw/human_review → vgr/transport → hbw/store_empty_bucket → ov/burn
→ wt/transport → mm/mill → sm/sort → vgr/transport → vgr/transport → vgr/transport
```
- **Early exit**: 100% (all cases incomplete; longest partial sequence shown)
- **Rework loop**: After hw/human_review failure, workpiece loops back through hbw/store_empty_bucket → ov/burn → wt/transport → mm/mill → sm/sort
- **Resources**: Crosses both lines (Line 2 initial, Line 1 rework)

#### WF_105 (14 steps, Line 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn
→ wt/transport → mm/deburr → sm/sort → vgr/transport → hw/human_review
→ vgr/transport → hbw/get_empty_bucket → vgr/transport → hbw/store
```
- **Early exit**: 50% (at sm/sort, step 8)
- **Conditional**: `/hbw/get_empty_bucket` present in 50% of complete cases

#### WF_108 (15 steps, Line 2)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport
→ mm/drill → mm/deburr → sm/sort → vgr/transport → vgr/transport → hw/human_review
→ vgr/transport → hbw/get_empty_bucket → vgr/transport → hbw/store
```
- **Early exit**: 66.7% (at vgr/transport step 7 or sm/sort step 9)
- **Resources**: Line 2 processing

#### WF_109 (17 steps, Line 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing
→ vgr/transport → hw/human_review → hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- **Early exit**: 33.3% (at mm/deburr, step 8)
- **Resources**: Line 1 + pm_1

#### WF_1106 (14 steps, Line 2)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport
→ mm/transport_from_to → sm/transport → dm/drill → vgr/transport → hw/human_review
→ vgr/transport → hbw/get_empty_bucket → vgr/transport → hbw/store
```
- **Early exit**: 83.3% (at dm/drill step 7 or dm/cylindrical_drill step 8)
- **Resources**: Line 2 + dm_2

#### WF_1107 (14 steps, Line 1)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn
→ mm/transport_from_to → sm/transport → pm/punch_gill → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
- **Early exit**: 75% (at hbw/unload step 1, vgr/transport step 3, or pm/punch_gill step 8)
- **Resources**: Line 1 + pm_1

### 3.3 Common Pattern

All variants follow a common structure:
1. **Initial phase** (Line 2): `hbw/unload` → `vgr/transport` → `hbw/store_empty_bucket`
2. **Processing phase** (Line 1 or 2): variant-specific machining sequence
3. **Review phase** (shared): `hw/human_review`
4. **Final phase** (Line 1): `hbw/get_empty_bucket` → `vgr/transport` → `hbw/store`

WF_104 is the exception: it includes a rework loop after failed human review.

---

## 4. Censoring Analysis

| Metric | Value |
|---|---|
| Right-censored cases | 0 |
| Left-censored cases | 0 |
| Incomplete interior cases | 24 |
| Complete cases | 13 |
| Initial WIP at window start | 0 |

**Interpretation**: No cases are truncated by the observation window edges. All 24 incomplete cases end inside the window at non-terminal activities — these are real early exits (scrap, abandonment, or process failures), not data truncation. Routing and variant-mix estimates must use complete cases only.

---

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | FIFO Agreement | Best Rule | Decision |
|---|---|---|---|
| `hbw` | 50.8% | case_age (100%) | **Priority queue**: `/hbw/store_empty_bucket` > `/hbw/unload` |
| `vgr` | 100% | FIFO | **FIFO** |
| All others | N/A (< 2 decision points) | — | **FIFO** (default) |

**hbw priority detail**: 65 decision points. `/hbw/store_empty_bucket` overtakes `/hbw/unload` in 122 instances. The system prioritizes storing empty buckets over unloading new workpieces. This is modeled as a `simpy.PriorityResource` with activity priority order `['/hbw/store_empty_bucket', '/hbw/unload']`.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| `hbw` | 177.9 | 23.5% | 26.1% | 50.5% |
| `vgr` | 19.4 | 52.9% | 0.0% | 47.1% |
| `ov` | 5.0 | 0.0% | 0.0% | 100% |
| `mm` | 4.8 | 0.0% | 0.0% | 100% |
| `wt` | 6.5 | 0.0% | 0.0% | 100% |
| `sm` | 2.5 | 0.0% | 0.0% | 100% |
| `pm` | 3.2 | 0.0% | 0.0% | 100% |
| `dm` | 3.0 | 0.0% | 0.0% | 100% |
| `hw` | 3.1 | 0.0% | 0.0% | 100% |

**Key findings**:
- `hbw` is the main bottleneck: mean wait 178s, with 26% caused by prioritization (non-FIFO overtaking) and 50% extraneous (resource idle while case waits — hand-off/transport delays).
- `vgr` has moderate contention (53%) but no prioritization — pure FIFO queueing.
- All other resources show 100% extraneous waiting: delays are caused by upstream hand-off timing, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Number of bursts | 12 |
| Mean burst size | 3.1 |
| Burst IAT (within burst) | 2.0 s (median 1.1 s) |
| Gap IAT (between bursts) | 418.8 s (median 416.8 s) |
| Completion-triggered (within 5s) | 10.8% (lift 3.3× over chance) |

**Interpretation**: Releases come in bursts of ~3 cases spaced ~2s apart, with long gaps (~419s) between bursts. While 10.8% of releases occur within 5s of a completion (3.3× over chance), the overall pattern is bursty open release, not completion-triggered. Model as a two-regime arrival process: gap process between bursts, then burst_size arrivals per burst.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Overlapping steps per case | 1.05 (all), 1.46 (completed) |
| Share of steps overlapping | 10.3% |

**Top overlapping pairs**:

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

**Interpretation**: The next step is often requested before the previous one completes. The dominant pattern is `/hbw/store_empty_bucket` overlapping with downstream activities — the system initiates the next machining step while the bucket is still being stored. This is modeled as intra-case concurrency for the pairs `(store_empty_bucket, burn)` and `(store_empty_bucket, vgr/transport)`.

---

## 6. Early Exit Summary

| Variant | Early Exit Prob. | Exit Points |
|---|---|---|
| WF_104 | 100% | vgr/transport (failure), vgr/transport (success), sm/sort (success) |
| WF_1106 | 83.3% | dm/drill (success), dm/cylindrical_drill (success) |
| WF_1107 | 75.0% | hbw/unload (success), vgr/transport (failure), pm/punch_gill (success) |
| WF_108 | 66.7% | vgr/transport (success), sm/sort (success) |
| WF_102 | 60.0% | vgr/transport (success), mm/drill (success) |
| WF_103 | 60.0% | hw/human_review (success), vgr/transport (failure), vgr/transport (success) |
| WF_101 | 50.0% | hbw/unload (failure) |
| WF_105 | 50.0% | sm/sort (success) |
| WF_109 | 33.3% | mm/deburr (success) |

Early exits are real process terminations (scrap, quality rejection, or abandonment), not window truncation. They must be modeled as probabilistic exits at the specified step positions.

---

## 7. Spec Sections Written

The following sections have been written to the simulation spec:

- **`window`**: t0 = 2021-07-01T18:48:23.227456+00:00, horizon = 5461.5s, terminal = `/hbw/store`, first = `/hbw/unload`
- **`resources`**: 15 concrete resources across 9 classes (dm, hbw, hw, mm, ov, pm, sm, vgr, wt)
- **`variants`**: 9 variants with full routing sequences, per-step resource assignments, early exit probabilities, and concurrency flags
- **`control_policies`**: hbw priority queue, vgr FIFO, open bursty release, intra-case concurrency for 2 pairs
- **`initial_state`**: WIP = 0, no cases in progress
- **`assumptions`**: 11 modeling assumptions documented

---

## 8. Open Questions / Notes

1. **WF_104 routing**: No complete cases exist. The 23-step sequence is the longest partial observation and includes a rework loop. The routing may be incomplete or contain artifacts from the partial observation.
2. **WF_1106 early exits**: 83.3% exit at dm/drill or dm/cylindrical_drill. This may indicate a capacity or quality issue at the drilling station, or these may be intentional short variants.
3. **hbw extraneous waiting**: 50% of hbw waiting time occurs while the resource is idle. This suggests the delay is caused by upstream hand-off timing or release control, not hbw capacity.
4. **Conditional steps**: WF_103 (`/pm/punch_recesses`) and WF_105 (`/hbw/get_empty_bucket`) have steps present in only 50% of complete cases. These are modeled as always-present in the main sequence; the simulation may need conditional branching logic.
5. **Burst release pattern**: The 12-burst structure with mean size 3.1 and gap IAT ~419s should be modeled explicitly rather than as a Poisson process.
