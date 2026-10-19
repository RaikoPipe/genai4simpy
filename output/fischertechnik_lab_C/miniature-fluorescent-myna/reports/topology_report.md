# Topology Report — Miniature Fluorescent Myna (Fischertechnik Lab C)

## 1. Resource Inventory

| Resource | Class | Capacity | Track | Notes |
|----------|-------|----------|-------|-------|
| `hbw_1` | hbw | 1 | Shop-floor 1 | High-bay warehouse (storage) |
| `hbw_2` | hbw | 1 | Shop-floor 2 | High-bay warehouse (receiving) |
| `ov_1` | ov | 1 | Track 1 | Oven (burn/temper) |
| `ov_2` | ov | 1 | Track 2 | Oven (burn/temper) |
| `mm_1` | mm | 1 | Track 1 | Milling machine |
| `mm_2` | mm | 1 | Track 2 | Milling machine |
| `wt_1` | wt | 1 | Track 1 | Water treatment |
| `wt_2` | wt | 1 | Track 2 | Water treatment |
| `sm_1` | sm | 1 | Track 1 | Sorting/transport machine |
| `sm_2` | sm | 1 | Track 2 | Sorting/transport machine |
| `pm_1` | pm | 1 | Shop-floor 1 | Punch machine (single-instance) |
| `hw_1` | hw | 1 | Shop-floor 1 | Human workstation (single-instance) |
| `dm_2` | dm | 1 | Shop-floor 2 | Drill mill (single-instance) |
| `vgr_1` | vgr | 1 | Track 1 | Vehicle guide robot |
| `vgr_2` | vgr | 1 | Track 2 | Vehicle guide robot |

**Total: 15 resources across 9 resource classes.**

### Capacity Pools

- **Track 1 (Shop-floor 1):** `ov_1`, `mm_1`, `wt_1`, `sm_1`, `vgr_1`, `hbw_1`, `pm_1`, `hw_1`
- **Track 2 (Shop-floor 2):** `ov_2`, `mm_2`, `wt_2`, `sm_2`, `vgr_2`, `hbw_2`, `dm_2`
- **Shared resources:** None. `pm` and `hw` are Track 1 only; `dm` is Track 2 only.

---

## 2. Variant Definitions and Routing Rules

### 2.1 Variant Mix (from all 37 released cases)

| Variant | Probability | Cases | Completed | Early Exit Rate |
|---------|-------------|-------|-----------|-----------------|
| WF_1106 | 0.162 | 6 | 1 | 83.3% |
| WF_102 | 0.135 | 5 | 2 | 60.0% |
| WF_103 | 0.135 | 5 | 2 | 60.0% |
| WF_101 | 0.108 | 4 | 2 | 50.0% |
| WF_105 | 0.108 | 4 | 2 | 50.0% |
| WF_1107 | 0.108 | 4 | 1 | 75.0% |
| WF_104 | 0.081 | 3 | 0 | 100% |
| WF_108 | 0.081 | 3 | 1 | 66.7% |
| WF_109 | 0.081 | 3 | 2 | 33.3% |

### 2.2 Routing Sequences (from complete cases)

#### WF_101 (Track 1 — burn/mill/deburr/sort)
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/sort → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- **Resources:** Track 1 (ov_1, mm_1, wt_1, sm_1, vgr_1, hw_1, hbw_1)
- **Early exit:** 50% fail at `/hbw/unload` (failure state)

#### WF_102 (Track 2 — burn/drill/lower)
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → [wt] → mm/drill → sm/transport → dm/lower → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- **Resources:** Track 2 (ov_2, mm_2, wt_2, sm_2, dm_2, vgr_2) + shared (hw_1, hbw_1)
- **Conditional step:** `/wt/pick_up_and_transport` present in 50% of complete cases
- **Early exit:** 60% exit mid-process (at vgr transport or mm/drill)

#### WF_103 (Track 1 — burn/mill/deburr/[punch_recesses])
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → [pm/punch_recesses] → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- **Resources:** Track 1 (ov_1, mm_1, wt_1, sm_1, pm_1, vgr_1, hw_1, hbw_1)
- **Conditional step:** `/pm/punch_recesses` present in 50% of complete cases
- **Early exit:** 60% exit mid-process (at vgr transport or hw/human_review)

#### WF_104 (Track 2 → Track 1 → Track 2 — rework loop)
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt → sm/sort → vgr → vgr → wt → mm/deburr → sm/transport → pm/punch_gill → vgr → hw/human_review → [REWORK: vgr → hbw/store_empty_bucket → ov/burn → wt → mm/mill → sm/sort → vgr → vgr → vgr]
```
- **Resources:** Both tracks (Track 2 for initial processing, Track 1 for deburr/punch, Track 2 for rework)
- **Rework loop:** After human review, cases loop back through burn/mill/sort on Track 2
- **No complete cases observed** — all 3 cases exit mid-process (scrap/abandonment)
- **Early exit:** 100% (at vgr transport, sm/sort, or after rework loop)

#### WF_105 (Track 1 — burn/deburr/sort)
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → wt → mm/deburr → sm/sort → vgr → hw/human_review → vgr → [hbw/get_empty_bucket] → vgr → hbw/store
```
- **Resources:** Track 1 (ov_1, mm_1, wt_1, sm_1, vgr_1, hw_1, hbw_1)
- **Conditional step:** `/hbw/get_empty_bucket` present in 50% of complete cases
- **Early exit:** 50% exit at `/sm/sort`

#### WF_108 (Track 2 — burn/drill/deburr/sort)
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt → mm/drill → mm/deburr → sm/sort → vgr → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store
```
- **Resources:** Track 2 (ov_2, mm_2, wt_2, sm_2, vgr_2) + shared (hw_1, hbw_1)
- **Early exit:** 66.7% exit at vgr transport or sm/sort

#### WF_109 (Track 1 — burn/mill/deburr/punch_ribbing)
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → ov/temper → wt → mm/mill → mm/deburr → sm/transport → pm/punch_ribbing → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- **Resources:** Track 1 (ov_1, mm_1, wt_1, sm_1, pm_1, vgr_1, hw_1, hbw_1)
- **Early exit:** 33.3% exit at `/mm/deburr`

#### WF_1106 (Track 2 — burn/[transport]/drill — conditional routing)
```
hbw/unload → vgr → hbw/store_empty_bucket → ov/burn → wt → mm/transport_from_to → sm/transport → dm/drill → vgr → hw/human_review → vgr → hbw/get_empty_bucket → vgr → hbw/store
```
- **Resources:** Track 2 (ov_2, mm_2, wt_2, sm_2, dm_2, vgr_2) + shared (hw_1, hbw_1)
- **Conditional routing:** Alternative machining steps at dm: `dm/drill` vs `dm/cylindrical_drill`
- **Early exit:** 83.3% exit at dm/drill or dm/cylindrical_drill

#### WF_1107 (Track 1 — burn/transport/punch_gill)
```
hbw/unload → vgr → hbw/store_empty_bucket → vgr → ov/burn → mm/transport_from_to → sm/transport → pm/punch_gill → vgr → hw/human_review → hbw/get_empty_bucket → vgr → vgr → hbw/store
```
- **Resources:** Track 1 (ov_1, mm_1, sm_1, pm_1, vgr_1, hw_1, hbw_1)
- **Early exit:** 75% exit at pm/punch_gill, vgr transport, or hbw/unload

---

## 3. Early Exit Conditions

### 3.1 Summary

| Variant | Early Exit Rate | Exit Points | Nature |
|---------|----------------|-------------|--------|
| WF_101 | 50% | `/hbw/unload` (failure) | Unload failure at start |
| WF_102 | 60% | `/vgr/pick_up_and_transport`, `/mm/drill` | Mid-process scrap |
| WF_103 | 60% | `/hw/human_review`, `/vgr/pick_up_and_transport` | Review failure + transport failure |
| WF_104 | 100% | `/vgr/pick_up_and_transport`, `/sm/sort` | Rework loop abandonment |
| WF_105 | 50% | `/sm/sort` | Sort failure |
| WF_108 | 66.7% | `/vgr/pick_up_and_transport`, `/sm/sort` | Transport/sort failure |
| WF_109 | 33.3% | `/mm/deburr` | Deburr failure |
| WF_1106 | 83.3% | `/dm/drill`, `/dm/cylindrical_drill` | Drill failure |
| WF_1107 | 75% | `/pm/punch_gill`, `/vgr/pick_up_and_transport`, `/hbw/unload` | Punch/transport/unload failure |

### 3.2 Failure Events (5 total)

| Case | Activity | Resource | Outcome |
|------|----------|----------|---------|
| WF_104_17 | `/vgr/pick_up_and_transport` | vgr_1 | failure |
| WF_101_26 | `/hbw/unload` | hbw_2 | failure |
| WF_1107_13 | `/vgr/pick_up_and_transport` | vgr_1 | failure |
| WF_101_28 | `/hbw/unload` | hbw_2 | failure |
| WF_103_27 | `/vgr/pick_up_and_transport` | vgr_1 | failure |

### 3.3 Interpretation

- **24 of 37 cases** end mid-process without reaching `/hbw/store` (terminal activity).
- These are classified as **early exits** (real scrap/abandonment), not window truncation: they end well inside the observation window.
- **WF_104** is a rework loop variant: after human review, cases loop back through processing. No complete cases observed — all exit mid-process.
- **WF_1106** has the highest early exit rate (83.3%): most cases fail at the drilling step.

---

## 4. Queue Disciplines

### 4.1 Resource Class: `hbw` (High-Bay Warehouse)

| Rule | Agreement | Decision Points |
|------|-----------|-----------------|
| **case_age** (best) | **98.9%** | 87 |
| activity_priority | 98.9% | 87 |
| most_progressed | 72.3% | 87 |
| LIFO | 59.8% | 87 |
| FIFO | 37.9% | 87 |

**Verdict: FIFO rejected.** The hbw resources use a **case_age** queue discipline (oldest case first), equivalent to activity priority ordering:

1. `/hbw/store_empty_bucket` (highest priority)
2. `/hbw/store`
3. `/hbw/get_empty_bucket`
4. `/hbw/unload` (lowest priority)

**Top overtakes:** `store_empty_bucket` chosen over waiting `unload` (122 times), `store` over `unload` (36 times), `get_empty_bucket` over `unload` (34 times).

### 4.2 Resource Class: `mm` (Milling Machine)

| Rule | Agreement | Decision Points |
|------|-----------|-----------------|
| FIFO | 100% | 3 |

**Verdict: FIFO consistent.** Low contention (only 3 decision points).

### 4.3 Resource Class: `vgr` (Vehicle Guide Robot)

| Rule | Agreement | Decision Points |
|------|-----------|-----------------|
| FIFO | 68% | 25 |

**Verdict: FIFO consistent.** 68% agreement is not statistically rejected given 25 decision points.

### 4.4 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---------------|---------------|------------|----------------|------------|
| hbw | 177.9 | 24.2% | 26.9% | 48.9% |
| vgr | 19.4 | 58.2% | 0% | 41.8% |
| mm | 4.8 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| wt | 6.5 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |
| dm | 3.0 | 0% | 0% | 100% |

**Key finding:** Only `hbw` and `vgr` show material contention. All other resources have 100% extraneous waiting (delays from hand-off/transport, not resource busy).

---

## 5. Release Control

### 5.1 Pattern: Open (Bursty Releases)

| Parameter | Value |
|-----------|-------|
| Total releases | 37 |
| Max WIP | 9 |
| Time-averaged WIP | 6.09 |
| WIP at release (mean ± std) | 5.05 ± 1.9 |
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst IAT (mean) | 1.97 s |
| Gap IAT (mean) | 418.83 s |
| Completion-triggered (within 5s) | 8.1% (lift: 2.5× over chance) |

**Verdict: Open release with bursty pattern.** Arrivals come in bursts of ~3 cases spaced ~2s apart, with gaps of ~419s between bursts. Not completion-triggered (only 8.1% within 5s of completion, barely above chance).

### 5.2 Modelling Guidance

Model arrivals as a two-regime process:
1. **Gap process:** Exponential inter-arrival ~419s between bursts
2. **Burst process:** Poisson burst size ~3.1, with ~2s spacing within bursts

---

## 6. Intra-Case Concurrency

### 6.1 Overlap Statistics

| Metric | Value |
|--------|-------|
| Cases with overlap | 81.1% (30/37) |
| Steps with overlap | 10.3% (39/379) |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

### 6.2 Top Overlapping Pairs

| Previous Activity | Next Activity | Overlap Count | Mean Overlap (s) |
|-------------------|---------------|---------------|------------------|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 36.9 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 30.0 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 20.0 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 23.8 |

### 6.3 Interpretation

The dominant concurrency pattern is: **while `hbw/store_empty_bucket` is still running, the next activity (`ov/burn` or `vgr/pick_up_and_transport`) is already scheduled.** This is physically plausible: the system pre-schedules downstream activities before the current one completes, likely to reduce idle time.

**Modelling decision:** Model `/hbw/store_empty_bucket` as concurrent with its successor (`/ov/burn` or `/vgr/pick_up_and_transport`). In SimPy, request the next resource before releasing the current one.

---

## 7. Control Logic Summary

| Policy | Decision | Evidence |
|--------|----------|----------|
| **Queue discipline (hbw)** | Priority (case_age) | FIFO agreement: 37.9%; case_age: 98.9% |
| **Queue discipline (vgr)** | FIFO | FIFO agreement: 68% (not rejected) |
| **Queue discipline (all others)** | FIFO (default) | No contention observed |
| **Release rule** | Open (bursty) | 12 bursts, mean size 3.1, gap IAT 419s |
| **Intra-case concurrency** | `store_empty_bucket \|\| burn`; `store_empty_bucket \|\| vgr` | 81% cases have overlap |
| **Early exits** | Modelled per variant | 24/37 cases exit mid-process |

---

## 8. Modelling Assumptions

1. **WF_104 rework loop:** Failed human review triggers reprocessing. Modelled as a sequential routing with no complete cases observed.
2. **Early exits are real scrap/abandonment:** 24 cases end mid-process well inside the observation window (not window truncation).
3. **WF_1106 conditional routing:** Single process model with `dm/drill` vs `dm/cylindrical_drill` as alternative terminal machining steps.
4. **Two parallel production tracks:** Track 1 (ov_1/mm_1/wt_1/sm_1) and Track 2 (ov_2/mm_2/wt_2/sm_2) are separate capacity pools linked only for workpiece exchange.
5. **Single-instance resources:** `pm` and `hw` are shop-floor-1 only; `dm` is shop-floor-2 only.
6. **No initial WIP:** All 37 cases enter via `/hbw/unload` within the observation window.
7. **Variant probabilities** estimated from all 37 released cases (not just complete cases) to avoid truncation bias.
8. **WF_102 `/wt/pick_up_and_transport`** is conditional (50% presence in complete cases).
9. **WF_103 `/pm/punch_recesses`** is conditional (50% presence in complete cases).
10. **WF_105 `/hbw/get_empty_bucket`** is conditional (50% presence in complete cases).
