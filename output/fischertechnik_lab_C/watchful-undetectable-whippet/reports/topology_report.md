# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Property | Value |
|---|---|
| Source | `eventlog.parquet` |
| Rows | 1,137 |
| Activity Instances | 379 |
| Cases (workpieces) | 37 |
| Distinct Activities | 21 |
| Distinct Resources | 15 |
| Product Variants | 9 |
| Observation Window | 2021-07-01 18:48:23 → 20:19:24 UTC (~5,462 s) |
| State Outcomes | 374 success, 5 failure |

Lifecycle layout: each activity instance produces up to 3 rows (`scheduled`, `start`, `complete`) linked by `identifier:id`.

---

## 2. Censoring Analysis

| Metric | Value |
|---|---|
| Inferred first activity | `/hbw/unload` |
| Inferred terminal activity | `/hbw/store` |
| Complete cases | 13 / 37 (35.1%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Key finding:** 24 cases end inside the window without reaching `/hbw/store`. These are **not** window truncation — they are genuine early exits (scrap, abandonment, or mid-process termination). Routing and variant-mix estimates must use the 13 complete cases only.

---

## 3. Resources

15 concrete resources across 9 resource classes, all with capacity 1:

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `dm_2` | dm | 1 | Drilling machine (shop floor 2) |
| `hbw_1` | hbw | 1 | Handling robot / warehouse (shop floor 1) |
| `hbw_2` | hbw | 1 | Handling robot / warehouse (shop floor 2) |
| `hw_1` | hw | 1 | Human workstation (shop floor 1) |
| `mm_1` | mm | 1 | Milling machine (shop floor 1) |
| `mm_2` | mm | 1 | Milling machine (shop floor 2) |
| `ov_1` | ov | 1 | Oven (shop floor 1) |
| `ov_2` | ov | 1 | Oven (shop floor 2) |
| `pm_1` | pm | 1 | Punching machine (shop floor 1) |
| `sm_1` | sm | 1 | Sorting machine (shop floor 1) |
| `sm_2` | sm | 1 | Sorting machine (shop floor 2) |
| `vgr_1` | vgr | 1 | Vertical gripper robot (shop floor 1) |
| `vgr_2` | vgr | 1 | Vertical gripper robot (shop floor 2) |
| `wt_1` | wt | 1 | Water tank (shop floor 1) |
| `wt_2` | wt | 1 | Water tank (shop floor 2) |

**Shop floor pattern:** Resources with suffix `_1` serve shop floor 1, `_2` serves shop floor 2. Variants tend to route through one shop floor for processing and the other for initial loading/final storage.

---

## 4. Variant Routing

### 4.1 Variant Mix (from complete cases)

| Variant | All Cases | Complete Cases | Probability (all) | Probability (complete) |
|---|---|---|---|---|
| WF_1106 | 6 | 1 | 0.162 | 0.077 |
| WF_102 | 5 | 2 | 0.135 | 0.154 |
| WF_103 | 5 | 2 | 0.135 | 0.154 |
| WF_101 | 4 | 2 | 0.108 | 0.154 |
| WF_105 | 4 | 2 | 0.108 | 0.154 |
| WF_1107 | 4 | 1 | 0.108 | 0.077 |
| WF_104 | 3 | 0 | 0.081 | — |
| WF_108 | 3 | 1 | 0.081 | 0.077 |
| WF_109 | 3 | 2 | 0.081 | 0.154 |

### 4.2 Routing Sequences (from complete cases)

**WF_101** (16 steps, early exit p=0.50 at `/hbw/unload` failure):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport
→ /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport
→ /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```

**WF_102** (14 steps, early exit p=0.60 at `/vgr/pick_up_and_transport` or `/mm/drill`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport
→ /dm/lower → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /vgr/pick_up_and_transport → /hbw/store
```

**WF_103** (17 steps, early exit p=0.60 at `/hw/human_review`, `/vgr/pick_up_and_transport`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport
→ /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**WF_104** (23 steps, early exit p=1.0 — no complete cases):
```
Longest partial sequence observed; may be incomplete.
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /sm/sort → ... (repeats processing cycles)
```

**WF_105** (14 steps, early exit p=0.50 at `/sm/sort`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport
→ /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```

**WF_108** (15 steps, early exit p=0.667 at `/vgr/pick_up_and_transport` or `/sm/sort`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```

**WF_109** (17 steps, early exit p=0.333 at `/mm/deburr`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport
→ /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing
→ /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket
→ /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store
```

**WF_1106** (14 steps, early exit p=0.833 at `/dm/drill` or `/dm/cylindrical_drill`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport
→ /dm/drill → /vgr/pick_up_and_transport → /hw/human_review
→ /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport
→ /hbw/store
```

**WF_1107** (14 steps, early exit p=0.75 at `/pm/punch_gill`, `/vgr/pick_up_and_transport`, `/hbw/unload`):
```
/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket
→ /vgr/pick_up_and_transport → /ov/burn → /mm/transport_from_to → /sm/transport
→ /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review
→ /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport
→ /hbw/store
```

### 4.3 Common Structural Pattern

All variants share a common skeleton:
1. **Loading phase** (shop floor 2): `/hbw/unload` → `/vgr/pick_up_and_transport` → `/hbw/store_empty_bucket`
2. **Processing phase** (variant-specific): milling, drilling, burning, tempering, punching, sorting
3. **Review phase**: `/hw/human_review`
4. **Storage phase** (shop floor 1): `/hbw/get_empty_bucket` → `/vgr/pick_up_and_transport` → `/hbw/store`

---

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | FIFO Agreement | FIFO Rejected? |
|---|---|---|---|---|
| **hbw** | 65 | case_age (100%) | 50.8% | **Yes** |
| **vgr** | 15 | FIFO (100%) | 100% | No |
| Other classes | — | FIFO (default) | — | No contention |

**hbw priority order:** `/hbw/store_empty_bucket` > `/hbw/unload`

The hbw resource class exhibits non-FIFO behavior: `store_empty_bucket` requests consistently overtake `unload` requests (122 overtakes observed). This is best explained by a case_age rule (oldest case first) or equivalently by activity priority. Model hbw as `simpy.PriorityResource` with priority order `['/hbw/store_empty_bucket', '/hbw/unload']`.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0% | 47.1% |
| dm | 3.0 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |
| mm | 4.8 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |
| wt | 6.5 | 0% | 0% | 100% |

**Key findings:**
- **hbw**: 26% of waiting is due to prioritization (later-enabled steps overtaking), confirming non-FIFO discipline. 50% is extraneous (resource idle while case waits — hand-off/transport delay).
- **vgr**: 53% contention (resource busy), 47% extraneous. FIFO-consistent.
- **All other classes**: 100% extraneous waiting — delays are caused by hand-off/transport between resources, not by queueing at the resource itself.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Mean WIP at release | 5.03 |
| Number of bursts | 12 |
| Mean burst size | 3.08 |
| Burst IAT (mean) | 1.97 s |
| Gap IAT (mean) | 418.83 s |
| Completion-triggered (within 5s) | 10.8% (lift 3.3× over chance) |

Releases come in bursts of ~3 cases spaced ~2s apart, with long gaps (~419s) between bursts. While 10.8% of releases occur within 5s of a completion (3.3× over chance), this is not strong enough to conclude completion-triggered release. Model as open bursty arrivals.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Steps overlapping | 10.3% |
| Overlapping steps per case (all) | 1.05 |
| Overlapping steps per completed case | 1.46 |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

These overlaps are physically plausible: the next step is requested (scheduled) before the previous step releases its resource. Model these as concurrent processes in SimPy (request next resource before releasing current).

---

## 6. Early Exits

| Variant | Early Exit Probability | Exit Points |
|---|---|---|
| WF_101 | 0.50 | `/hbw/unload` (failure) |
| WF_102 | 0.60 | `/vgr/pick_up_and_transport` (success), `/mm/drill` (success) |
| WF_103 | 0.60 | `/hw/human_review` (success), `/vgr/pick_up_and_transport` (failure/success) |
| WF_104 | 1.00 | `/vgr/pick_up_and_transport` (failure/success), `/sm/sort` (success) |
| WF_105 | 0.50 | `/sm/sort` (success) |
| WF_108 | 0.667 | `/vgr/pick_up_and_transport` (success), `/sm/sort` (success) |
| WF_109 | 0.333 | `/mm/deburr` (success) |
| WF_1106 | 0.833 | `/dm/drill` (success), `/dm/cylindrical_drill` (success) |
| WF_1107 | 0.75 | `/pm/punch_gill` (success), `/vgr/pick_up_and_transport` (failure), `/hbw/unload` (success) |

Early exits represent cases that stop mid-process (scrap, quality rejection, or abandonment). They are genuine process behavior, not observation artifacts.

---

## 7. Summary of Spec Sections Written

- **window**: t0 = 2021-07-01T18:48:23.227456+00:00, horizon = 5461.5s, terminal = `/hbw/store`, first = `/hbw/unload`
- **resources**: 15 concrete resources, 9 classes, all capacity 1
- **variants**: 9 variants with routing sequences, resource assignments, early exit probabilities
- **control_policies**: hbw priority queue, vgr FIFO, open bursty release, 4 concurrent step pairs
- **initial_state**: WIP = 0, no cases in progress
- **assumptions**: 13 modelling assumptions recorded

No deviations between spec and evidence detected.
