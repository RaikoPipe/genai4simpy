# Topology Report — Fischertechnik Lab C

## 1. Dataset Overview

| Attribute | Value |
|---|---|
| Source | `eventlog_cleaned.parquet` |
| Activity instances | 379 |
| Cases (workpieces) | 37 |
| Distinct activities | 21 |
| Distinct resources | 15 |
| Product variants | 9 |
| Observation window | 2021-07-01 18:48:23 → 20:19:52 (~91 min) |
| Failed instances | 5 (1.3%: 3× HTTP 418, 2× HTTP 401) |

## 2. Censoring Analysis

| Metric | Value |
|---|---|
| Complete cases | 13 / 37 (35.1%) |
| Right-censored | 0 |
| Left-censored | 0 |
| Incomplete-interior (early exits) | 24 |
| Initial WIP at window start | 0 |

**Inferred first activity:** `/hbw/unload`
**Inferred terminal activity:** `/hbw/store`

24 cases end inside the window without reaching `/hbw/store`. These are classified as **early exits** (scrap/abandonment), not window truncation. They must be modeled as probabilistic early exits per variant.

## 3. Resources

| Resource | Class | Capacity | Role |
|---|---|---|---|
| `hbw_1` | hbw | 1 | High Bay Warehouse (storage, retrieval) |
| `hbw_2` | hbw | 1 | High Bay Warehouse (storage, retrieval) |
| `vgr_1` | vgr | 1 | Vertical Gantry Robot (transport) |
| `vgr_2` | vgr | 1 | Vertical Gantry Robot (transport) |
| `mm_1` | mm | 1 | Milling Machine |
| `mm_2` | mm | 1 | Milling Machine |
| `ov_1` | ov | 1 | Oven (burn/temper) |
| `ov_2` | ov | 1 | Oven (burn/temper) |
| `sm_1` | sm | 1 | Sorting Machine |
| `sm_2` | sm | 1 | Sorting Machine |
| `wt_1` | wt | 1 | Work Transport |
| `wt_2` | wt | 1 | Work Transport |
| `dm_2` | dm | 1 | Drilling Machine |
| `pm_1` | pm | 1 | Punching Machine |
| `hw_1` | hw | 1 | Human Workstation |

**Key observation:** Resources come in pairs (`_1`, `_2`) for most classes. `hbw_2` handles initial unloading and empty bucket storage; `hbw_1` handles final storage and empty bucket retrieval. `vgr_2` is used for initial transport; `vgr_1` for return transport.

## 4. Variant Routing

### 4.1 Variant Mix (All Cases)

| Variant | Cases | Share | Completed | Early Exit Prob. |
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

### 4.2 Routing Sequences (Complete Cases Only)

**WF_101** (16 steps, 2 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_102** (14 steps, 2 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /sm/transport → /dm/lower → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_103** (17 steps, 2 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_recesses → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_105** (14 steps, 2 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /wt/pick_up_and_transport → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_108** (15 steps, 1 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/drill → /mm/deburr → /sm/sort → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_109** (17 steps, 2 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /ov/temper → /wt/pick_up_and_transport → /mm/mill → /mm/deburr → /sm/transport → /pm/punch_ribbing → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_1106** (14 steps, 1 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /ov/burn → /wt/pick_up_and_transport → /mm/transport_from_to → /sm/transport → /dm/drill → /vgr/pick_up_and_transport → /hw/human_review → /vgr/pick_up_and_transport → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /hbw/store`

**WF_1107** (14 steps, 1 complete):
`/hbw/unload → /vgr/pick_up_and_transport → /hbw/store_empty_bucket → /vgr/pick_up_and_transport → /ov/burn → /mm/transport_from_to → /sm/transport → /pm/punch_gill → /vgr/pick_up_and_transport → /hw/human_review → /hbw/get_empty_bucket → /vgr/pick_up_and_transport → /vgr/pick_up_and_transport → /hbw/store`

**WF_104** (23 steps, 0 complete):
No complete cases. Routing is the longest observed partial sequence. May be incomplete.

### 4.3 Common Pattern

All variants share a common structure:
1. **Entry:** `/hbw/unload` (hbw_2) → `/vgr/pick_up_and_transport` (vgr_2) → `/hbw/store_empty_bucket` (hbw_2)
2. **Processing:** Variant-specific machining/heat treatment steps
3. **Exit:** `/hw/human_review` (hw_1) → `/hbw/get_empty_bucket` (hbw_1) → `/vgr/pick_up_and_transport` (vgr_1) → `/hbw/store` (hbw_1)

### 4.4 Early Exit Points

| Variant | Early Exit Probability | Exit After (activity) |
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

## 5. Control Logic

### 5.1 Queue Discipline

| Resource Class | Decision Points | Best Rule | FIFO Agreement | Verdict |
|---|---|---|---|---|
| **hbw** | 65 | case_age (100%) | 50.8% | **NOT FIFO** — priority queue |
| **vgr** | 15 | FIFO (100%) | 100% | FIFO |

**HBW priority order:** `/hbw/store_empty_bucket` > `/hbw/unload`

The HBW resources serve `/hbw/store_empty_bucket` requests ahead of `/hbw/unload` requests. This is consistent with a case_age discipline (oldest case first) and with activity priority. The overtaking pattern: 122 instances of `store_empty_bucket` chosen over waiting `unload` requests.

### 5.2 Waiting Time Decomposition

| Resource Class | Mean Wait (s) | Contention | Prioritization | Extraneous |
|---|---|---|---|---|
| hbw | 177.9 | 23.5% | 26.1% | 50.5% |
| vgr | 19.4 | 52.9% | 0% | 47.1% |
| mm | 4.8 | 0% | 0% | 100% |
| ov | 5.0 | 0% | 0% | 100% |
| wt | 6.5 | 0% | 0% | 100% |
| sm | 2.5 | 0% | 0% | 100% |
| dm | 3.0 | 0% | 0% | 100% |
| pm | 3.2 | 0% | 0% | 100% |
| hw | 3.1 | 0% | 0% | 100% |

**Key findings:**
- **HBW** is the main bottleneck: mean wait 177.9s, with 26% due to prioritization (non-FIFO overtaking) and 50% extraneous (hand-off/transport delays).
- **VGR** has moderate contention (53%) but no prioritization — pure FIFO queueing.
- All other resources show 100% extraneous waiting — delays are due to hand-off/transport, not resource contention.

### 5.3 Release Control

| Metric | Value |
|---|---|
| Verdict | **Open (bursty releases)** |
| Max WIP | 9 |
| Time-averaged WIP | 6.07 |
| Number of bursts | 12 |
| Mean burst size | 3.1 |
| Mean gap IAT | 418.8s |
| Mean burst IAT | 1.97s |
| Completion-triggered share (within 5s) | 10.8% (lift 3.3× over chance) |

Cases arrive in bursts of ~3 cases spaced ~2s apart, with gaps of ~419s between bursts. While 10.8% of releases occur within 5s of a completion (3.3× over chance), the overall pattern is bursty open release, not completion-triggered.

### 5.4 Intra-Case Concurrency

| Metric | Value |
|---|---|
| Cases with overlap | 81.1% |
| Overlapping steps per case | 1.05 (all), 1.46 (completed) |
| Share of overlapping steps | 10.3% |

**Top overlapping pairs:**

| Previous Activity | Next Activity | Count | Mean Overlap (s) |
|---|---|---|---|
| `/hbw/store_empty_bucket` | `/ov/burn` | 17 | 35.5 |
| `/hbw/store_empty_bucket` | `/vgr/pick_up_and_transport` | 13 | 28.8 |
| `/vgr/pick_up_and_transport` | `/hbw/get_empty_bucket` | 5 | 17.2 |
| `/hbw/get_empty_bucket` | `/vgr/pick_up_and_transport` | 4 | 22.3 |

These overlaps are physically plausible: the next step is requested (scheduled) before the previous step releases its resource. The system pre-schedules downstream activities while upstream processing is still running.

## 6. Simulation Modeling Decisions

### 6.1 Resources
- 15 concrete resources, each with capacity 1
- 9 resource classes: hbw, vgr, mm, ov, sm, wt, dm, pm, hw

### 6.2 Queue Disciplines
- **hbw:** Priority queue with order `[/hbw/store_empty_bucket, /hbw/unload]`
- **vgr:** FIFO queue
- **All others:** FIFO (no contention observed)

### 6.3 Release Policy
- Open arrival with bursty pattern
- 12 bursts, mean size 3.1, gap IAT ~419s, burst IAT ~2s

### 6.4 Concurrency
- 4 concurrent pairs modeled:
  - `/hbw/store_empty_bucket` || `/ov/burn`
  - `/hbw/store_empty_bucket` || `/vgr/pick_up_and_transport`
  - `/vgr/pick_up_and_transport` || `/hbw/get_empty_bucket`
  - `/hbw/get_empty_bucket` || `/vgr/pick_up_and_transport`

### 6.5 Early Exits
- All 9 variants have early exit probabilities (33–100%)
- Early exits occur at variant-specific activities
- 24 of 37 cases are early exits (not window truncation)

## 7. Assumptions and Caveats

1. **Small sample sizes:** Only 13 complete cases across 9 variants (1-2 per variant). Routing and early exit probabilities have high uncertainty.
2. **WF_104 incomplete:** No complete cases for WF_104; routing is the longest observed partial sequence and may be incomplete.
3. **Early exits vs. failures:** Early exits are modeled as probabilistic abandonment at specific steps. The 5 HTTP failures (418, 401) are treated as separate from early exits.
4. **Resource pairing:** `_1` and `_2` suffixes denote distinct physical machines. Some variants consistently use `_1` for return-path activities and `_2` for forward-path activities.
5. **Extraneous waiting:** 52% of total waiting time is extraneous (resource idle while case waits). This reflects hand-off/transport delays between resources, not queueing at the resource itself.
6. **No initial WIP:** Window starts with 0 cases in progress.
