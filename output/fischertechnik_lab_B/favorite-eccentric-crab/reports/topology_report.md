# Topology Report — Fischertechnik Lab B

**Generated from:** Phase 2 — Topology & Control-Logic Discovery  
**Dataset:** 1,383 rows, 461 activity instances, 38 workpiece cases, 9 product variants  
**Observation window:** 2021-06-30T15:24:34Z → ~5,944 s (~99 min)

---

## 1. System Overview

The lab is a flexible manufacturing cell with 15 resources across 9 functional classes. Workpieces arrive in bursts, undergo variant-specific machining sequences, and either complete at `/hbw/store` or exit early (scrap/abandonment after human review or mid-process).

| Metric | Value |
|---|---|
| Resources | 15 (9 classes) |
| Activities | 20 distinct |
| Product variants | 9 |
| Complete cases | 14 / 38 (36.8%) |
| Early-exit cases | 24 / 38 (63.2%) |
| Failure events | 9 (cause immediate case termination) |
| Initial WIP | 0 |

---

## 2. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | Hub (store, get_empty_bucket) |
| `hbw_2` | hbw | 1 | Hub (unload, store_empty_bucket) |
| `vgr_1` | vgr | 1 | AGV (transport, post-processing) |
| `vgr_2` | vgr | 1 | AGV (initial transport) |
| `mm_1` | mm | 1 | Milling machine (mill, deburr, transport) |
| `mm_2` | mm | 1 | Milling machine (mill, drill, deburr, sort) |
| `ov_1` | ov | 1 | Laser (burn, temper) |
| `ov_2` | ov | 1 | Laser (burn) |
| `pm_1` | pm | 1 | Punch machine (punch_gill, punch_recesses, punch_ribbing) |
| `sm_1` | sm | 1 | Sorting/transport (sort, transport) |
| `sm_2` | sm | 1 | Sorting/transport (sort, transport) |
| `wt_1` | wt | 1 | Workpiece transport (post-ov) |
| `wt_2` | wt | 1 | Workpiece transport (post-ov) |
| `dm_1` | dm | 1 | Drilling machine (cylindrical_drill) |
| `dm_2` | dm | 1 | Drilling machine (lower, cylindrical_drill) |
| `hw_1` | hw | 1 | Human workstation (human_review) |

**Key structural pattern:** Resources come in pairs (`_1` and `_2`). The `_2` resources handle the first half of processing (unload → burn → primary machining), while `_1` resources handle the second half (post-processing → review → store).

---

## 3. Variant Routing

### 3.1 Variant Mix

| Variant | Cases | Share | Completed | Early-exit prob. |
|---|---|---|---|---|
| WF_101 | 6 | 15.8% | 2 | 66.7% |
| WF_102 | 5 | 13.2% | 2 | 60.0% |
| WF_103 | 5 | 13.2% | 0 | 100% |
| WF_104 | 5 | 13.2% | 2 | 60.0% |
| WF_105 | 4 | 10.5% | 2 | 50.0% |
| WF_108 | 3 | 7.9% | 2 | 33.3% |
| WF_109 | 4 | 10.5% | 0 | 100% |
| WF_1106 | 4 | 10.5% | 2 | 50.0% |
| WF_1107 | 2 | 5.3% | 2 | 0.0% |

### 3.2 Routing Sequences (Main Paths from Complete Cases)

**WF_101** (16 steps, 100% main sequence)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/sort → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
Early exits: after `/hw/human_review` (75%), after `/vgr/pick_up_and_transport` (25%)

**WF_102** (13 steps, 50% main, 50% alternate with store_empty_bucket)
```
hbw/unload → vgr/transport → ov/burn → wt/transport → mm/drill → sm/transport
→ dm/lower → vgr/transport → hw/human_review → vgr/transport
→ hbw/get_empty_bucket → vgr/transport → hbw/store
```
Early exits: at `/hbw/unload` failure (33%), after `/hw/human_review` (33%), after `/vgr` failure (33%)

**WF_103** (13 steps, no complete cases — longest partial)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/transport → pm/punch_recesses
→ vgr/transport → hw/human_review
```
Early exits: after `/ov/burn` (20%), after `/hw/human_review` (80%)

**WF_104** (19 steps, longest variant, 50% main)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport → mm/mill
→ sm/sort → vgr/transport → vgr/transport → wt/transport → mm/deburr → sm/transport
→ pm/punch_gill → vgr/transport → hw/human_review → vgr/transport
→ hbw/get_empty_bucket → vgr/transport → hbw/store
```
Early exits: at `/hbw/unload` failure (33%), after `/ov/burn` (33%), after `/hw/human_review` (33%)

**WF_105** (14 steps, 50% main)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn
→ wt/transport → mm/deburr → sm/sort → vgr/transport → hw/human_review
→ vgr/transport → hbw/get_empty_bucket → vgr/transport → hbw/store
```
Early exits: after `/sm/sort` (100% of exits)

**WF_108** (15 steps, 100% main)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport
→ mm/drill → mm/deburr → sm/sort → vgr/transport → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
Early exits: after `/hw/human_review` (100% of exits)

**WF_109** (13 steps, no complete cases — longest partial)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn → ov/temper
→ wt/transport → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing
→ vgr/transport → hw/human_review
```
Early exits: after `/hw/human_review` (100%)

**WF_1106** (14 steps, 50% main)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → ov/burn → wt/transport
→ mm/mill → sm/transport → dm/cylindrical_drill → vgr/transport → hw/human_review
→ hbw/get_empty_bucket → vgr/transport → vgr/transport → hbw/store
```
Early exits: after `/dm/cylindrical_drill` (50%), after `/hw/human_review` (50%)

**WF_1107** (15 steps, 50% main, 50% alternate with mill/recesses)
```
hbw/unload → vgr/transport → hbw/store_empty_bucket → vgr/transport → ov/burn
→ wt/transport → mm/transport_from_to → sm/transport → pm/punch_ribbing
→ vgr/transport → hw/human_review → hbw/get_empty_bucket → vgr/transport
→ vgr/transport → hbw/store
```
Early exits: none (both cases completed)

### 3.3 Common Structural Pattern

All variants share a common backbone:
1. **Entry:** `hbw/unload` → `vgr/transport` → (optional `hbw/store_empty_bucket`)
2. **Primary processing:** `ov/burn` → (optional `ov/temper`) → `wt/transport` → machining
3. **Secondary processing:** variant-specific (mill, drill, punch, sort)
4. **Review:** `hw/human_review`
5. **Exit:** (optional `hbw/get_empty_bucket`) → `vgr/transport` → `hbw/store`

---

## 4. Censoring Analysis

| Category | Count | Cases |
|---|---|---|
| Complete (reached `/hbw/store`) | 14 | — |
| Right-censored (cut by window end) | 0 | — |
| Left-censored (started before window) | 0 | — |
| Incomplete interior (early exit) | 24 | All variants |
| Initial WIP at t0 | 0 | — |

**Key finding:** No window-edge censoring detected. All 24 incomplete cases are genuine early exits (scrap/abandonment) inside the observation window. Routing estimation uses only the 14 complete cases.

---

## 5. Control Logic

### 5.1 Queue Disciplines

| Resource Class | Rule | Evidence | Decision Points |
|---|---|---|---|
| **hbw** | **Priority** (case_age) | FIFO: 50%, case_age: 98.5% | 66 |
| **vgr** | FIFO | FIFO: 100% | 21 |
| All others | FIFO (default) | No contention observed | — |

**hbw priority order** (highest → lowest):
1. `/hbw/store` — completed workpieces stored first
2. `/hbw/get_empty_bucket` — bucket retrieval
3. `/hbw/store_empty_bucket` — empty bucket storage
4. `/hbw/unload` — new workpiece loading (lowest priority)

**Interpretation:** The hub prioritizes finishing work over starting new work. This is a "clear the exit before accepting new arrivals" policy.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 144.8 | 27.5% | 28.3% | 44.2% |
| vgr | 23.0 | 49.5% | 0.0% | 50.5% |
| mm | 4.9 | 0.0% | 0.0% | 100% |
| ov | 5.0 | 0.0% | 0.0% | 100% |
| wt | 4.7 | 0.0% | 0.0% | 100% |
| sm | 2.3 | 0.0% | 0.0% | 100% |
| hw | 2.9 | 0.0% | 0.0% | 100% |
| pm | 1.9 | 0.0% | 0.0% | 100% |
| dm | 2.3 | 0.0% | 0.0% | 100% |

**Key findings:**
- **hbw** is the main bottleneck: mean wait 144.8s, with 28% prioritization (non-FIFO overtaking) and 44% extraneous (idle while waiting — hand-off delays).
- **vgr** has moderate contention (50%) but also 50% extraneous waiting.
- All machining resources (mm, ov, pm, sm, dm, wt, hw) show 100% extraneous waiting — delays are caused by upstream hand-offs, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 5.91 |
| Number of bursts | 14 |
| Mean burst size | 2.7 |
| Mean gap IAT | 394.7 s |
| Mean burst IAT | 2.4 s |
| Completion-triggered share (within 30s) | 23.7% (lift: 1.39) |

**Interpretation:** Workpieces arrive in bursts of 1–9 cases, with long gaps (mean ~6.6 min) between bursts. There is a modest lift for completion-triggered releases (23.7% within 30s of a completion vs 17% chance), but the dominant pattern is bursty open release.

### 5.4 Intra-Case Concurrency

| Overlapping Pair | Count | Mean Overlap (s) |
|---|---|---|
| `/hbw/store_empty_bucket` → `/ov/burn` | 12 | 34.5 |
| `/hbw/store_empty_bucket` → `/vgr/pick_up_and_transport` | 11 | 25.3 |
| `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` | 6 | 31.4 |
| `/vgr/pick_up_and_transport` → `/hbw/get_empty_bucket` | 5 | 20.7 |
| `/hbw/store_empty_bucket` → `/wt/pick_up_and_transport` | 3 | 21.7 |

**Statistics:** 68.4% of cases have at least one overlapping step pair. 8% of all steps overlap. Mean overlapping steps per completed case: 1.57.

**Interpretation:** The next step is often requested before the previous one finishes. This is physically plausible: while the hub stores an empty bucket, the laser can already start burning. Model these as concurrent processes (request next resource before releasing current).

---

## 6. Failure Handling

9 failure events observed across the dataset. Failed activity instances cause immediate case termination (no retry observed). Cases with failures are excluded from routing estimation. Early exit probabilities in the spec capture both planned early exits and failure-induced terminations.

---

## 7. Spec Sections Written

| Section | Location | Status |
|---|---|---|
| `window` | simulation_spec.json | Written |
| `resources` | simulation_spec.json | Written (15 resources, 9 classes) |
| `variants` | simulation_spec.json | Written (9 variants with routing) |
| `control_policies` | simulation_spec.json | Written (priority/FIFO, concurrency, release) |
| `initial_state` | simulation_spec.json | Written (WIP=0) |
| `assumptions` | simulation_spec.json | Written (12 assumptions) |

---

## 8. Open Questions / Decisions

1. **WF_103 and WF_109 have no complete cases.** Their routing is inferred from the longest partial sequence. The true terminal activity may differ from `/hbw/store`.
2. **Early exits at `/hw/human_review`** are the most common exit point across variants. This may represent quality rejection rather than abandonment.
3. **Bursty release pattern** suggests batch production scheduling. The gap process (mean 394.7s) and burst size (mean 2.7) should be used for arrival modeling, not the overall mean IAT.
4. **`/hbw/store_empty_bucket` is conditional** — present in most but not all variants. It is captured as part of variant-specific routing.
5. **hbw priority queue** uses `case_age` (oldest case first) rather than strict activity priority. The learned activity priority order is equivalent for simulation purposes.
