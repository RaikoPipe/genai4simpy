# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Attribute | Value |
|---|---|
| Source file | `eventlog.parquet` |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-01 18:48:23 → 20:19:24 UTC (~91 min, 5461.5 s) |
| Outcomes | 374 success, 5 failure |
| Complete cases (ending at `/hbw/store`) | 13 |
| Incomplete cases | 24 |

**Lifecycle layout**: Each activity instance produces 3 rows: `scheduled` → `start` → `complete`.

---

## 2. Censoring Analysis

| Category | Count | Details |
|---|---|---|
| Complete cases | 13 | End at `/hbw/store` (success) |
| Right-censored | 0 | No cases cut by window end |
| Left-censored | 0 | No cases started before window |
| Incomplete (interior) | 24 | Cases ending mid-process inside window |

### Incomplete Cases Classification

Per context instructions, incomplete cases are classified using `lifecycle:state`:

**Real scrap (failure-ending) — 4 cases:**
| Case | Last Activity | State | Variant |
|---|---|---|---|
| WF_101_26 | `/hbw/unload` | failure | WF_101 |
| WF_101_28 | `/hbw/unload` | failure | WF_101 |
| WF_103_27 | `/vgr/pick_up_and_transport` | failure | WF_103 |
| WF_1107_13 | `/vgr/pick_up_and_transport` | failure | WF_1107 |

**Missing data (success-ending, non-terminal) — 20 cases:**
These cases completed their last observed activity successfully but never reached `/hbw/store`. They are treated as missing data stubs and excluded from routing/early exit estimation.

| Variant | Missing Data Cases | Last Activities |
|---|---|---|
| WF_102 | 3 (WF_102_26, _27, _29) | `/vgr/pick_up_and_transport`, `/mm/drill` |
| WF_103 | 2 (WF_103_25, _28) | `/hw/human_review`, `/vgr/pick_up_and_transport` |
| WF_104 | 3 (WF_104_17, _18, _19) | `/hbw/get_empty_bucket`, `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_105 | 2 (WF_105_18, _20) | `/sm/sort` |
| WF_108 | 2 (WF_108_14, _15) | `/vgr/pick_up_and_transport`, `/sm/sort` |
| WF_109 | 1 (WF_109_13) | `/mm/deburr` |
| WF_1106 | 5 (WF_1106_15, _17, _18, _19, _20) | `/dm/cylindrical_drill`, `/dm/drill` |
| WF_1107 | 2 (WF_1107_12, _15) | `/pm/punch_gill`, `/hbw/unload` |

**Initial WIP**: 0 cases in progress at window start.

---

## 3. Resources

### Resource Inventory

| Resource | Resource Class | Capacity | Role | Track |
|---|---|---|---|---|
| `hbw_1` | hbw | 1 | High Bay Warehouse (storage, retrieval) | Track 1 (finishing) |
| `hbw_2` | hbw | 1 | High Bay Warehouse (initial unload) | Track 2 (initial) |
| `ov_1` | ov | 1 | Oven (burn, temper) | Track 1 |
| `ov_2` | ov | 1 | Oven (burn) | Track 2 |
| `mm_1` | mm | 1 | Milling Machine (mill, deburr) | Track 1 |
| `mm_2` | mm | 1 | Milling Machine (drill, deburr, transport) | Track 2 |
| `wt_1` | wt | 1 | Workpiece Transporter | Track 1 |
| `wt_2` | wt | 1 | Workpiece Transporter | Track 2 |
| `sm_1` | sm | 1 | Sorting Machine (sort, transport) | Track 1 |
| `sm_2` | sm | 1 | Sorting Machine (sort, transport) | Track 2 |
| `vgr_1` | vgr | 1 | Vertical Gantry Robot (transport) | Shared (exchange) |
| `vgr_2` | vgr | 1 | Vertical Gantry Robot (transport) | Shared (exchange) |
| `hw_1` | hw | 1 | Human Workstation (review) | Shared |
| `pm_1` | pm | 1 | Punching Machine (punch operations) | Track 1 only |
| `dm_2` | dm | 1 | Drilling Machine (drill, lower) | Track 2 only |

### Resource Architecture

The system has **two parallel production tracks** linked for workpiece exchange:

- **Track 2 (Initial Processing)**: `hbw_2` → `ov_2` → `mm_2` → `wt_2` → `sm_2` → `dm_2`
- **Track 1 (Finishing)**: `hbw_1` → `ov_1` → `mm_1` → `wt_1` → `sm_1` → `pm_1` → `hw_1`
- **Shared Resources**: `vgr_1`, `vgr_2` (transport between tracks), `hw_1` (human review)
- **Single-instance exceptions**: `pm_1` (Track 1 only), `dm_2` (Track 2 only), `hw_1` (shared)

All variants start on Track 2 (`hbw_2` unload) and transition to Track 1 for finishing operations.

---

## 4. Variant Routing

### Variant Mix (All Cases)

| Variant | Cases | Share | Completed | Description |
|---|---|---|---|---|
| WF_1106 | 6 | 16.2% | 1 | Complex drilling workflow |
| WF_102 | 5 | 13.5% | 2 | Milling + drilling + lowering |
| WF_103 | 5 | 13.5% | 2 | Milling + deburring + punching |
| WF_101 | 4 | 10.8% | 2 | Standard milling workflow |
| WF_105 | 4 | 10.8% | 2 | Simplified milling workflow |
| WF_1107 | 4 | 10.8% | 1 | Punching + transport workflow |
| WF_104 | 3 | 8.1% | 0 | Rework loop workflow |
| WF_108 | 3 | 8.1% | 1 | Drilling + deburring workflow |
| WF_109 | 3 | 8.1% | 2 | Milling + ribbing workflow |

### Routing Sequences (from Complete Cases)

#### WF_101 (Standard Milling — Track 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → ov_1/temper
→ wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/sort → vgr_1/transport → hw_1/review
→ hbw_1/get_empty_bucket → vgr_1/transport → vgr_1/transport → hbw_1/store
```
- 16 steps, Track 2 → Track 1 transition after burn/temper
- Early exit: 50% fail at `/hbw/unload` (2 of 4 cases)

#### WF_102 (Drilling + Lowering — Track 2)
```
hbw_2/unload → vgr/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport → mm_2/drill
→ sm_2/transport → dm_2/lower → vgr_1/transport → hw_1/review → hbw_1/get_empty_bucket
→ vgr_1/transport → vgr_1/transport → hbw_1/store
```
- 14 steps, stays on Track 2 for processing, transitions to Track 1 for review/storage
- No real early exits (0 failure-ending cases)

#### WF_103 (Milling + Punching — Track 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → ov_1/temper
→ wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport → pm_1/punch_recesses
→ vgr_1/transport → hw_1/review → hbw_1/get_empty_bucket → vgr_1/transport → vgr_1/transport → hbw_1/store
```
- 17 steps, uses pm_1 for punch_recesses
- Early exit: 20% fail at `/vgr/pick_up_and_transport` (1 of 5 cases)
- Note: `/pm/punch_recesses` present in 1 of 2 complete cases (optional step)

#### WF_104 (Rework Loop — Both Tracks)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport → sm_2/sort
→ vgr/transport → vgr_1/transport → wt_1/transport → mm_1/deburr → sm_1/transport → pm_1/punch_gill
→ vgr_1/transport → hw_1/review → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn
→ wt_2/transport → mm_2/mill → sm_2/sort → vgr_2/transport → vgr_1/transport → vgr_1/transport
```
- 23 steps, **quality rework loop**: failed human review → reprocessing (second burn/mill/sort cycle)
- No complete cases in observation window; sequence from longest partial trace (WF_104_18)
- No real early exits (0 failure-ending cases; all 3 incomplete cases end in success)

#### WF_105 (Simplified Milling — Track 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn
→ wt_1/transport → mm_1/deburr → sm_1/sort → vgr_1/transport → hw_1/review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- 14 steps, no temper step (simpler than WF_101)
- No real early exits (0 failure-ending cases)

#### WF_108 (Drilling + Deburring — Track 2)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport → mm_2/drill
→ mm_2/deburr → sm_2/sort → vgr_2/transport → vgr_1/transport → hw_1/review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- 15 steps, Track 2 processing with drill+deburr, Track 1 for review/storage
- No real early exits (0 failure-ending cases)

#### WF_109 (Milling + Ribbing — Track 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn → ov_1/temper
→ wt_1/transport → mm_1/mill → mm_1/deburr → sm_1/transport → pm_1/punch_ribbing
→ vgr_1/transport → hw_1/review → hbw_1/get_empty_bucket → vgr_1/transport → vgr_1/transport → hbw_1/store
```
- 17 steps, uses pm_1 for punch_ribbing
- No real early exits (0 failure-ending cases)

#### WF_1106 (Complex Drilling — Track 2)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → ov_2/burn → wt_2/transport
→ mm_2/transport_from_to → sm_2/transport → dm_2/drill → vgr_1/transport → hw_1/review
→ vgr_1/transport → hbw_1/get_empty_bucket → vgr_1/transport → hbw_1/store
```
- 14 steps, uses dm_2 for drilling, mm_2/transport_from_to for workpiece positioning
- Conditional routing: partial traces show `/mm/drill`, `/mm/deburr`, `/mm/mill`, `/dm/cylindrical_drill` as alternatives
- No real early exits (0 failure-ending cases)

#### WF_1107 (Punching + Transport — Track 1)
```
hbw_2/unload → vgr_2/transport → hbw_2/store_empty_bucket → vgr_1/transport → ov_1/burn
→ mm_1/transport_from_to → sm_1/transport → pm_1/punch_gill → vgr_1/transport → hw_1/review
→ hbw_1/get_empty_bucket → vgr_1/transport → vgr_1/transport → hbw_1/store
```
- 14 steps, uses mm_1/transport_from_to and pm_1/punch_gill
- Early exit: 25% fail at `/vgr/pick_up_and_transport` (1 of 4 cases)

---

## 5. Early Exits (Real Scrap)

Only failure-ending cases are modelled as early exits:

| Variant | Early Exit Probability | Exit Point | Cases |
|---|---|---|---|
| WF_101 | 0.50 | `/hbw/unload` (failure) | 2/4 |
| WF_103 | 0.20 | `/vgr/pick_up_and_transport` (failure) | 1/5 |
| WF_1107 | 0.25 | `/vgr/pick_up_and_transport` (failure) | 1/4 |
| All others | 0.00 | — | 0 |

**Total real scrap**: 4 of 37 cases (10.8%). All other incomplete cases are missing data.

---

## 6. Queue Disciplines

### HBW (High Bay Warehouse) — Priority Queue

| Metric | Value |
|---|---|
| Decision points | 87 |
| FIFO agreement | **37.9%** (rejected) |
| Best rule | `case_age` (98.9%) |
| Equivalent rule | `activity_priority` (98.9%) |
| Prioritization share of waiting | 26.9% |

**Learned activity priority order**:
1. `/hbw/store_empty_bucket` (highest priority)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest priority)

**Top overtakes**:
- `/hbw/store_empty_bucket` chosen over waiting `/hbw/unload`: 122 times
- `/hbw/store` chosen over waiting `/hbw/unload`: 36 times
- `/hbw/get_empty_bucket` chosen over waiting `/hbw/unload`: 34 times

**Interpretation**: The HBW prioritizes returning empty buckets and storing finished workpieces over unloading new workpieces. This is consistent with a system that clears the warehouse before accepting new material. Model with `simpy.PriorityResource`.

### VGR (Vertical Gantry Robots) — FIFO

| Metric | Value |
|---|---|
| Decision points | 25 |
| FIFO agreement | **68.0%** (not rejected) |
| Best rule | FIFO |
| Contention share of waiting | 58.2% |

**Interpretation**: VGR robots follow approximately FIFO discipline. The 32% deviation from perfect FIFO is within noise for 25 decision points. Model with standard FIFO queue.

### Other Resources

All other resource classes (mm, ov, wt, sm, pm, dm, hw) show 100% extraneous waiting (resource idle while case waits), indicating no queue contention. These are bottleneck-free resources where waiting is caused by hand-off/transport delays, not resource busy-ness.

---

## 7. Waiting Time Decomposition

### Overall

| Metric | Value |
|---|---|
| Mean waiting time | 53.3 s |
| P90 waiting time | 61.9 s |
| Contention share | 26.7% |
| Prioritization share | 23.2% |
| Extraneous share | 50.1% |

### By Resource Class

| Resource Class | N Steps | Mean Wait (s) | P90 Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|---|---|
| hbw | 98 | 177.9 | 643.4 | 24.2% | 26.9% | 48.9% |
| vgr | 104 | 19.4 | 58.4 | 58.2% | 0.0% | 41.8% |
| wt | 29 | 6.5 | 8.4 | 0.0% | 0.0% | 100.0% |
| ov | 40 | 5.0 | 5.8 | 0.0% | 0.0% | 100.0% |
| mm | 41 | 4.8 | 5.3 | 0.0% | 0.0% | 100.0% |
| pm | 8 | 3.2 | 5.3 | 0.0% | 0.0% | 100.0% |
| hw | 17 | 3.1 | 4.9 | 0.0% | 0.0% | 100.0% |
| dm | 10 | 3.0 | 4.5 | 0.0% | 0.0% | 100.0% |
| sm | 32 | 2.5 | 3.3 | 0.0% | 0.0% | 100.0% |

**Key finding**: HBW dominates waiting time (mean 177.9s, P90 643.4s). VGR is the only other resource with material contention (58.2%). All other resources show 100% extraneous waiting — delays are caused by hand-off/transport, not resource busy-ness.

### By Activity (Top Waiters)

| Activity | N Steps | Mean Wait (s) | P90 Wait (s) |
|---|---|---|---|
| `/hbw/unload` | 37 | 465.1 | 832.1 |
| `/vgr/pick_up_and_transport` | 104 | 19.4 | 58.4 |
| `/wt/pick_up_and_transport` | 29 | 6.5 | 8.4 |
| `/ov/burn` | 32 | 5.0 | 5.7 |
| `/mm/deburr` | 19 | 4.7 | 5.4 |

---

## 8. Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Total releases | 37 |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| Mean WIP at release | 5.05 (std: 1.9) |

### Burst Pattern

| Metric | Value |
|---|---|
| Regime | Two-regime (bursts + gaps) |
| Number of bursts | 12 |
| Mean burst size | 3.1 (range: 1–9) |
| Mean burst IAT | 1.97 s (within burst) |
| Mean gap IAT | 418.8 s (between bursts) |
| Gap-to-burst ratio | 212.2 |

### Completion-Triggered Release

| Metric | Value |
|---|---|
| Releases within 5s of completion | 8.1% (chance: 3.2%, lift: 2.5) |
| Releases within 30s of completion | 13.5% (chance: 17.9%, lift: 0.75) |

**Interpretation**: Arrivals come in bursts (mean 3.1 cases per burst, spaced ~2s apart), with long gaps between bursts (~419s). The slight lift in 5s completion-triggered releases (2.5x chance) is not strong enough to conclude completion-triggered release. Model as **open (bursty) release** with burst/gap parameters.

---

## 9. Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Steps with overlap | 10.3% |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

### Top Overlapping Pairs

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 23.8 |

**Interpretation**: The dominant concurrency pattern is `/hbw/store_empty_bucket` running concurrently with subsequent activities. This reflects **pipelined operations**: the system requests the next resource (ov or vgr) before the HBW finishes storing the empty bucket. This is physically plausible — the bucket storage and the next processing step use different resources and can overlap.

**Modelling**: Mark `/ov/burn` and `/vgr/pick_up_and_transport` as `concurrent_with_previous=true` when they follow `/hbw/store_empty_bucket`.

---

## 10. Control Logic Summary

| Policy | Decision | Evidence |
|---|---|---|
| **HBW queue discipline** | Priority (case_age/activity_priority) | FIFO rejected (37.9% vs 98.9% case_age, 87 decisions) |
| **VGR queue discipline** | FIFO | 68% agreement, not statistically rejected (25 decisions) |
| **Other resources** | FIFO (default) | No contention observed |
| **Release rule** | Open (bursty) | Burst pattern: 12 bursts, mean size 3.1, gap IAT 418.8s |
| **Intra-case concurrency** | Pipelined at HBW | 81% of cases show overlap; `/hbw/store_empty_bucket` || `/ov/burn` (17 overlaps) |
| **Early exits** | Failure-only (4 cases) | Per context: only failure-ending cases are real scrap |

---

## 11. Modelling Assumptions

1. Only failure-ending cases are modelled as early exits (real scrap/abandonment). Success-ending incomplete cases are treated as missing data stubs.
2. WF_104 uses a quality rework loop: failed human review triggers reprocessing (second burn/mill/sort cycle). No complete WF_104 cases exist; the main sequence is derived from the longest partial trace.
3. Two parallel production tracks: Track 1 (ov_1/mm_1/wt_1/sm_1) and Track 2 (ov_2/mm_2/wt_2/sm_2). Workpiece exchange occurs via vgr robots.
4. Single-instance resources: pm_1 (Track 1 only), dm_2 (Track 2 only), hw_1 (shared).
5. HBW uses priority queue with order: `/hbw/store_empty_bucket` > `/hbw/store` > `/hbw/get_empty_bucket` > `/hbw/unload`.
6. Arrivals follow a bursty pattern; model as open release with burst/gap parameters.
7. WF_1106 uses conditional routing with multiple intermediate activities before dm/drill. Only 1 complete case exists.
8. WF_103 has optional `/pm/punch_recesses` step (present in 1 of 2 complete cases); modelled as always-present due to small sample.
9. No initial WIP at window start.

---

## 12. Spec Deviations from Raw Evidence

All deviations from the tool-reported early exit probabilities are justified by the context file instruction to use `lifecycle:state` to disambiguate scrap from missing data:

| Variant | Tool Early Exit | Spec Early Exit | Justification |
|---|---|---|---|
| WF_101 | 0.50 | 0.50 | Consistent (both failure-ending) |
| WF_102 | 0.60 | 0.00 | All 3 incomplete cases end in success (missing data) |
| WF_103 | 0.60 | 0.20 | Only 1 of 3 incomplete cases ends in failure |
| WF_104 | 1.00 | 0.00 | All 3 incomplete cases end in success (missing data) |
| WF_105 | 0.50 | 0.00 | Both incomplete cases end in success (missing data) |
| WF_108 | 0.67 | 0.00 | Both incomplete cases end in success (missing data) |
| WF_109 | 0.33 | 0.00 | Incomplete case ends in success (missing data) |
| WF_1106 | 0.83 | 0.00 | All 5 incomplete cases end in success (missing data) |
| WF_1107 | 0.75 | 0.25 | Only 1 of 3 incomplete cases ends in failure |
